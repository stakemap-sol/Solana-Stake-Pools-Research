# Corrections of past epochs

A registry row that was added late has stood inside another row, or in `OTHER`, in every snapshot before. The files here hold its true amounts for those epochs. `aggregated-history.json` and the per-validator files are built with them, the published snapshots stay as they were recorded.

| File | Row | Epochs | Taken from |
|---|---|---|---|
| `SF_DISCRETIONARY.json` | Solana Foundation Discretionary Stake | 1112-1124 | `FOUNDATION` |
| `SF_INCENTIVE_2.json` | Solana Foundation Incentive Stake, the grants in the wallet of its delegation program | 872-1125 | `FOUNDATION` |
| `SF_INCENTIVE_3.json` | Solana Foundation Incentive Stake, the stake behind the development of Firedancer | 820-1125 | `FOUNDATION` |
| `FIREDANCER_2.json` | Firedancer Delegation Program, the wallet of October 2026 | 1057-1125 | `OTHER` |
| `JAPAN_SOL.json` | japanSOL, from the first epoch of the pool | 1021-1125 | `OTHER` |
| `COINBASE.json` | Coinbase, its six validators without a name | 820-1126 | `OTHER` |
| `KRAKEN_SELF.json` | Kraken, the stake of its first validator under the key of the validator itself | 820-845 | `SELF_STAKE` |
| `KRAKEN.json` | Kraken, its first validator | 846-1126 | `OTHER` |
| `KRAKEN_2.json` | Kraken, its second validator, all keys together | 820-1126 | `OTHER` |
| `UPBIT.json` | Upbit, its validator Upbit Staking | 820-1126 | `OTHER` |
| `OKX.json` | OKX, its validator OKX Earn and one without a name, both keys together | 820-1126 | `OTHER` |
| `BINANCE_STAKING.json` | Binance, its validators binance staking and AP Node, without BNSOL | 820-1126 | `OTHER` |
| `ROBINHOOD.json` | Robinhood, with the validator of Figment | 820-1126 | `OTHER` |
| `BITHUMB.json` | Bithumb, its own validator, both keys together | 970-1126 | `OTHER` |
| `COINSPOT.json` | CoinSpot, with the validators of Helius and Lion3d, before June 2026 also with others | 820-1126 | `OTHER` |
| `GEMINI.json` | Gemini, its own validator, both keys together | 886-1126 | `OTHER` |
| `JUPITER_PERPS.json` | Jupiter Perps, the SOL of the JLP pool with the validator of Jupiter | 848-1126 | `OTHER` |
| `FOUNDERS_1.json` | Solana founders (genesis), nine stake positions on 17 validators, all nine keys together | 820-1126 | `OTHER` |
| `FOUNDERS_10.json` | Solana founders (genesis), three more positions on five validators, all eight keys together | 820-1126 | `OTHER` |
| `LOCKS_1_FAMILIES.json` | The parts of the locked stake, ten rows one after the other in `more`: what was locked in an epoch, by where it comes from, and what was not locked any more | 820-1126 | `OTHER` |
| `LOCKS_2_OLD_ROWS.json` | The same parts: what stood until December 2026 in a row for each large wallet | 820-1126, and as long as a snapshot has such a row | the rows named in `renamed` |
| `MAR_SELECT.json` | Marinade Select, its 26 validators | 820-887 | `OTHER` |
| 35 files, one per row | Stake pools that began before the registry knew them, see the list below | from epoch 820 or the first epoch of the pool to the last one before its row | `OTHER` |
| 27 files, one per row | Further stake pools with 1,000 SOL or more, in the registry since December 2026, `CGNT_SOL` to `YIELD_SOL` | from epoch 820 or the first epoch of the pool to 1126 | `OTHER` |
| 13 files, one per row | Stake pools that held 10,000 SOL or more at some time and are small today: `CHIMP_SOL`, `CH_SOL`, `DKS_LST`, `GS_LST`, `LUMI_SOL`, `NX_SOL`, `PAW_SOL`, `PLANET_SOL`, `POLAR_SOL`, `ROX_SOL`, `STEAK_SOL`, `TRU_SOL`, `YONTA_SOL` | 820-1126, `DKS_LST` to 917, `LUMI_SOL` to 979 | `OTHER` |
| `MINOR_POOL.json` | 63 small stake pools that held 50 SOL or more at some time, one after the other in `more` | from epoch 820 or the first epoch of the pool to 1126 | `OTHER` |

The stake pools with their epochs: 820-825: `DOUBLEZERO`; 820-827: `BINANCE_POOL`; 820-829: `BITGET_POOL`, `BONK_POOL`, `BYBIT_POOL`, `DRIFT_POOL`, `HELIUS_POOL`, `JUPITER_POOL`, `MEXC_POOL`, `PHANTOM_POOL`, `PICO_POOL`, `SANCTUM_POOL`, `SOLAYER_POOL`, `STRONGHOLD_POOL`; 820-830: `SHARK_POOL`; 820-831: `ADRA_POOL`, `BACKPACK_POOL`, `CRYPTO_COM_POOL`, `DFDVSOL_POOL`, `HANABI_POOL`, `LANTERN_POOL`, `MANGO_SOL`, `STARKE_POOL`; 820-1017: `RAKURAI_SOL`, `SAVE_SOL`, `SFSOL_LST`, `THETA_SOL`; 831-1017: `HYLO_SOL`; 837-1017: `GATE_SOL`; 871-1017: `BULK_SOL`; 878-1017: `FORWARD_SOL`; 883-970: `LAYER33_POOL`; 889-1017: `AXIOM_SOL`; 906-1017: `CORVUS_SOL`; 971-982: `RAIKU_SOL`.

## Format

```
{
 "schema_version": 1,
 "row": {the registry row},
 "from": "the row that held this stake in the snapshots",
 "method": "how the amounts were worked out",
 "orders": {"<vote account>": [[epoch, unix time, transaction, "in" or "out"], ...], ...},
 "epochs": {"1062": {"<vote account>": [active, activating, deactivating, accounts], ...}, ...}
}
```

A file can hold more than one row: the others stand in `more`, a list of `{"row", "epochs"}`, with `from` and `after` where they differ. One stake account per validator over many epochs is shorter as `"series": {"<vote account>": [first epoch, [active, active, ...]]}`, in place of `epochs` or next to it. Where a series is the sum of several accounts, `"accounts": {"<vote account>": [[from this epoch on, how many], ...]}` says of how many. From the epoch `at_most_from` on, one that was not over when the amounts were read, they are cut to what the source holds.

A file with `"kind": "renamed"` gives the stake of rows that the registry has no more to the rows in their place:

```
{
 "kind": "renamed",
 "rows": [{the new registry rows}, ...],
 "renamed": [["the old row", "the new row", first epoch, last epoch, {"<vote account>": [active, activating, deactivating, accounts]}], ...]
}
```

The list is worked off from the top. Without the last part all that the old row still holds goes over; with it only these amounts do, or a share of what is there, `{"<vote account>": [share, accounts]}`.

Amounts are lamports at the time of the final snapshot of the epoch. `orders`, where they were read, are the transactions in which the owner told the stake to come or to go.

## How they are made

Stake accounts earn a reward in every epoch and the chain keeps those rewards, so the stake of an account in a past epoch can be worked out to the lamport. Each file was tested against the final snapshot of every epoch in it: no validator holds less in the source row than the correction takes.

- `SF_DISCRETIONARY.json`: on the validators that hold no other Foundation stake the amounts equal the published snapshots in every epoch.
- `SF_INCENTIVE_2.json`, `SF_INCENTIVE_3.json`: every order of the two stake authorities was read from the chain. Where a grant stands alone on a validator, the published snapshot has its amount; next to stake of the program it is followed back through the rewards of every epoch. What stays in the row of the program equals the program's own number on all 335 validators of epoch 1124.
- `FIREDANCER_2.json`: all transactions of the program's stake authority were replayed from 14 October 2026. The replay ends at exactly the stake that its 23 accounts hold on the chain on 26 December 2026.
- `JAPAN_SOL.json`: a stake pool keeps one stake account per validator, so its past can be read from the balance of those accounts after every reward. Exact to 0.002 SOL; stake on its way into or out of the pool is not included.
- The 35 stake pools: like `JAPAN_SOL.json`. The addresses of the stake accounts follow from the pool and the vote account, their balance after the reward of an epoch comes from `getInflationReward`. In the first four epochs that the checker counted itself the two agree: 28 of the 35 to 0.01 percent, the others to 0.2 percent as long as nothing was on its way out. Stake that was warming up is included, where the snapshot shows the whole amount in `OTHER` on the same validator. Stake that was cooling down is included for `DOUBLEZERO` and `SHARK_POOL`, which move stake between their validators; what leaves the other pools goes to their users. A validator that a pool had left before its row was added is not covered.
- The 27 further pools: like the 35, every validator included that a pool has left since July 2025.
- The small pools and the 13 that were large: the same accounts and the same rewards, with fewer questions to the chain. An account that nobody touches grows by the reward of its validator, and that is known for every epoch. Where the amounts of two epochs fit each other in this way, the epochs between them follow from it; where they do not, the epoch in the middle was read as well, until all of them fit to 0.1 percent.
- `COINBASE.json`, `KRAKEN*.json`, `UPBIT.json`, `OKX.json`, `BITHUMB.json`, `GEMINI.json`: the owner stakes with validators of its own and holds nearly all stake without a name there. The amount is the stake without a name on these validators in the final snapshot of every epoch, less the little that others hold there, which is known from the accounts on the chain.
- `BINANCE_STAKING.json`: since epoch 847 the balance of the accounts of the exchange after every reward, before that worked out as above. What BNSOL hands over to be paid out leaves with the same epoch: its own snapshots show what the pool gave, and that stays apart, on the validator `binance staking` up to 1.1M SOL in one epoch. The orders are those that the stake of the next epoch confirms.
- `ROBINHOOD.json`, `COINSPOT.json`, `JUPITER_PERPS.json`: these owners stake with validators that serve many others, so the stake of their accounts is followed back from December 2026 by the reward of every epoch (`getInflationReward`). Robinhood joins and splits its accounts in almost every epoch; new stake is counted from the epoch in which it joins the main account.
- `LOCKS_1_FAMILIES.json`: a stake account keeps the mark of its lockup after the lockup has ended, the date and the key that kept it, and a part that is split off takes the mark along. So the accounts themselves say what was locked, until when and by whom it was kept, and [`lock-families.json`](../lock-families.json) says which marks belong together. Their stake of December 2026 is followed back by the reward of every epoch. For the 470 largest accounts with validators that pay rewards the rewards of the time were read as well (`getInflationReward`), in every epoch for those that were split, merged or given to another validator since July 2025: reward and rate give the amount, and the way the reward changes from one epoch to the next names the validator. Of the 147 times that 10,000 SOL or more came to a validator or left it, 145 stand in the snapshots with an order of that size. For the first twelve epochs the stake of 32 large wallets is followed back from epoch 832, and every order of theirs in July and August 2025 was read from the chain. No epoch takes more than `OTHER` held. An account that was emptied before December 2026 is known where its wallet was read, the others stay in `OTHER`.
- `LOCKS_2_OLD_ROWS.json`: every row goes to the part it comes from, before the end of its lockup to the one that is locked, after it to its twin. In the two sales of the Solana Foundation one part of every wallet opens each month; it counts as open from that date to the epoch in which it left, and the snapshots show both. Some owners took their SOL out when the lockup was over and staked it anew. Such stake has no mark, and the history of the wallet shows where it comes from: three wallets with 1.19M SOL stay with their part by their address. Stake in these rows that never had a lockup stands in `OTHER`.
- `MAR_SELECT.json`: Marinade Select gives each of its 26 validators the same stake, in epoch 888 equal to 0.02 percent, and a deposit reaches all 26 in the same epoch. So its past is what the stake without a name on these 26 validators has in common, followed back by the step that most of them share. Where almost nothing else stands on a validator, what is left stays the same to 50 SOL for dozens of epochs, so the amounts are right to about 0.2 percent. The number of accounts is an estimate.
- `FOUNDERS_1.json`, `FOUNDERS_10.json`: these 229 and 12 accounts earn no rewards, because their validators keep all of them, so every epoch has the amounts of today, and the final snapshot of every epoch since 820 holds them on all 22 validators. The only move in that time: two accounts, 1.45M SOL, went from one validator to another in epochs 867 and 868. The addresses come from the launch code of Solana (`genesis/src/genesis_accounts.rs`, v1.0.6, group `CREATOR`): SHA-256 of the staker key, a number from 0 to 24 and the stake program. 236 of the 241 accounts stand there with 99.5 percent of the stake; four were split off from such accounts in November 2025, one of 1 SOL was made later.
