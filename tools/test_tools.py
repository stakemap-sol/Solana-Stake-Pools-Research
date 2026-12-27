"""Offline tests: python3 test_tools.py"""
import json
import os
import tempfile
import unittest

import find_pools as pools
import split_row
import stake_history as history
import stake_ledger as ledger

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


if __name__ == "__main__":
    unittest.main()
