#!/usr/bin/env python3
"""What the token of a stake pool was worth in SOL, now and in any past epoch.

The account of a pool holds its SOL and the number of its tokens, so the price of today is a
division. The past is not stored anywhere, but every deposit and every withdrawal shows it: SOL
that came in against the tokens minted for it, SOL that went out against the tokens burned.
This tool finds one near the end of every epoch you ask for and names the transaction, so that
anybody can check the price.

  pool_price.py --pool ADDRESS [--epochs 820,1036,1096] [--rpc URL]

Works with every pool of the SPL stake pool program and its two copies by Sanctum. The RPC
address may come from the environment (RPC_URL), so that a key never stands in a command line.
A public node is enough, it takes a few seconds per epoch. Python standard library only.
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

PROGRAMS = ("SPoo1Ku8WFXoNDMHPsrGSTSG1Y47rzgn41SLUNakuHy", "SP12tWFxD9oJsVWNavTTBZvMbA6gkAmxtVgxdqvyvhY", "SPMBzsVUuoHA4Jm6KunbsotaahvVikZs1JyTW6iJvbn")
SLOTS = 432000
SMALL = 10 ** 8                 # below 0.1 SOL the rounding begins to show
A = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


class Rpc:
    def __init__(self, url, pause=1.1, sleep=time.sleep):
        self.url, self.pause, self.sleep = url, pause, sleep

    def __call__(self, method, params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        problem = ""
        for wait in (self.pause, 11, 20, 30, 40):
            self.sleep(wait)
            try:
                request = urllib.request.Request(self.url, body, {"Content-Type": "application/json", "User-Agent": "StakeMap"})
                with urllib.request.urlopen(request, timeout=90) as answer:
                    data = json.loads(answer.read().decode("utf-8"))
                if "error" not in data:
                    return data["result"]
                problem = str(data["error"])[:160]
                if data["error"].get("code") in (-32007, -32009, -32004):      # this slot has no block
                    return None
            except urllib.error.HTTPError as e:
                problem = "HTTP %d" % e.code
            except (OSError, ValueError) as e:
                problem = type(e).__name__      # the address may hold a key: never print the message
        raise SystemExit("STOP: %s does not answer: %s" % (method, problem))


def b58decode(text):
    n = 0
    for c in text:
        n = n * 58 + A.index(c)
    return b"\0" * (len(text) - len(text.lstrip("1"))) + n.to_bytes((n.bit_length() + 7) // 8, "big")


def b58encode(raw):
    n, out = int.from_bytes(raw, "big"), ""
    while n:
        n, r = divmod(n, 58)
        out = A[r] + out
    return "1" * (len(raw) - len(raw.lstrip(b"\0"))) + out


def read_pool(raw):
    """The head of a StakePool account (borsh)."""
    lamports, tokens, epoch = struct.unpack_from("<QQQ", raw, 258)
    return {"mint": b58encode(raw[162:194]), "fees_to": b58encode(raw[194:226]), "lamports": lamports, "tokens": tokens, "epoch": epoch}


def calls(transaction):
    """Every instruction with those that follow it inside the same outer one."""
    inner = {g["index"]: g["instructions"] for g in transaction["meta"].get("innerInstructions") or []}
    for n, first in enumerate(transaction["transaction"]["message"]["instructions"]):
        line = [first] + inner.get(n, [])
        for k, one in enumerate(line):
            yield one, line[k + 1:]


def amount(info):
    return int(info.get("amount") or info["tokenAmount"]["amount"])


def price_of(transaction, pool, mint):
    """(price, what it was), None when this transaction is no deposit or withdrawal of the pool."""
    keys = [k["pubkey"] for k in transaction["transaction"]["message"]["accountKeys"]]
    for one, rest in calls(transaction):
        if one.get("programId") not in PROGRAMS or pool not in (one.get("accounts") or []):
            continue
        data = b58decode(one["data"])
        minted = burned = taken = parted = 0
        for x in rest:
            parsed = x.get("parsed")
            if x.get("programId") in PROGRAMS or minted and not isinstance(parsed, dict):
                break
            if not isinstance(parsed, dict):
                continue
            kind, info = parsed.get("type"), parsed.get("info") or {}
            if kind in ("mintTo", "mintToChecked") and info.get("mint") == mint:
                minted += amount(info)          # the owner, the fee of the pool and the one who brought him
            elif minted:
                break
            elif kind in ("burn", "burnChecked") and info.get("mint") == mint and not burned:
                burned = amount(info)
            elif x.get("program") == "stake" and kind == "withdraw" and not taken:
                taken = int(info["lamports"])
            elif x.get("program") == "stake" and kind == "split" and not parted:
                parted = int(info["lamports"])
        lamports, tokens, what = 0, minted, ""
        if data[0] in (14, 25):                 # DepositSol
            lamports, what = struct.unpack_from("<Q", data, 1)[0], "deposit of SOL"
        elif data[0] in (9, 23):                # DepositStake: the whole account goes in
            lamports, what = transaction["meta"]["preBalances"][keys.index(one["accounts"][4])], "deposit of stake"
        elif data[0] in (16, 26):               # WithdrawSol
            lamports, tokens, what = taken, burned, "withdrawal of SOL"
        elif data[0] in (10, 24):               # WithdrawStake
            lamports, tokens, what = parted, burned, "withdrawal of stake"
        if lamports >= SMALL and tokens:
            return lamports / tokens, what
    return None


def start(rpc, slot):
    """A signature near this slot: the listing of an address can begin anywhere."""
    for s in range(slot, slot - 40, -1):
        block = rpc("getBlock", [s, {"transactionDetails": "signatures", "rewards": False, "maxSupportedTransactionVersion": 1}])
        if block and block["signatures"]:
            return block["signatures"][0]
    raise SystemExit("STOP: no block near slot %d" % slot)


def listed(rpc, address, before, first_slot, pages=3):
    out = []
    for _ in range(pages):
        page = rpc("getSignaturesForAddress", [address, {"limit": 1000, "before": before}]) or []
        out += [(x["slot"], x["signature"]) for x in page if not x["err"] and x["slot"] >= first_slot]
        if len(page) < 1000 or page[-1]["slot"] < first_slot:
            break
        before = page[-1]["signature"]
    return out


def find(rpc, pool, head, epoch, tries=25):
    """The last deposit or withdrawal of this epoch: (price, what, slot, signature)."""
    begins = epoch * SLOTS
    before, seen = start(rpc, begins + SLOTS - 500), set()
    # little else touches the account that takes the fees; when it was another one at that time,
    # whatever names both the pool and its token will do
    for way in ("fees", "both"):
        if way == "fees":
            some = listed(rpc, head["fees_to"], before, begins)
        else:
            tokens = {s for _, s in listed(rpc, head["mint"], before, begins)}
            some = [x for x in listed(rpc, pool, before, begins) if x[1] in tokens]
        for slot, signature in [x for x in some if x[1] not in seen][:tries]:
            seen.add(signature)
            transaction = rpc("getTransaction", [signature, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 1}])
            found = transaction and price_of(transaction, pool, head["mint"])
            if found:
                return found + (slot, signature)
    return None


def main(argv=None, rpc=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pool", required=True)
    p.add_argument("--epochs", default="", help="past epochs, separated by commas")
    p.add_argument("--rpc", default=os.environ.get("RPC_URL") or "https://api.mainnet-beta.solana.com")
    args = p.parse_args(argv)
    rpc = rpc or Rpc(args.rpc)
    account = rpc("getAccountInfo", [args.pool, {"encoding": "base64"}])["value"]
    if not account or account["owner"] not in PROGRAMS:
        raise SystemExit("STOP: %s is not the account of a stake pool" % args.pool)
    head = read_pool(base64.b64decode(account["data"][0]))
    now = head["lamports"] / head["tokens"]
    print("epoch  price in SOL   1,000 SOL of then today   from")
    for epoch in sorted({int(e) for e in args.epochs.split(",") if e.strip()}):
        found = find(rpc, args.pool, head, epoch)
        if found:
            print("%5d  %.9f    %18.2f        %s %s" % (epoch, found[0], 1000 * now / found[0], found[1], found[3]), flush=True)
        else:
            print("%5d  no deposit or withdrawal found" % epoch, flush=True)
    print("%5d  %.9f    %18.2f        the account of the pool" % (head["epoch"], now, 1000))
    return 0


if __name__ == "__main__":
    sys.exit(main())
