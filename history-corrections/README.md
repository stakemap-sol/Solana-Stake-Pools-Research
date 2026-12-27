# Corrections of past epochs

A registry row that was added late has stood inside another row, or in `OTHER`, in every snapshot before. The files here hold its true amounts for those epochs. `aggregated-history.json` and the per-validator files are built with them, the published snapshots stay as they were recorded.

| File | Row | Epochs | Taken from |
|---|---|---|---|
| `SF_DISCRETIONARY.json` | Solana Foundation Discretionary Stake | 1112-1124 | `FOUNDATION` |
| `SF_INCENTIVE_2.json` | Solana Foundation Incentive Stake, the grants in the wallet of its delegation program | 872-1125 | `FOUNDATION` |
| `SF_INCENTIVE_3.json` | Solana Foundation Incentive Stake, the stake behind the development of Firedancer | 820-1125 | `FOUNDATION` |
| `FIREDANCER_2.json` | Firedancer Delegation Program, the wallet of October 2026 | 1057-1125 | `OTHER` |
| `JAPAN_SOL.json` | japanSOL, from the first epoch of the pool | 1021-1125 | `OTHER` |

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

Amounts are lamports at the time of the final snapshot of the epoch. `orders`, where they were read, are the transactions in which the owner told the stake to come or to go.

## How they are made

Stake accounts earn a reward in every epoch and the chain keeps those rewards, so the stake of an account in a past epoch can be worked out to the lamport. Each file was tested against the final snapshot of every epoch in it: no validator holds less in the source row than the correction takes.

- `SF_DISCRETIONARY.json`: on the validators that hold no other Foundation stake the amounts equal the published snapshots in every epoch.
- `SF_INCENTIVE_2.json`, `SF_INCENTIVE_3.json`: every order of the two stake authorities was read from the chain. Where a grant stands alone on a validator, the published snapshot has its amount; next to stake of the program it is followed back through the rewards of every epoch. What stays in the row of the program equals the program's own number on all 335 validators of epoch 1124.
- `FIREDANCER_2.json`: all transactions of the program's stake authority were replayed from 14 October 2026. The replay ends at exactly the stake that its 23 accounts hold on the chain on 26 December 2026.
- `JAPAN_SOL.json`: a stake pool keeps one stake account per validator, so its past can be read from the balance of those accounts after every reward. Exact to 0.002 SOL; stake on its way into or out of the pool is not included.
