# Past prices of pool tokens

`past.csv` has one line per pool and epoch: how much SOL one token of the pool was worth, and the transaction it was read from, so every price can be checked.

| Column | Meaning |
| --- | --- |
| `pool` | The account of the pool (for Marinade the state account of its program). |
| `symbol` | The token. A pool is known by its account, symbols change. |
| `epoch` | The epoch of the transaction. |
| `price` | SOL for one token at the end of that epoch, the fees for coming and leaving not counted. |
| `transaction` | Where it comes from. |

How the price follows from a transaction:

- a deposit: the SOL (or the stake) that came in, divided by all tokens that were minted for it, the part of the pool included;
- a withdrawal: the SOL (or the stake) that went out, divided by the tokens that were burned;
- a swap in Sanctum's Infinity pool: its calculator asks the pool what a number of tokens is worth and writes the answer into the log; the fee of the pool for leaving is added back;
- Marinade: its program writes the SOL it holds and the number of its tokens into the log.

For the current epoch the same division gives the price in the pool's own account, to nine digits. [`tools/pool_price.py`](../tools/pool_price.py) finds such a transaction for any pool and any epoch, so the table can be checked line by line.

Since epoch 1126 the prices are read from the accounts of the pools in every epoch. All of them together, with the rates of a year: https://data.stakemap.info/v1/mainnet-beta/yields/pools.json, see [DATA_API.md](../DATA_API.md#yields).
