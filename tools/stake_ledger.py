#!/usr/bin/env python3
"""The chronology of a stake authority: every transaction it signed, as stake events.

A program that delegates by hand has few transactions, so its whole history is read exactly:
which stake accounts it ever held (closed ones too), who received stake, when and how much.

  stake_ledger.py --authority KEY --out FILE [--cache DIR] [--rpc URL]

The RPC address may come from the environment (RPC_URL). Python standard library only.
"""
import argparse, gzip, json, os, sys, time, urllib.error, urllib.request

SLOTS = 432000
KEEP = {"delegate", "split", "merge", "deactivate", "withdraw", "authorize", "authorizeWithSeed", "authorizeChecked", "initialize",
        "initializeChecked", "moveStake", "moveLamports", "deactivateDelinquent"}


class Rpc:
    def __init__(self, url, pause=0.55, sleep=time.sleep):
        self.url, self.pause, self.sleep = url, pause, sleep

    def __call__(self, method, params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        problem = ""
        for wait in (self.pause, 6, 12, 25, 40):
            self.sleep(wait)
            try:
                q = urllib.request.Request(self.url, body, {"Content-Type": "application/json", "User-Agent": "StakeMap"})
                with urllib.request.urlopen(q, timeout=60) as r:
                    d = json.loads(r.read().decode("utf-8"))
                if "error" not in d:
                    return d["result"]
                problem = str(d["error"])[:160]
            except urllib.error.HTTPError as e:
                problem = "HTTP %d" % e.code
            except (OSError, ValueError) as e:
                problem = type(e).__name__     # the address may hold a key: never print the message
        raise SystemExit("STOP: %s does not answer: %s" % (method, problem))


def signatures(rpc, address):
    out, before = [], None
    while True:
        page = rpc("getSignaturesForAddress", [address, {"limit": 1000, **({"before": before} if before else {})}])
        out += [x for x in page if not x["err"]]
        if len(page) < 1000:
            return out[::-1]
        before = page[-1]["signature"]


def transaction(rpc, signature, cache):
    path = os.path.join(cache, signature + ".json.gz")
    if os.path.exists(path):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    t = rpc("getTransaction", [signature, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 1}])
    if t is None:
        raise SystemExit("STOP: the node does not have the transaction %s" % signature)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(t, f)
    return t


def events_of(t, signature):
    """Stake instructions in the order they ran, inner ones right after the instruction that called them."""
    inner = {x["index"]: x["instructions"] for x in t["meta"].get("innerInstructions") or []}
    order = []
    for i, instruction in enumerate(t["transaction"]["message"]["instructions"]):
        order += [instruction] + inner.get(i, [])
    out = []
    for x in order:
        p = x.get("parsed")
        if x.get("program") != "stake" or not isinstance(p, dict) or p.get("type") not in KEEP:
            continue
        i = p["info"]
        e = {"time": t["blockTime"], "epoch": t["slot"] // SLOTS, "type": p["type"], "account": i.get("stakeAccount") or i.get("source"), "by": i.get("stakeAuthority") or i.get("withdrawAuthority") or i.get("authority")}
        for name, key in (("new", "newSplitAccount"), ("into", "destination"), ("vote", "voteAccount"), ("lamports", "lamports"), ("authority", "newAuthority"), ("which", "authorityType")):
            if i.get(key) is not None:
                e[name] = i[key]
        out.append({**e, "signature": signature})
    return out


def accounts_in(events, authority):
    """Every stake account the authority ever held: it signed for the account, received it, or split it off."""
    held = set()
    for e in events:
        if e["by"] == authority and e["account"]:
            held.add(e["account"])
        if e["type"] == "split" and e.get("new") and e["account"] in held:
            held.add(e["new"])
        if e["type"].startswith("authorize") and e.get("authority") == authority and e["account"]:
            held.add(e["account"])
    return sorted(held)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--authority", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="ledger_cache")
    ap.add_argument("--rpc", default=os.environ.get("RPC_URL", "https://api.mainnet-beta.solana.com"))
    args = ap.parse_args()
    rpc = Rpc(args.rpc)
    os.makedirs(args.cache, exist_ok=True)
    found = signatures(rpc, args.authority)
    events = [e for x in found for e in events_of(transaction(rpc, x["signature"], args.cache), x["signature"])]
    held = accounts_in(events, args.authority)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"authority": args.authority, "transactions": len(found), "accounts": held, "events": events}, f, indent=1)
    kinds = {}
    for e in events:
        kinds[e["type"]] = kinds.get(e["type"], 0) + 1
    print("%d transactions, %d stake accounts, %s" % (len(found), len(held), kinds))
    print("RESULT: OK")


if __name__ == "__main__":
    sys.exit(main())
