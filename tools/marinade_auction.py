#!/usr/bin/env python3
"""What a validator gets in Marinade's stake auction, and what more bond or another bid would have brought.

Marinade gives its stake in an auction, once per epoch. Every validator offers its stakers something: inflation and
MEV after its commission, a part of its block rewards, and a bid that is paid from a bond. The best offers get stake
first, each up to a limit: what the bond covers, what the validator asks for, a fixed part of the pool, and the room
that its hosting company and its country have left. The offer of the last one that got some is the price, and a winner
pays from its bond only what its other rewards lack to reach it.

Marinade publishes every auction with its settings and its result. This program reads the newest one, holds it once
more by the published rules and says for how many validators the same stake comes out. Then it holds it again with
the bond, the bid or the wish that you give it.

  marinade_auction.py --vote VOTE_ACCOUNT [--bond SOL] [--bid SOL] [--wants SOL] [--epoch N]

A bid is SOL per 1,000 SOL of stake and epoch. It is what would have happened with everybody else unchanged, and no
promise for the next auction. Python standard library only, no key.
"""
import argparse
import gzip
import json
import math
import re
import sys
import time
import urllib.error
import urllib.request

REPO = "marinade-finance/ds-sam-pipeline"
LIST = "https://api.github.com/repos/%s/git/trees/main:auctions" % REPO
FILES = "https://raw.githubusercontent.com/%s/main/auctions" % REPO
ENOUGH = 1e-4                   # SOL: what is left below it counts as nothing
SAME = 1003                     # since this epoch the rules have been the ones below


def read(url):
    problem = ""
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "StakeMap", "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(request, timeout=120) as answer:
                raw = answer.read()
            return json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)
        except urllib.error.HTTPError as e:
            problem = "HTTP %d" % e.code
        except (OSError, ValueError) as e:
            problem = type(e).__name__
    raise SystemExit("STOP: no answer from %s: %s" % (url, problem))


def folder(names, epoch=None):
    """(epoch, "1126.39275") of the newest auction, or of the last one that was held in this epoch"""
    found = sorted((int(m.group(1)), int(m.group(2))) for m in (re.fullmatch(r"(\d+)\.(\d+)", n) for n in names) if m)
    found = [x for x in found if epoch in (None, x[0])]
    if not found:
        raise SystemExit("STOP: there is no auction of epoch %s" % epoch)
    return found[-1][0], "%d.%d" % found[-1]


def covers(v, bond, rules, reserve):
    """SOL of stake that a bond is good for (ds-sam, constraints.ts: bondStakeCapSam). `reserve`: what the pool expects to charge per 1,000 SOL."""
    least, reserve = rules["minBondBalanceSol"], reserve / 1000
    if bond < 0.8 * least:
        return 0.0
    rewards = v["revShare"]["onchainDistributedPmpe"] / 1000 + reserve
    low, high = rules["minBondEpochs"] * reserve, rules["idealBondEpochs"] * reserve
    free = min(v.get("unprotectedStakeCapSol") or 0, bond / high) if high > 0 else v.get("unprotectedStakeCapSol") or 0
    most = max(0, bond - free * low) / (rewards + low)
    usual = max(0, bond - free * high) / (rewards + high)
    limit = free + min(most, max(usual, v["marinadeActivatedStakeSol"] - free))
    return min(limit, v["marinadeActivatedStakeSol"]) if bond < least else limit


def hold(result, rules, vote=None, bond=None, bid=None, wants=None):
    """({vote account: SOL}, the price), with another bond, bid or wish for one validator"""
    data = result["auctionData"]
    pool, network = data["stakeAmounts"]["marinadeSamTvlSol"], data["stakeAmounts"]["networkTotalSol"]
    most = {kind: (rules["maxNetworkStakeConcentrationPer%sDec" % name] * network, rules["maxMarinadeStakeConcentrationPer%sDec" % name] * pool) for kind, name in (("aso", "Aso"), ("country", "Country"))}
    used, rows, shares = {"aso": {}, "country": {}}, [], [v["revShare"] for v in data["validators"]]
    # the highest offer that the pool expects to win: whoever bids more is charged no more
    expected = max((s["onchainDistributedPmpe"] + s["expectedMaxEffBidPmpe"] for s in shares if rules["minExpectedEffBidPmpe"] < s["expectedMaxEffBidPmpe"] < s["bidPmpe"]), default=None)
    for v in data["validators"]:
        mine = v["voteAccount"] == vote
        its_bond = bond if mine and bond is not None else v["bondBalanceSol"] or 0
        its_bid = bid if mine and bid is not None else v["revShare"]["bidPmpe"]
        its_wish = wants if mine and wants is not None else v["maxStakeWanted"] or 0
        reserve = v["revShare"]["expectedMaxEffBidPmpe"]
        if mine and bid is not None and expected is not None:
            reserve = max(rules["minExpectedEffBidPmpe"], min(bid, expected - v["revShare"]["onchainDistributedPmpe"]))
        cap = min(covers(v, max(its_bond, 0), rules, reserve), max(rules["minMaxStakeWanted"], its_wish if its_wish > 0 else float("inf")), rules["maxMarinadeTvlSharePerValidatorDec"] * pool)
        may = v["samEligible"] or mine and bond is not None and list(v.get("samIneligibilityGates") or []) == ["noBond"]
        rows.append({"vote": v["voteAccount"], "offer": v["revShare"]["totalPmpe"] - v["revShare"]["bidPmpe"] + its_bid if mine and bid is not None else v["revShare"]["totalPmpe"], "may": may, "cap": cap, "won": 0.0, "aso": v["aso"], "country": v["country"]})
        for kind in used:                       # stake of others with the same company and in the same country
            used[kind].setdefault(v[kind], [0.0, 0.0])[0] += v["auctionStake"]["externalActivatedSol"]

    def room(row, group):
        left = [row["cap"] - row["won"]]
        for kind, places in used.items():
            together = sum(x[kind] == row[kind] for x in group)
            left += [(limit - places[row[kind]][n]) / together for n, limit in enumerate(most[kind])]
        return max(0.0, min(left))

    offers, rest, price = {}, pool, float("inf")
    for row in rows:
        if row["may"]:
            offers.setdefault(row["offer"], []).append(row)
    for offer in sorted(offers, reverse=True):
        group = offers[offer]
        while group and rest >= ENOUGH:         # the same offer: the same amount for each, until one has reached its limit
            step = min([rest / len(group)] + [room(row, group) for row in group])
            for row in group:
                row["won"] += step
                for kind, places in used.items():
                    places[row[kind]] = [x + step for x in places[row[kind]]]
            rest -= step * len(group)
            if step >= ENOUGH:
                price = offer
            group = [row for row in group if room(row, [row]) >= ENOUGH]
    return {row["vote"]: row["won"] for row in rows}, price


def pays(v, price, won):
    """SOL that a winner pays from its bond in one epoch"""
    return max(0.0, price - v["revShare"]["onchainDistributedPmpe"]) * won / 1000


def report(result, rules, epoch, vote, bond=None, bid=None, wants=None):
    data = result["auctionData"]
    v = next((x for x in data["validators"] if x["voteAccount"] == vote), None)
    if v is None:
        raise SystemExit("STOP: %s was not in the auction of epoch %d" % (vote, epoch))
    said = {x["voteAccount"]: x["auctionStake"].get("marinadeSamTargetSol") or 0 for x in data["validators"]}
    again, price = hold(result, rules)
    equal = sum(abs(again[k] - x) < 1 for k, x in said.items())
    lines = ["Auction of epoch %d: %s SOL, %d of %d validators won, the price is %.5f SOL an epoch for every 1,000 SOL" % (epoch, format(round(data["stakeAmounts"]["marinadeSamTvlSol"]), ","), sum(x > 0 for x in said.values()), sum(x["samEligible"] for x in data["validators"]), result["winningTotalPmpe"]),
             "Held once more: the same stake for %d of %d validators%s" % (equal, len(said), "" if equal == len(said) else ", other rules were in force then" if epoch < SAME else ", the rules have changed")]
    gates = [g for g in v.get("samIneligibilityGates") or ([] if v["samEligible"] or not v["bondBalanceSol"] else ["the reason is not in the file"]) if g != "noBond"]
    lines.append("%s offers %.5f, its bond is %.2f SOL, it asks for %s: it won %s SOL%s" % (vote, v["revShare"]["totalPmpe"], v["bondBalanceSol"] or 0, "at most %s SOL" % format(round(v["maxStakeWanted"]), ",") if v["maxStakeWanted"] else "no limit",
                 format(round(said[vote]), ","), " and pays %.2f SOL an epoch" % pays(v, price, said[vote]) if said[vote] else ""))
    if gates:
        return lines + ["It could not take part (%s), so a bond or a bid would have changed nothing" % ", ".join(gates)]
    if (bond, bid, wants) != (None, None, None):
        won, at = hold(result, rules, vote, bond, bid, wants)
        lines.append("With %s: %s SOL, for %.2f SOL an epoch" % (" and ".join("%s of %g SOL" % x for x in (("a bond", bond), ("a bid", bid), ("a wish", wants)) if x[1] is not None), format(round(won[vote]), ","), pays(v, at, won[vote])))
    needed = max(0.0, price - (v["revShare"]["totalPmpe"] - v["revShare"]["bidPmpe"]))
    lines += ["The smallest bid that reached the price: %.5f" % (math.ceil(needed * 1e5 - 1e-6) / 1e5), "", "bond, SOL   stake, SOL   SOL an epoch    for an offer that nobody beats, without a wish"]
    for more in sorted({rules["minBondBalanceSol"], 10, 20, 50, 100}):
        won, at = hold(result, rules, vote, more, max(v["revShare"]["bidPmpe"], needed + 1), 0)      # every winner pays the same price, so a high bid costs no more
        lines.append("%9g %12s %14.2f" % (more, format(round(won[vote]), ","), pays(v, at, won[vote])))
    return lines


def main(argv=None):
    p = argparse.ArgumentParser(description="What a validator gets in Marinade's stake auction, and what a larger bond or another bid would have brought.")
    p.add_argument("--vote", required=True, help="vote account of the validator")
    p.add_argument("--bond", type=float, help="SOL in the bond instead of what it holds")
    p.add_argument("--bid", type=float, help="SOL per 1,000 SOL of stake and epoch instead of the bid it made")
    p.add_argument("--wants", type=float, help="the most stake it asks for, in SOL; 0 = no limit")
    p.add_argument("--epoch", type=int, help="an auction of the past instead of the newest one")
    args = p.parse_args(argv)
    epoch, name = folder([x["path"] for x in read(LIST)["tree"]], args.epoch)
    result, rules = read("%s/%s/outputs/results.json" % (FILES, name)), read("%s/%s/inputs/config.json" % (FILES, name))
    print("\n".join(report(result, rules, epoch, args.vote, args.bond, args.bid, args.wants)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
