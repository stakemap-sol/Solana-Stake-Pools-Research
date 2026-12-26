#!/usr/bin/env python3
"""Move known stake accounts from one registry row to another inside a published snapshot.

A registry row that is added later (or split off an older one) does not exist in the snapshots
of past epochs. When the accounts and their stake in that epoch are known, this tool rebuilds
the snapshot as the checker would have written it with the new row. It touches only the
validators named in the moves; every other byte of the file stays as it was.

  split_row.py SNAPSHOT MOVES OUT

MOVES is JSON: {"note": "...", "definition": {registry row}, "after": "FOUNDATION",
  "moves": [{"vote": "...", "from": "FOUNDATION", "active": 0, "activating": 0, "deactivating": 0, "count": 1}]}
Python standard library only.
"""
import json
import sys

FIELDS = (("count", "count"), ("active", "active_lamports"), ("deactivating", "deactivating_lamports"), ("activating", "activating_lamports"))


def percent(active, total):
    """As the checker writes it. In 6 entries of 10,000 its last digit (1e-12) is one lower."""
    return "%.12f" % (active / total) if total else "0.000000000000"


def entry(name, total, numbers, keys):
    return {"name": name, "count": numbers["count"], "percent": percent(numbers["active_lamports"], total),
            "active_lamports": numbers["active_lamports"], "deactivating_lamports": numbers["deactivating_lamports"],
            "activating_lamports": numbers["activating_lamports"], "authority_keys": keys}


def roll_up(pools, field, definitions, total, old):
    """by_group or by_category from by_pool: old names keep their places, new ones go to the end."""
    sums, keys = {}, {}
    for p in pools:
        name = definitions[p["name"]][field] if p["name"] in definitions else "OTHER"
        s = sums.setdefault(name, {k: 0 for _, k in FIELDS})
        for _, k in FIELDS:
            s[k] += p[k]
        for key in p["authority_keys"]:
            if key not in keys.setdefault(name, []):
                keys[name].append(key)
    order = [e["name"] for e in old if e["name"] in sums] + [n for n in sums if n not in {e["name"] for e in old}]
    before = {e["name"]: e for e in old}
    result = []
    for name in order:
        known = before.get(name, {}).get("authority_keys", [])
        same = [k for k in known if k in keys[name]]  # the order of the keys as it was
        result.append(entry(name, total, sums[name], same + [k for k in keys[name] if k not in same]))
    return result


def split(snapshot, plan):
    """Change the snapshot in place. Returns the moved sums."""
    new = plan["definition"]
    definitions = {d["short_name"]: d for d in snapshot["pool_definitions"]}
    if new["short_name"] in definitions:
        raise ValueError("the snapshot has the row %s already" % new["short_name"])
    if any(d["public_key"] == new["public_key"] for d in definitions.values()):
        raise ValueError("the key of %s is in the registry of this snapshot already" % new["short_name"])
    at = [d["short_name"] for d in snapshot["pool_definitions"]].index(plan["after"]) + 1
    like = snapshot["pool_definitions"][0]
    snapshot["pool_definitions"].insert(at, {k: new[k] for k in like})
    definitions[new["short_name"]] = new

    validators = {v["info"]["vote_pubkey"]: v for v in snapshot["validators"]}
    moved, seen = {k: 0 for k, _ in FIELDS}, set()
    for move in plan["moves"]:
        vote = move["vote"]
        if vote in seen:
            raise ValueError("two moves for %s: add them up first" % vote)
        seen.add(vote)
        if vote not in validators:
            raise ValueError("no validator %s in this snapshot" % vote)
        v = validators[vote]
        pools, total = v["aggregations"]["by_pool"], v["totals"]["total_active_lamports"]
        source = next((p for p in pools if p["name"] == move["from"]), None)
        if source is None:
            raise ValueError("%s has no stake in the row %s" % (vote, move["from"]))
        for short, k in FIELDS:
            source[k] -= move[short]
            moved[short] += move[short]
            if source[k] < 0:
                raise ValueError("%s: more %s than the row %s holds" % (vote, short, move["from"]))
        source["percent"] = percent(source["active_lamports"], total)
        if source["count"] == 0:
            if any(source[k] for _, k in FIELDS):
                raise ValueError("%s: no accounts left in %s but %d lamports" % (vote, move["from"], source["active_lamports"]))
            pools.remove(source)
        pools.append(entry(new["short_name"], total, {k: move[short] for short, k in FIELDS}, [new["public_key"]]))
        for level, field in (("by_group", "group"), ("by_category", "category")):
            v["aggregations"][level] = roll_up(pools, field, definitions, total, v["aggregations"][level])
    snapshot["script_info"].setdefault("regrouped", []).append({"row": new["short_name"], "note": plan.get("note", ""), "validators": len(seen)})
    return moved


def dump(snapshot):
    return json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n"


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        text = f.read()
    snapshot = json.loads(text)
    if dump(snapshot) != text:
        sys.exit("STOP: this snapshot is written in another form, the rest of the file would change")
    with open(sys.argv[2], encoding="utf-8") as f:
        plan = json.load(f)
    moved = split(snapshot, plan)
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        f.write(dump(snapshot))
    print("epoch %s: %d validators, %.3f SOL active, %.3f activating, %.3f deactivating, %d accounts -> %s" % (
        snapshot["metadata"]["epoch"], len(plan["moves"]), moved["active"] / 1e9, moved["activating"] / 1e9, moved["deactivating"] / 1e9,
        moved["count"], plan["definition"]["short_name"]))


if __name__ == "__main__":
    main()
