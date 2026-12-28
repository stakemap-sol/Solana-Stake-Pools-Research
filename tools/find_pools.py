#!/usr/bin/env python3
"""Find every stake pool of the network and tell which ones StakeMap does not name yet.

The three stake pool programs share one account layout: the account of a pool names its list of
validators, and the pool's authority (stake and withdraw at once) is derived from its address.
So a pool is found without a search over stake accounts, and it is matched with the registry by
its authority key, never by its name: names change.

  find_pools.py --registry stakepools_list.csv --out pools.json [--min-sol 1] [--rpc URL]

The RPC address may come from the environment (RPC_URL), also several with a space between them:
the next one is asked when one does not serve a method. Python standard library only.
"""
import argparse, base64, csv, hashlib, json, os, sys, time, urllib.error, urllib.request

PROGRAMS = {"SPoo1Ku8WFXoNDMHPsrGSTSG1Y47rzgn41SLUNakuHy": "SPL stake pool",
            "SP12tWFxD9oJsVWNavTTBZvMbA6gkAmxtVgxdqvyvhY": "Sanctum, one validator",
            "SPMBzsVUuoHA4Jm6KunbsotaahvVikZs1JyTW6iJvbn": "Sanctum, many validators"}
METADATA = "metaqbxxUerdq28cj1RbAWkYQm3ybzjb6a8bt518x1s"
SOL, DUST = 10 ** 9, 10 * 10 ** 9     # a pool leaves up to 10 SOL with a validator it has left
A = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
P = 2 ** 255 - 19
D = -121665 * pow(121666, P - 2, P) % P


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


def on_curve(raw):
    y = int.from_bytes(raw, "little") & (1 << 255) - 1
    if y >= P:
        return False
    u, v = (y * y - 1) % P, (D * y * y + 1) % P
    x2 = u * pow(v, P - 2, P) % P
    return x2 == 0 or pow(x2, (P - 1) // 2, P) == 1


def derive(program, *seeds):
    """find_program_address: the first bump whose address is not on the curve."""
    for bump in range(255, -1, -1):
        raw = hashlib.sha256(b"".join(seeds) + bytes([bump]) + b58decode(program) + b"ProgramDerivedAddress").digest()
        if not on_curve(raw):
            return b58encode(raw)
    raise ValueError("no address")


GONE = (-32601, -32010)                  # this node does not know the method, or does not serve it for this program


class Rpc:
    """Asks a node of Solana. Several addresses may stand in the url, with a space between them: the
    next one is asked when a node does not serve a method (then for the rest of the run) or stays
    busy (then for this one request). From Agave 5.0 on a validator serves few reads, and what the
    public nodes will do is not announced."""

    def __init__(self, url, pause=1.0, sleep=time.sleep):
        self.urls, self.pause, self.sleep, self.refused = url.split(), pause, sleep, set()

    def ask(self, url, body):
        """(answer, problem, does this node not serve it at all)"""
        try:
            q = urllib.request.Request(url, body, {"Content-Type": "application/json", "User-Agent": "StakeMap"})
            with urllib.request.urlopen(q, timeout=120) as r:
                d = json.loads(r.read().decode("utf-8"))
            if "error" not in d:
                return d, "", False
            return None, str(d["error"])[:160], isinstance(d["error"], dict) and d["error"].get("code") in GONE
        except urllib.error.HTTPError as e:
            return None, "HTTP %d" % e.code, e.code in (403, 404, 405, 410, 501) and len(self.urls) > 1
        except (OSError, ValueError) as e:
            return None, type(e).__name__, False     # the address may hold a key: never print the message

    def __call__(self, method, params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        what = "%s %s" % (method, params[0]) if method == "getProgramAccounts" else method
        problem = ""
        for turn, wait in enumerate((self.pause, 12, 25, 40, 60)):
            self.sleep(wait)
            for n, url in enumerate(self.urls, 1):
                if (n, what) in self.refused:
                    continue
                answer, problem, gone = self.ask(url, body)
                if answer:
                    return answer["result"]
                if gone:
                    self.refused.add((n, what))
                    if len(self.urls) > n:
                        print("node %d does not serve %s (%s), the next one is asked" % (n, method, problem))
                elif turn == 0:
                    break                # busy: the same node once more before the next one is asked
            if all((n, what) in self.refused for n in range(1, len(self.urls) + 1)):
                break
        raise SystemExit("STOP: %s does not answer: %s" % (method, problem))


def data_of(rpc, addresses, length=None):
    """{address: bytes} of the accounts that exist."""
    out, addresses = {}, list(dict.fromkeys(addresses))
    for i in range(0, len(addresses), 100):
        part = addresses[i:i + 100]
        options = {"encoding": "base64"}
        if length:
            options["dataSlice"] = {"offset": 0, "length": length}
        for address, a in zip(part, rpc("getMultipleAccounts", [part, options])["value"]):
            if a:
                out[address] = base64.b64decode(a["data"][0])
    return out


def read_pool(raw):
    """The head of a StakePool account (borsh)."""
    n = lambda at: int.from_bytes(raw[at:at + 8], "little")
    return {"manager": b58encode(raw[1:33]), "staker": b58encode(raw[33:65]), "validator_list": b58encode(raw[98:130]),
            "reserve": b58encode(raw[130:162]), "mint": b58encode(raw[162:194]), "total_lamports": n(258), "updated_epoch": n(274)}


def read_list(raw):
    """[(vote, active, transient)]: type u8 = 2, room u32, count u32, then 73 bytes for each validator."""
    if len(raw) < 9 or raw[0] != 2:
        return []
    out = []
    for i in range(int.from_bytes(raw[5:9], "little")):
        at = 9 + 73 * i
        out.append((b58encode(raw[at + 41:at + 73]), int.from_bytes(raw[at:at + 8], "little"), int.from_bytes(raw[at + 8:at + 16], "little")))
    return out


def read_metadata(raw):
    """name, symbol, uri of a token (Metaplex: key u8, update authority, mint, then three strings)."""
    out, at = [], 65
    for _ in range(3):
        size = int.from_bytes(raw[at:at + 4], "little")
        if size > 1000:
            return ["", "", ""]
        out.append(raw[at + 4:at + 4 + size].decode("utf-8", "replace").replace("\0", "").strip())
        at += 4 + size
    return out


def kind_of(validators):
    """What the word pool means here: it spreads stake over many, over a few, or is the token of one validator."""
    return "spread" if validators > 5 else "few" if validators > 1 else "single" if validators == 1 else "empty"


def discover(rpc, min_sol):
    pools = []
    for program, title in PROGRAMS.items():
        found = rpc("getProgramAccounts", [program, {"encoding": "base64", "dataSlice": {"offset": 0, "length": 282}, "filters": [{"memcmp": {"offset": 0, "bytes": "2"}}]}])
        for item in found:
            raw = base64.b64decode(item["account"]["data"][0])
            if len(raw) >= 282 and raw[0] == 1:
                pools.append({"pool": item["pubkey"], "program": title, "program_id": program, **read_pool(raw)})
    everything = len(pools)
    pools = [p for p in pools if p["total_lamports"] >= min_sol * SOL]
    lists = data_of(rpc, [p["validator_list"] for p in pools])
    for p in pools:
        rows = read_list(lists.get(p["validator_list"], b""))
        p["authority"] = derive(p["program_id"], b58decode(p["pool"]), b"withdraw")
        p["active_lamports"] = sum(a for _, a, _ in rows)
        p["validators"] = {v: a for v, a, _ in rows if a > DUST}
        p["kind"] = kind_of(len(p["validators"]))
        p["metadata"] = derive(METADATA, b"metadata", b58decode(METADATA), b58decode(p["mint"]))
    texts = data_of(rpc, [p["metadata"] for p in pools], 420)
    for p in pools:
        p["name"], p["symbol"], p["uri"] = read_metadata(texts[p["metadata"]]) if p["metadata"] in texts else ("", "", "")
    return everything, sorted(pools, key=lambda p: -p["active_lamports"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-sol", type=float, default=1)
    ap.add_argument("--rpc", default=os.environ.get("RPC_URL", "https://api.mainnet-beta.solana.com"))
    args = ap.parse_args()
    with open(args.registry, encoding="utf-8", newline="") as f:
        known = {r["public_key"]: r for r in csv.DictReader(f)}
    everything, pools = discover(Rpc(args.rpc), args.min_sol)
    for p in pools:
        p["row"] = known.get(p["authority"], {}).get("short_name")
    new = [p for p in pools if not p["row"]]
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(pools, f, indent=1, ensure_ascii=False)
    total = lambda some: sum(p["active_lamports"] for p in some) / SOL
    print("%d pools exist, %d hold %g SOL or more: %d in the registry (%.0f SOL), %d not (%.0f SOL)" % (
        everything, len(pools), args.min_sol, len(pools) - len(new), total(pools) - total(new), len(new), total(new)))
    for p in new[:12]:
        print("  %-12s %-34s %-7s %3d validators %10.0f SOL" % (p["symbol"][:12], p["name"][:34], p["kind"], len(p["validators"]), p["active_lamports"] / SOL))
    print("RESULT: OK")


if __name__ == "__main__":
    sys.exit(main())
