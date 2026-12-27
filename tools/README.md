# Tools

Small programs behind the [StakeMap](https://stakemap.info) data. Each one is a single file, needs Python 3.10 or newer and a public RPC node, no key and no packages. They only read.

| File | What it does |
|---|---|
| `find_pools.py` | Finds every stake pool on Solana mainnet and tells which ones the registry does not name yet |
| `stake_ledger.py` | Reads the history of a stake authority: every stake account it ever held, who received stake, when and how much |
| `stake_history.py` | Works out the stake of known accounts in every past epoch, to the lamport |
| `split_row.py` | Rebuilds a published snapshot after a registry row was split in two |
| `staker_yield.py` | Tells what a staker really earned with a validator in the last epochs, and the rate of a year |
| `pool_price.py` | Tells what the token of a stake pool was worth in SOL, now and in any past epoch |

## Find the pools

```
$ python3 find_pools.py --registry ../stakepools_list.csv --out pools.json
1863 pools exist, 289 hold 1 SOL or more: 55 in the registry (44458856 SOL), 234 not (157301 SOL)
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

## What a staker earned

```
$ python3 staker_yield.py --vote Fhks5gukimP6vxKYbRY4V1aw888EgHhpdDSscD9V6bub --epochs 30
epoch   stake, SOL  commission  inflation %     MEV %    fees %
...
 1124      152,679          0%     0.014246  0.000266  0.000000
 1125      152,469          0%     0.014415  0.000524  0.000000
At the pace of these 30 epochs: 5.28% a year, 5.04% inflation and 0.24% MEV and fees
```

Stake, commission and reward come from the accounts of Jito's open validator history program, the tips from Jito's public interface. No estimate is made: the numbers are what stake accounts received. The files in [`yields/`](../DATA_API.md#yields) have the same for every validator since July 2025.

## What a pool token was worth

```
$ python3 pool_price.py --pool stk9ApL5HeVAwPLr3TLhDXdZS8ptVu7zp6ov8HFDuMi --epochs 820
epoch  price in SOL   1,000 SOL of then today   from
  820  1.232790044               1081.53        withdrawal of SOL 4zP7FyUkURaZcPY4V6PfKnCPospAnMD6foc4fjjJ3nFwqMbdjrSAbsGXcLoaKH26VDLJ6pBnvPYCzaw2xcD2ksa6
 1126  1.333295788               1000.00        the account of the pool
```

The price of a pool token grows with every reward of the pool, so two prices say what its holders earned in between, after the fee of the pool. The account of the pool holds only the price of now. The past shows in every deposit and withdrawal: SOL against the tokens minted or burned for it. The tool finds one near the end of each epoch and names the transaction. The prices in [`pool-prices/`](../pool-prices/) were found this way.

## Tests

`python3 test_tools.py` runs without a network.

The code in this folder is under the MIT license (`LICENSE` here). The data of this repository is under CC BY 4.0.
