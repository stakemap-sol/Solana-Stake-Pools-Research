# Stake that was taken out of a pool

Whoever gives the token of a stake pool back can ask for stake instead of SOL. The pool splits a part off its stake account and hands it over, the new owner unstakes it, and it leaves with the end of the epoch. In a snapshot of that epoch the stake is still active, but its keys are no longer those of the pool. This file says for every epoch since 820 how much that was, with which validator and from which pool, so that the history can count it where it was until it is gone.

`epochs.json`:

```
{
 "kind": "taken_out",
 "rows": ["BINANCE_POOL", "JITO_POOL", "OTHER", ...],
 "votes": ["<vote account>", ...],
 "epochs": {"1001": [[place in votes, row it was in, row whose keys held it, lamports], ...], ...}
}
```

The rows of the registry and the vote accounts stand once, the entries name them by their place. An entry with two more numbers is stake that nobody had told to leave by the end of the epoch: `[..., lamports, lamports that stay, epoch it was taken out]`. It is counted with its pool for ten epochs at most, after that it is the stake of whoever keeps it.

## How it was worked out

Within an epoch the active stake of a validator is fixed: what is ordered comes or goes with the next one. So a difference between an early and the last snapshot of the same epoch is stake that changed hands. What one row lost and another one won is the same stake; when more than two rows changed, equal amounts belong together and the rest is divided in proportion. The turn of an epoch is compared as well: the end of the epoch before, less what was on its way out, plus what was coming, plus the rewards.

- The early snapshot is the first one of an epoch in which the active stake of nearly all validators is already what it is at the end.
- Rows that were found later (`history-corrections/`) are set apart before the comparison, so a pool that stood in `OTHER` at that time is not taken for the new owner. Pools that were found later are included, because their accounts were read one by one. The stake of exchanges that is worked out as a remainder is not.
- Stake that a pool receives, stake that a known owner keeps, and amounts below 1 SOL are not in the file.
- Other stake without a name on the same validator cannot be told apart from it: when some of it is told to leave, what was taken out last is taken to be the first to go.

## How well it fits

The end of every epoch says what has to be there in the next one. Without this record 81.3 million SOL come into `OTHER` from nowhere in the 306 turns between epoch 820 and 1126; with it 5.6 million are left, stake that was handed over after the last snapshot of an epoch or that belongs to no pool. The record holds 76.7 million SOL that left with the epoch in which they were taken out; about 19,000 SOL lie for longer in a typical epoch.

The tool (`cvk_taken_out.py`) is described in [`ARCHITECTURE.md`](../ARCHITECTURE.md). Since December 2026 the pipeline does the same for every snapshot before it is published.
