#!/usr/bin/env python3
"""The stake of known accounts in past epochs, exactly, from the chain.

Finds every stake account of one stake authority, reads the reward of each account for every
finished epoch and works back from the stake of today. Writes one plan per epoch for
split_row.py, and compares it with what the published snapshots hold.

  stake_history.py --staker KEY --definition row.json --from-row FOUNDATION --snapshots DIR --out DIR [--rpc URL]

The RPC address may come from the environment (RPC_URL), so that a key never stands in a
command line. Python standard library only.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

STAKE = "Stake11111111111111111111111111111111111111"
NEVER = 2 ** 64 - 1
PER_CALL = 32      # the public node takes no more addresses in one getInflationReward
AT_ONCE = 4        # each of these calls takes the node 10-15 seconds


class Rpc:
    def __init__(self, url, pause=1.0, attempts=6, cool_down=12.0, sleep=time.sleep):
        self.url, self.pause, self.attempts, self.cool_down, self.sleep = url, pause, attempts, cool_down, sleep

    def __call__(self, method, params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        problem = ""
        for attempt in range(self.attempts):
            self.sleep(self.pause if attempt == 0 else self.cool_down * attempt)
            try:
                request = urllib.request.Request(self.url, body, {"Content-Type": "application/json", "User-Agent": "StakeMap"})
                with urllib.request.urlopen(request, timeout=90) as answer:
                    data = json.loads(answer.read().decode("utf-8"))
                if "error" not in data:
                    return data["result"]
                problem = str(data["error"])[:200]
                if data["error"].get("code") == -32602:  # wrong parameters: asking again does not help
                    break
            except urllib.error.HTTPError as e:
                problem = "HTTP %d" % e.code
            except (OSError, ValueError) as e:
                problem = type(e).__name__  # the address may hold a key: never print the message
        raise SystemExit("STOP: %s does not answer: %s" % (method, problem))


def accounts_of(rpc, staker):
    result = rpc("getProgramAccounts", [STAKE, {"encoding": "jsonParsed", "filters": [{"memcmp": {"offset": 12, "bytes": staker}}]}])
    found = []
    for item in result:
        info = item["account"]["data"]["parsed"]["info"]
        if not info.get("stake"):
            continue
        d = info["stake"]["delegation"]
        found.append({"account": item["pubkey"], "withdrawer": info["meta"]["authorized"]["withdrawer"], "vote": d["voter"],
                      "now": int(d["stake"]), "on": int(d["activationEpoch"]), "off": int(d["deactivationEpoch"])})
    return sorted(found, key=lambda a: a["account"])


def rewards_of(rpc, accounts, last, cache=None):
    """{account: {epoch: lamports}} for every finished epoch after the activation.
    The answers are kept in the file `cache`: a finished epoch never changes, so a stopped run goes on."""
    known = {}
    if cache and os.path.exists(cache):
        with open(cache, encoding="utf-8") as f:
            known = json.load(f)
    jobs = []
    for epoch in range(min(a["on"] for a in accounts) + 1, last + 1):
        some = [a["account"] for a in accounts if a["on"] < epoch and str(epoch) not in known.get(a["account"], {})]
        jobs += [(epoch, some[i:i + PER_CALL]) for i in range(0, len(some), PER_CALL)]
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for (epoch, some), answer in zip(jobs, pool.map(lambda job: rpc("getInflationReward", [job[1], {"epoch": job[0]}]), jobs)):
            for account, r in zip(some, answer):
                known.setdefault(account, {})[str(epoch)] = int(r["amount"]) if r else 0
            if cache:
                with open(cache + ".part", "w", encoding="utf-8") as f:
                    json.dump(known, f)
                os.replace(cache + ".part", cache)
    return {a["account"]: {int(e): r for e, r in known.get(a["account"], {}).items() if a["on"] < int(e) <= last} for a in accounts}


def in_epoch(account, rewards, epoch):
    """active, activating, deactivating at the end of the epoch; None before the delegation.
    The reward for epoch K is added in the first blocks of K + 1. A delegation is taken as warmed up
    after one epoch: true while far less than 9% of the network's stake moves at once."""
    if epoch < account["on"]:
        return None
    start = account["now"] - sum(rewards.values())
    stake = start + sum(r for k, r in rewards.items() if k < epoch)
    if epoch == account["on"]:
        return 0, stake, 0
    if epoch < account["off"]:
        return stake, 0, 0
    return (stake, 0, stake) if epoch == account["off"] else (0, 0, 0)


def main():
    p = argparse.ArgumentParser()
    for name in ("--staker", "--definition", "--from-row", "--snapshots", "--out"):
        p.add_argument(name, required=True)
    p.add_argument("--withdrawer", help="only accounts with this withdraw authority")
    p.add_argument("--after", default="FOUNDATION_2", help="the new row stands after this one")
    p.add_argument("--rpc", default=os.environ.get("RPC_URL", "https://api.mainnet-beta.solana.com"))
    p.add_argument("--note", default="")
    args = p.parse_args()
    rpc = Rpc(args.rpc)
    with open(args.definition, encoding="utf-8") as f:
        row = json.load(f)
    current = int(rpc("getEpochInfo", [])["epoch"])
    accounts = [a for a in accounts_of(rpc, args.staker) if not args.withdrawer or a["withdrawer"] == args.withdrawer]
    os.makedirs(args.out, exist_ok=True)
    rewards = rewards_of(rpc, accounts, current - 1, os.path.join(args.out, "rewards.json"))
    with open(os.path.join(args.out, "accounts.json"), "w", encoding="utf-8") as f:
        json.dump({"epoch": current, "accounts": accounts, "rewards": rewards}, f, indent=1)

    bad = 0
    for name in sorted(os.listdir(args.snapshots)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(args.snapshots, name), encoding="utf-8") as f:
            snapshot = json.load(f)
        epoch = snapshot["metadata"]["epoch"]
        held = {v["info"]["vote_pubkey"]: next((x for x in v["aggregations"]["by_pool"] if x["name"] == args.from_row), None) for v in snapshot["validators"]}
        moves = {}
        for a in accounts:
            numbers = in_epoch(a, rewards[a["account"]], epoch)
            if numbers is None:
                continue
            m = moves.setdefault(a["vote"], {"vote": a["vote"], "from": args.from_row, "active": 0, "activating": 0, "deactivating": 0, "count": 0})
            for key, value in zip(("active", "activating", "deactivating"), numbers):
                m[key] += value
            m["count"] += 1
        if not moves:
            continue
        alone, wrong = 0, []
        for vote, m in moves.items():
            x = held.get(vote)
            if x is None:
                wrong.append((vote, "not in the snapshot"))
            elif x["count"] == m["count"]:  # nothing else in the row: the numbers have to be equal
                gap = max(abs(x[k + "_lamports"] - m[k]) for k in ("active", "activating", "deactivating"))
                alone += 1
                if gap:
                    wrong.append((vote, "off by %d lamports" % gap))
            elif any(x[k + "_lamports"] < m[k] for k in ("active", "activating", "deactivating")) or x["count"] < m["count"]:
                wrong.append((vote, "the row holds less"))
        bad += len(wrong)
        print("epoch %d: %d validators, %.3f SOL active, %.3f activating; %d stand alone in the row, %d wrong %s" % (
            epoch, len(moves), sum(m["active"] for m in moves.values()) / 1e9, sum(m["activating"] for m in moves.values()) / 1e9, alone, len(wrong), wrong[:3]))
        with open(os.path.join(args.out, "%d.moves.json" % epoch), "w", encoding="utf-8") as f:
            json.dump({"note": args.note, "definition": row, "after": args.after, "moves": list(moves.values())}, f, indent=1)
    print("RESULT: %s" % ("OK" if not bad else "STOP, %d numbers do not fit" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
