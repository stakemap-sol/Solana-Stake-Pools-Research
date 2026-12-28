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
| `marinade_auction.py` | Holds Marinade's stake auction once more and tells what a larger bond or another bid would have brought a validator |

Another node comes in with `--rpc URL` or `RPC_URL`. `find_pools.py`, `stake_history.py` and `staker_yield.py` need one that serves `getProgramAccounts`: validators stop answering it with Agave 5.0, planned for the end of January 2027, and hand it over to services such as [Cloudbreak](https://solana.com/upgrades/rpc-v2-0-and-agave-rpc-removal). Most providers keep it. `find_pools.py` takes several addresses with a space between them and asks the next one when a node does not serve a method.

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

## What a bond brings in Marinade's auction

```
$ python3 marinade_auction.py --vote Fhks5gukimP6vxKYbRY4V1aw888EgHhpdDSscD9V6bub --bond 20 --wants 60000
Auction of epoch 1126: 4,620,220 SOL, 31 of 82 validators won, the price is 0.16673 SOL an epoch for every 1,000 SOL
Held once more: the same stake for 639 of 639 validators
...
With a bond of 20 SOL and a wish of 60000 SOL: 60,000 SOL, for 0.93 SOL an epoch
The smallest bid that reached the price: 0.01544

bond, SOL   stake, SOL   SOL an epoch    for an offer that nobody beats, without a wish
        7       32,723           0.51
       10       42,524           0.66
...
```

Marinade publishes every auction with its settings, its inputs and its result. The tool holds the newest one again by the published rules and compares: from epoch 1003 to 1126 the same stake came out for every validator, in every auction. Then it changes the bond, the bid or the wish of one validator and holds it once more. A winner pays the price of the auction and not its own bid, so a higher bid is safer and costs no more. That is what would have happened with everybody else unchanged, and no promise for the next auction. The files in [`programs/marinade/`](../DATA_API.md#why-stake-is-given) say the same for every validator of the network.

## Tests

`python3 test_tools.py` runs without a network.

The code in this folder is under the MIT license (`LICENSE` here). The data of this repository is under CC BY 4.0.
