#!/usr/bin/env python3
"""What a staker really earned with a validator in the last epochs, from the numbers on the chain.

Jito's open program "validator history" writes the stake, the commission and the reward of every
validator to the chain, epoch by epoch. Since Alpenglow (epoch 1065) that is all it takes:

  inflation   reward of the validator / its stake, less the commission of two epochs before
  fees        what the validator hands on of its priority fees, less 1.5 percent on the way
  MEV         the tips of the validator from Jito's public interface, less its MEV commission and the
              3.09 percent that stay with Jito

Compared with the growth of stake accounts that nobody had touched, the first number is right to
0.001 percent, the others to four digits. Past rates are no promise.

  staker_yield.py --vote VOTE_ACCOUNT [--epochs 30] [--rpc URL]

The RPC address may come from the environment (RPC_URL), so that a key never stands in a command
line. A public node is enough. Python standard library only.
"""
import argparse
import base64
import json
import os
import struct
import sys
import time
import urllib.error
import urllib.request

HISTORY = "HistoryJTGbKQD2mRgLZ3XhqHnN811Qpez8X9kCcGHoa"
TIPS = "https://kobe.mainnet.jito.network/api/v1/validators/"
KEPT_TIPS, KEPT_FEES = 0.0309, 0.015
FIRST = 1065                    # before it rewards followed vote credits, see DATA_API.md, "Yields"
YEAR = 365.25 * 86400
# one epoch of a validator in its account: name -> (kind, where)
FIELDS = {"stake": ("Q", 0), "commission": ("B", 16), "fees": ("Q", 48), "reward": ("Q", 88)}


def read(url, body=None):
    problem = ""
    for wait in (0, 11, 20, 30):
        time.sleep(wait)
        try:
            request = urllib.request.Request(url, body, {"Content-Type": "application/json", "User-Agent": "StakeMap"})
            with urllib.request.urlopen(request, timeout=90) as answer:
                data = json.loads(answer.read().decode("utf-8"))
            if not isinstance(data, dict) or "error" not in data:
                return data
            problem = str(data["error"])[:160]
        except urllib.error.HTTPError as e:
            problem = "HTTP %d" % e.code
        except (OSError, ValueError) as e:
            problem = type(e).__name__          # the address may hold a key: never print the message
    raise SystemExit("STOP: no answer: %s" % problem)


def accounts(rpc, size, *more):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "getProgramAccounts",
                       "params": [HISTORY, {"encoding": "base64", "filters": [{"dataSize": size}] + list(more)}]}).encode()
    return [base64.b64decode(x["account"]["data"][0]) for x in read(rpc, body)["result"]]


def ring(raw, start, size, at):
    """{epoch: where its entry begins}: the last 512 epochs, the newest one overwrites the oldest."""
    entries = ((struct.unpack_from("<H", raw, start + size * i + at)[0], start + size * i) for i in range(512))
    return {epoch: where for epoch, where in entries if epoch != 65535}


def field(raw, where, kind, at):
    value = struct.unpack_from("<" + kind, raw, where + at)[0]
    return None if value == (1 << 8 * struct.calcsize(kind)) - 1 else value       # all ones: nothing written yet


def validator(raw):
    return {epoch: {name: field(raw, where, *place) for name, place in FIELDS.items()} for epoch, where in ring(raw, 320, 128, 8).items()}


def began(raw):
    """{epoch: when it began}, from the account about the whole cluster."""
    return {epoch: field(raw, where, "Q", 8) for epoch, where in ring(raw, 280, 256, 4).items()}


def earned(rows, tips, epoch):
    """(inflation, MEV, fees) per SOL of stake in one epoch, None when something is not known."""
    now, commission = rows.get(epoch), (rows.get(epoch - 2) or {}).get("commission")
    if epoch < FIRST or not now or not now["stake"] or now["reward"] is None or commission is None:
        return None
    amount, cut = tips.get(epoch, (0, None))
    mev = amount * max(0, 1 - cut / 10000 - KEPT_TIPS) if amount and cut is not None else 0
    return now["reward"] / now["stake"] * (1 - commission / 100), mev / now["stake"], (now["fees"] or 0) * (1 - KEPT_FEES) / now["stake"]


def yearly(rows, seconds):
    """Percent a year: the reward joins the stake by itself and earns in the next epoch, tips and fees lie beside it."""
    n, per_year = len(rows), YEAR / (sum(seconds) / len(seconds))
    inflation, rest = sum(r[0] for r in rows) / n, sum(r[1] + r[2] for r in rows) / n
    return 100 * ((1 + inflation) ** per_year - 1), 100 * rest * per_year


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--vote", required=True)
    p.add_argument("--epochs", type=int, default=30)
    p.add_argument("--rpc", default=os.environ.get("RPC_URL") or "https://api.mainnet-beta.solana.com")
    args = p.parse_args(argv)
    found = accounts(args.rpc, 65856, {"memcmp": {"offset": 12, "bytes": args.vote}})
    if len(found) != 1:
        raise SystemExit("STOP: the program keeps no history of %s" % args.vote)
    rows, starts = validator(found[0]), began(accounts(args.rpc, 131352)[0])
    tips = {x["epoch"]: (x.get("mev_rewards") or 0, x.get("mev_commission_bps")) for x in read(TIPS + args.vote)}
    whole = [e for e in sorted(rows) if starts.get(e) and starts.get(e + 1) and earned(rows, tips, e)][-args.epochs:]
    if not whole:
        raise SystemExit("STOP: no finished epoch since %d" % FIRST)
    print("epoch   stake, SOL  commission  inflation %     MEV %    fees %")
    for e in whole:
        a = earned(rows, tips, e)
        print("%5d %12s %10s%%   %10.6f %9.6f %9.6f" % (e, format(rows[e]["stake"] // 10 ** 9, ","), rows[e]["commission"], 100 * a[0], 100 * a[1], 100 * a[2]))
    inflation, rest = yearly([earned(rows, tips, e) for e in whole], [starts[e + 1] - starts[e] for e in whole])
    print("At the pace of these %d epochs: %.2f%% a year, %.2f%% inflation and %.2f%% MEV and fees" % (len(whole), inflation + rest, inflation, rest))
    if whole[-1] == max(e for e in starts if starts.get(e + 1)) and whole[-1] not in tips:
        print("The tips of epoch %d are not known yet, ask again in a few hours" % whole[-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
