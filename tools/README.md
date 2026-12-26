# Tools

Small programs behind the [StakeMap](https://stakemap.info) data. Each one is a single file, needs Python 3.10 or newer and a public RPC node, no key and no packages. They only read.

| File | What it does |
|---|---|
| `find_pools.py` | Finds every stake pool on Solana mainnet and tells which ones the registry does not name yet |
| `stake_ledger.py` | Reads the history of a stake authority: every stake account it ever held, who received stake, when and how much |
| `stake_history.py` | Works out the stake of known accounts in every past epoch, to the lamport |
| `split_row.py` | Rebuilds a published snapshot after a registry row was split in two |

## Find the pools

```
$ python3 find_pools.py --registry ../stakepools_list.csv --out pools.json
1863 pools exist, 289 hold 1 SOL or more: 54 in the registry (44036105 SOL), 235 not (504844 SOL)
```

The three stake pool programs share one account layout, so a pool, its validators and its amounts are read directly, without a search over stake accounts. A pool is matched with the registry by its authority key and never by its name, because names change.

`pools.json` also says what kind of pool it is: `spread` stakes with more than five validators, `few` with two to five, `single` is the token of one validator, `empty` has no active stake.

## Read what a program did

```
$ python3 stake_ledger.py --authority 5FaGzzW4hDAso13zpLXp2ar6ExfXd6x3PS5FuqrcxYcT --out firedancer.json
78 transactions, 31 stake accounts, {'deactivate': 10, 'split': 28, 'delegate': 32, 'merge': 6}
```

Good for programs that delegate by hand. An authority that moves stake with thousands of validators every epoch has too many transactions for this.

## Rebuild the past

A stake account earns a reward in every epoch, and the chain keeps those rewards for years. `stake_history.py` takes the stake of today, walks back through the rewards and compares the result with the published snapshots. `split_row.py` then moves these amounts into a row of their own.

```
$ python3 stake_history.py --staker KEY --definition row.json --from-row FOUNDATION --snapshots snapshots/ --out plan/
$ python3 split_row.py snapshots/1121.json plan/1121.moves.json 1121.json
```

`row.json` is the new registry row as a JSON object. The accounts must not have been split or merged since the first epoch of interest.

## Tests

`python3 test_tools.py` runs without a network.

The code in this folder is under the MIT license (`LICENSE` here). The data of this repository is under CC BY 4.0.
