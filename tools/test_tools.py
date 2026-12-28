"""Offline tests: python3 test_tools.py"""
import json
import os
import struct
import tempfile
import unittest

import find_pools as pools
import marinade_auction
import pool_price as price
import split_row
import stake_history as history
import stake_ledger as ledger
import staker_yield as yields

JITO = "Jito4APyf642JPZPx3hGc6WWJ8zPKtRbRs4P815Awbb"


class Pools(unittest.TestCase):
    def test_addresses(self):
        for key in (JITO, "11111111111111111111111111111111", pools.METADATA):
            self.assertEqual(pools.b58encode(pools.b58decode(key)), key)
        # the withdraw authority of the Jito pool, as the registry has it
        self.assertEqual(pools.derive("SPoo1Ku8WFXoNDMHPsrGSTSG1Y47rzgn41SLUNakuHy", pools.b58decode(JITO), b"withdraw"),
                         "6iQKfEyhr3bZMotVkW6beNZz5CPAkiwvgV2CTje9pVSS")

    def test_list_and_kind(self):
        row = (5 * pools.SOL).to_bytes(8, "little") + (7).to_bytes(8, "little") + bytes(25) + pools.b58decode(JITO)
        raw = bytes([2]) + (10).to_bytes(4, "little") + (2).to_bytes(4, "little") + row + row
        self.assertEqual(pools.read_list(raw), [(JITO, 5 * pools.SOL, 7)] * 2)
        self.assertEqual(pools.read_list(b""), [])
        self.assertEqual([pools.kind_of(n) for n in (0, 1, 2, 5, 6, 300)], ["empty", "single", "few", "few", "spread", "spread"])


class Ledger(unittest.TestCase):
    def test_events(self):
        def stake(kind, **info):
            return {"program": "stake", "parsed": {"type": kind, "info": info}}
        t = {"blockTime": 1, "slot": 2 * ledger.SLOTS + 5, "transaction": {"message": {"instructions": [
                stake("split", stakeAccount="A", newSplitAccount="B", lamports=7, stakeAuthority="K"), {"program": "multisig"}, stake("deactivate", stakeAccount="Z", stakeAuthority="other")]}},
             "meta": {"innerInstructions": [{"index": 1, "instructions": [stake("delegate", stakeAccount="B", voteAccount="V", stakeAuthority="K")]}]}}
        events = ledger.events_of(t, "sig")
        self.assertEqual([(e["type"], e["account"], e["epoch"]) for e in events], [("split", "A", 2), ("delegate", "B", 2), ("deactivate", "Z", 2)])
        self.assertEqual(ledger.accounts_in(events, "K"), ["A", "B"])


class History(unittest.TestCase):
    def test_epochs(self):
        # delegated 1000 in epoch 14, rewards 10 for epoch 15 and 11 for 16, 1021 now
        a, rewards = {"now": 1021, "on": 14, "off": history.NEVER}, {15: 10, 16: 11}
        self.assertEqual([history.in_epoch(a, rewards, e) for e in (13, 14, 15, 16, 17)],
                         [None, (0, 1000, 0), (1000, 0, 0), (1010, 0, 0), (1021, 0, 0)])
        a["off"] = 16
        self.assertEqual([history.in_epoch(a, rewards, e) for e in (15, 16, 17)], [(1000, 0, 0), (1010, 0, 1010), (0, 0, 0)])

    def test_kept_answers(self):
        asked = []

        def rpc(method, params):
            asked.append((params[1]["epoch"], len(params[0])))
            return [{"amount": 1}] * len(params[0])
        accounts, path = [{"account": "a%d" % i, "on": 10} for i in range(70)], os.path.join(tempfile.mkdtemp(), "rewards.json")
        first = history.rewards_of(rpc, accounts, 12, path)
        self.assertEqual(sorted(asked), [(11, 6), (11, 32), (11, 32), (12, 6), (12, 32), (12, 32)])
        asked.clear()
        self.assertEqual(history.rewards_of(rpc, accounts, 12, path), first)
        self.assertEqual(asked, [])


class Split(unittest.TestCase):
    def snapshot(self):
        row = lambda name, group: {"short_name": name, "type": "W", "group": group, "category": "C", "public_key": name + "key"}
        x = lambda name, count, active: split_row.entry(name, 100, {"count": count, "active_lamports": active, "deactivating_lamports": 0, "activating_lamports": 0}, [name + "key"])
        return {"metadata": {"epoch": 1}, "script_info": {}, "pool_definitions": [row("P", "G"), row("Q", "H")], "validators": [
            {"info": {"vote_pubkey": "V"}, "totals": {"total_active_lamports": 100}, "aggregations": {
                "by_pool": [x("P", 3, 60), x("Q", 1, 40)], "by_group": [x("G", 3, 60), x("H", 1, 40)], "by_category": [x("C", 4, 100)]}}]}

    def plan(self, active):
        return {"after": "P", "definition": {"short_name": "N", "type": "S", "group": "NG", "category": "C", "public_key": "Nkey"},
                "moves": [{"vote": "V", "from": "P", "active": active, "activating": 0, "deactivating": 0, "count": 1}]}

    def test_split(self):
        s = self.snapshot()
        split_row.split(s, self.plan(25))
        a = s["validators"][0]["aggregations"]
        self.assertEqual({p["name"]: (p["count"], p["active_lamports"]) for p in a["by_pool"]}, {"P": (2, 35), "Q": (1, 40), "N": (1, 25)})
        self.assertEqual({p["name"]: p["active_lamports"] for p in a["by_group"]}, {"G": 35, "H": 40, "NG": 25})
        self.assertEqual({p["name"]: (p["count"], p["active_lamports"]) for p in a["by_category"]}, {"C": (4, 100)})

    def test_more_than_there_is(self):
        with self.assertRaises(ValueError):
            split_row.split(self.snapshot(), self.plan(61))


class Price(unittest.TestCase):
    """What a deposit and a withdrawal say about the price, whatever the fees are."""
    MINT, SPL = "J1toso1uCk3RLmjorhTtrVwY9HJ7X8V9yYac6Y7kGCPn", price.PROGRAMS[0]

    def transaction(self, kind, more, inner, balance=0):
        accounts = [JITO, "list", "deposit", "withdraw", "stake", "validator"]
        outer = {"programId": self.SPL, "accounts": accounts, "data": price.b58encode(bytes([kind]) + more)}
        return {"transaction": {"message": {"accountKeys": [{"pubkey": k} for k in accounts], "instructions": [outer]}},
                "meta": {"preBalances": [0, 0, 0, 0, balance, 0], "innerInstructions": [{"index": 0, "instructions": inner}]}}

    def token(self, kind, amount, checked=False):
        info = {"mint": self.MINT, "tokenAmount": {"amount": str(amount)}} if checked else {"mint": self.MINT, "amount": str(amount)}
        return {"program": "spl-token", "programId": "Token", "parsed": {"type": kind, "info": info}}

    def stake(self, kind, lamports):
        return {"program": "stake", "programId": "Stake", "parsed": {"type": kind, "info": {"lamports": lamports}}}

    def ask(self, *what, **more):
        return price.price_of(self.transaction(*what, **more), JITO, self.MINT)

    def test_deposits(self):
        sol, transfer = (12 * 10 ** 9).to_bytes(8, "little"), {"program": "system", "programId": "1", "parsed": {"type": "transfer", "info": {}}}
        parts = [transfer, self.token("mintTo", 9 * 10 ** 9), self.token("mintTo", 10 ** 9 // 2), self.token("mintToChecked", 10 ** 9 // 2, True)]
        self.assertEqual(self.ask(14, sol, parts), (1.2, "deposit of SOL"))                    # the fee is a part of the tokens
        self.assertEqual(self.ask(14, sol, parts + [transfer, self.token("mintTo", 10 ** 9)]), (1.2, "deposit of SOL"))   # another deposit follows
        self.assertEqual(self.ask(9, b"", [self.token("mintTo", 10 ** 10)], balance=13 * 10 ** 9), (1.3, "deposit of stake"))

    def test_withdrawals(self):
        burn = self.token("burn", 10 ** 10)
        self.assertEqual(self.ask(16, bytes(8), [burn, self.stake("withdraw", 12 * 10 ** 9)]), (1.2, "withdrawal of SOL"))
        self.assertEqual(self.ask(10, bytes(8), [{"programId": "Stake", "data": "x"}, burn, self.stake("split", 12 * 10 ** 9), self.stake("split", 2 * 10 ** 6)]), (1.2, "withdrawal of stake"))

    def test_what_says_nothing(self):
        self.assertIsNone(self.ask(7, b"", [self.token("mintTo", 10 ** 9)]))                   # the fee of the epoch
        self.assertIsNone(self.ask(14, (10 ** 6).to_bytes(8, "little"), [self.token("mintTo", 900000)]))     # too small, the rounding shows
        other = self.transaction(14, (10 ** 10).to_bytes(8, "little"), [self.token("mintTo", 10 ** 9)])
        self.assertIsNone(price.price_of(other, "another pool", self.MINT))

    def test_the_account(self):
        raw = bytes(162) + pools.b58decode(self.MINT) + pools.b58decode(JITO) + bytes(32) + (1319).to_bytes(8, "little") + (1000).to_bytes(8, "little") + (1126).to_bytes(8, "little")
        self.assertEqual(price.read_pool(raw), {"mint": self.MINT, "fees_to": JITO, "lamports": 1319, "tokens": 1000, "epoch": 1126})


class Auction(unittest.TestCase):
    RULES = {"minBondBalanceSol": 7, "minBondEpochs": 4, "idealBondEpochs": 12, "maxMarinadeTvlSharePerValidatorDec": 0.5, "minMaxStakeWanted": 10000, "minExpectedEffBidPmpe": 0.005, "maxNetworkStakeConcentrationPerAsoDec": 0.3,
             "maxNetworkStakeConcentrationPerCountryDec": 0.4, "maxMarinadeStakeConcentrationPerAsoDec": 1, "maxMarinadeStakeConcentrationPerCountryDec": 1}

    def setUp(self):
        def bidder(vote, bid, won=0, bond=1000, wants=None, gates=(), others=1000):
            return {"voteAccount": vote, "marinadeActivatedStakeSol": 0, "bondBalanceSol": bond, "maxStakeWanted": wants, "samEligible": not gates, "samIneligibilityGates": list(gates), "aso": vote, "country": "any", "unprotectedStakeCapSol": 0,
                    "auctionStake": {"externalActivatedSol": others, "marinadeSamTargetSol": won}, "revShare": {"totalPmpe": 0.15 + bid, "bidPmpe": bid, "onchainDistributedPmpe": 0.15, "expectedMaxEffBidPmpe": 0.01}}
        self.result = {"winningTotalPmpe": 0.33, "auctionData": {"stakeAmounts": {"marinadeSamTvlSol": 400000, "networkTotalSol": 10000000}, "validators": [
            bidder("A", 0.3, 200000), bidder("B", 0.2, 50000, wants=50000), bidder("C", 0.2, 120000, wants=120000), bidder("D", 0.18, 30000), bidder("E", 0.25, others=3000000), bidder("F", 0.29, bond=2.0), bidder("G", 0.4, gates=["blacklist"]), bidder("H", 0.1, bond=None, gates=["noBond"])]}}

    def test_the_same_stake_comes_out(self):
        won, price = marinade_auction.hold(self.result, self.RULES)
        self.assertEqual({k: round(x) for k, x in won.items()}, {"A": 200000, "B": 50000, "C": 120000, "D": 30000, "E": 0, "F": 0, "G": 0, "H": 0}); self.assertAlmostEqual(price, 0.33)

    def test_another_bond_or_bid(self):
        won, price = marinade_auction.hold(self.result, self.RULES, "F", bond=14.0)
        self.assertEqual((round(won["F"]), round(won["A"]), round(won["D"])), (50000, 200000, 0)); self.assertAlmostEqual(price, 0.35)       # 14 SOL / 0.28 SOL for 1,000; the last one of before gets nothing now
        self.assertEqual(round(marinade_auction.hold(self.result, self.RULES, "F", bond=6.0)[0]["F"]), 0)
        self.assertEqual(round(marinade_auction.hold(self.result, self.RULES, "H", bond=14.0, bid=0.5)[0]["H"]), 50000); self.assertEqual(round(marinade_auction.hold(self.result, self.RULES, "H", bond=14.0)[0]["H"]), 0)
        self.assertEqual(round(marinade_auction.hold(self.result, self.RULES, "B", wants=0)[0]["B"]), 100000)                            # B and C share what A leaves

    def test_the_words(self):
        said = "\n".join(marinade_auction.report(self.result, self.RULES, 1126, "F", bond=14.0))
        for part in ("Auction of epoch 1126: 400,000 SOL, 4 of 6 validators won, the price is 0.33000", "the same stake for 8 of 8 validators\n", "F offers 0.44000, its bond is 2.00 SOL, it asks for no limit: it won 0 SOL", "With a bond of 14 SOL: 50,000 SOL, for 10.00 SOL an epoch", "The smallest bid that reached the price: 0.18000"):
            self.assertIn(part, said)
        self.assertIn("(blacklist), so a bond", "\n".join(marinade_auction.report(self.result, self.RULES, 1126, "G"))); self.assertRaises(SystemExit, marinade_auction.report, self.result, self.RULES, 1126, "Z")

    def test_the_newest_folder(self):
        names = [".gitkeep", "1125.38094", "1126.9275", "1126.39275", "998.41563"]; self.assertEqual(marinade_auction.folder(names), (1126, "1126.39275")); self.assertEqual(marinade_auction.folder(names, 998), (998, "998.41563"))
        self.assertRaises(SystemExit, marinade_auction.folder, names, 5)


class Yield(unittest.TestCase):
    """The account of a validator, and what is left for a staker."""

    def raw(self, entries):
        raw = bytearray(b"\xff" * 65856)
        for n, (epoch, stake, commission, reward, fees) in enumerate(entries):
            at = 320 + 128 * n
            struct.pack_into("<Q", raw, at, stake); struct.pack_into("<H", raw, at + 8, epoch); struct.pack_into("<B", raw, at + 16, commission)
            struct.pack_into("<Q", raw, at + 48, fees); struct.pack_into("<Q", raw, at + 88, reward)
        return bytes(raw)

    def test_the_parts(self):
        rows = yields.validator(self.raw([(1123, 10 ** 14, 0, 1, 0), (1124, 10 ** 14, 5, 1, 0), (1125, 10 ** 14, 100, 15 * 10 ** 9, 10 ** 9)]))
        self.assertEqual(rows[1124], {"stake": 10 ** 14, "commission": 5, "fees": 0, "reward": 1})
        inflation, mev, fees = yields.earned(rows, {1125: (10 ** 9, 1000)}, 1125)
        self.assertAlmostEqual(inflation, 15e9 / 1e14)             # the commission of 1123 counts, not the one of now
        self.assertAlmostEqual(mev, 1e9 * (1 - 0.1 - 0.0309) / 1e14); self.assertAlmostEqual(fees, 0.985e9 / 1e14)
        self.assertEqual(yields.earned(rows, {}, 1125)[1], 0)
        self.assertIsNone(yields.earned(rows, {}, 1124)); self.assertIsNone(yields.earned(rows, {}, 1126))

    def test_what_is_not_written_yet(self):
        rows = yields.validator(self.raw([(1123, 10 ** 14, 0, 2 ** 64 - 1, 0), (1121, 10 ** 14, 0, 0, 0)]))
        self.assertEqual((rows[1123]["reward"], len(rows)), (None, 2)); self.assertIsNone(yields.earned(rows, {}, 1123))

    def test_a_year(self):
        inflation, rest = yields.yearly([(150e-6, 9e-6, 1e-6)] * 10, [93300] * 10)
        self.assertAlmostEqual(inflation, 100 * ((1 + 150e-6) ** (yields.YEAR / 93300) - 1)); self.assertAlmostEqual(rest, 1e-3 * yields.YEAR / 93300)


if __name__ == "__main__":
    unittest.main()
