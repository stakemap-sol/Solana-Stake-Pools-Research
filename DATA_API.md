# StakeMap Data API

Free, public, no-auth JSON data behind [StakeMap](https://stakemap.info/), built and run by [CryptoVik](https://cryptovik.info/).
Stake distribution of the Solana mainnet validator set across stake pools, delegation programs, CEXes and other stakeholder groups, collected continuously since epoch 820 (July 2025).

If you build something with this data, please attribute **StakeMap by CryptoVik**. See [Attribution](#attribution) for ready-made lines.

## Attribution

The data is licensed under CC BY 4.0: free for any use, commercial included, as long as you attribute the source. A visible link is enough, no logo required:

- Text: `Data: StakeMap by CryptoVik - https://stakemap.info/`
- HTML: `<a href="https://stakemap.info/">Data: StakeMap by CryptoVik</a>`
- Research or media: `Data: StakeMap by CryptoVik, as of epoch N` with a link to https://stakemap.info/ or to this repository.

Many files carry the same line themselves, in the field `cite_as`.

## Base URLs

| Origin | Purpose |
| --- | --- |
| `https://data.stakemap.info/v1/` | Fast CDN mirror. Live data and the whole archive. CORS enabled (GET/HEAD from any origin). |
| `https://raw.githubusercontent.com/stakemap-sol/Solana-Stake-Pools-Research/main/stakepool-data/` | Canonical archive in git. Same epoch files, full history, diffable. |

Earlier addresses keep working. `https://data.cryptovik.info/v1/` serves the same files as `data.stakemap.info`, and the raw path under the previous owner of this repository (`SOFZP`) still resolves. In `manifest.json` the snapshot URLs of epochs archived before the repository moved in October 2026 carry that earlier owner. New integrations should use the addresses in the table.

The `/v1/` prefix is a compatibility contract: fields may be added, but existing fields and paths will not change or disappear. A breaking change would ship as `/v2/` while `/v1/` keeps serving.

Send a `User-Agent` of your own (`my-app/1.0` is enough). The default one of a bare Python script, `Python-urllib`, is refused by the CDN; `requests`, `curl`, Node, Go and browsers work as they are.

## Endpoints

`https://data.stakemap.info/v1/index.json` lists all of them for programs.

| Path (after `https://data.stakemap.info/`) | Refreshed | Cache-Control | Contents |
| --- | --- | --- | --- |
| `v1/mainnet-beta/live.json` | continuously during the epoch, after every published run | `max-age=60` | The latest full snapshot (same schema as archived snapshots). |
| `v1/mainnet-beta/status.json` | after every pipeline run attempt | `max-age=30` | Pipeline health. Drive your own staleness checks from it. |
| `v1/mainnet-beta/manifest.json` | after every archived snapshot | `max-age=60` | Index: latest snapshot URL, live/status URLs, one snapshot URL per past epoch, and the addresses of the files below: `live_app_url`, `history_app_url`, `events_url` and `programs_url` (these two are folders), `offers_url` (what every program gives, for what), and the folders `imgs_url` (logos of the registry), `cards_url` (pictures for links), `alerts_url` (a feed of alerts per validator), `yields_url` (what a staker really earned), `digest_url` (the story of every epoch), `year_url` (the year 2026 of every validator) and `wallets_url` (where a wallet stakes). |
| `v1/mainnet-beta/aggregated-history.json` | once per epoch | `max-age=300` | Compact epoch-by-epoch history used by the StakeMap charts. |
| `v1/mainnet-beta/<epoch>/<file>.json` | never (immutable) | `max-age=31536000, immutable` | Archived snapshots, several per epoch. Cache them forever. |
| `v1/mainnet-beta/validators/index.json` | once per epoch | `max-age=300` | Every validator seen since epoch 820, active or gone: vote and identity keys, current and former names, first and last epoch, latest active stake and stake rank. |
| `v1/mainnet-beta/validators/<vote_pubkey>.json` | once per epoch | `max-age=300` | One validator's history: an entry per finalized epoch with total stake, stake by registry group, stake rank and (since epoch 1042) commission, client version, delinquency and Jito fields. See [Per-validator history](#per-validator-history). |
| `v1/mainnet-beta/validators/silent.json` | with every `live.json` | `max-age=60` | Who has stake and does not vote now, with the epoch and the day of the last vote. See [Who does not vote](#who-does-not-vote). |
| `v1/mainnet-beta/app/live.json` | with every `live.json` | `max-age=60` | The live snapshot in a fifth of the size. See [Light files](#light-files). |
| `v1/mainnet-beta/app/history-<epoch>-<hash>.json` | once per epoch, under a new name | `max-age=31536000, immutable` | The whole history as columns, about 0.25 MB on the wire. The address is `history_app_url` in the manifest. |
| `v1/mainnet-beta/app/epochs/<epoch>-<hash>.json` | never (immutable) | `max-age=31536000, immutable` | One light snapshot per finalized epoch, corrections applied. The addresses are in the history file. |
| `v1/mainnet-beta/app/pools.json` | once per epoch | `max-age=300` | Every stake pool of Solana with 1 SOL or more, named in the registry or not. See [All stake pools](#all-stake-pools). |
| `v1/mainnet-beta/stakers/index.json`, `v1/mainnet-beta/stakers/<GROUP>.json` | once per epoch | `max-age=300` | Every pool, program and large holder: stake, validators, who joined, who left. See [Stakers](#stakers). |
| `v1/mainnet-beta/events/latest.json`, `v1/mainnet-beta/events/by-group/<GROUP>.json` | once per epoch | `max-age=300` | Who came, who left, who added, who took back. See [Events](#events). |
| `v1/mainnet-beta/programs/` | once per epoch | `max-age=300` | What a delegation program says about its validators: target, verdict, rules. See [Why stake is given](#why-stake-is-given). |
| `v1/mainnet-beta/unlocks.json` | once per epoch | `max-age=300` | Staked SOL that is still locked: every date it opens, with the amount, the validators and the owners. See [Unlocks](#unlocks). |
| `v1/mainnet-beta/logos/index.json`, `v1/mainnet-beta/logos/<vote_pubkey>.webp` | when a logo changes | `max-age=300`, `max-age=86400` | The logos of the validators from one place, square, 128 pixels. See [Logos](#logos). |
| `v1/imgs/index.json`, `v1/imgs/<name>`, `v1/imgs/192/<stem>.webp` | when a logo changes | `max-age=300`, `max-age=2592000` | The logos of the registry, as they lie in `imgs/` of this repository and small. See [Logos](#logos). |
| `v1/mainnet-beta/yields/latest.json`, `v1/mainnet-beta/yields/network.json`, `v1/mainnet-beta/yields/by-validator/<vote_pubkey>.json`, `v1/mainnet-beta/yields/pools.json` | once per epoch | `max-age=300` | What a staker really earned with every validator, epoch by epoch since July 2025, and the rate of a year. See [Yields](#yields). |
| `v1/mainnet-beta/year/2026.json`, `v1/mainnet-beta/year/2026/<vote_pubkey>.json`, `v1/mainnet-beta/cards/2026/<vote_pubkey>.jpg`, `v1/mainnet-beta/cards/2026/<GROUP>.jpg` | once per epoch until the year is over | `max-age=3600` | The year 2026 of the network, of every validator and of every pool with a token: what stakers and holders earned, who came, and a picture of it. See [The year](#the-year). |
| `v1/mainnet-beta/wallets/<abc>.json`, `v1/mainnet-beta/wallets/votes-<epoch>.json`, `v1/mainnet-beta/wallets/validators.json`, `v1/mainnet-beta/wallets/index.json` | once per epoch | `max-age=3600` | With whom a wallet stakes, found by the hash of its address, and how many wallets stake with every validator. See [Wallets](#wallets). |
| `v1/mainnet-beta/alerts/<vote_pubkey>.xml`, `v1/mainnet-beta/alerts/<vote_pubkey>.json`, `v1/mainnet-beta/alerts/index.json` | every hour, a file when its alerts change | `max-age=300` | Stake alerts of a validator: what comes, what is about to leave and what puts stake at risk, as an Atom feed and as JSON. See [Alerts](#alerts). |
| `v1/mainnet-beta/digest/latest.json`, `v1/mainnet-beta/digest/<epoch>.json`, `v1/mainnet-beta/digest/week.json`, `v1/mainnet-beta/digest/epochs.xml` | once per epoch | `max-age=300` | The story of every epoch and of the last seven days, in numbers and in plain sentences. See [Epoch by epoch](#epoch-by-epoch). |
| `v1/mainnet-beta/cards/index.json`, `v1/mainnet-beta/cards/validators/<vote_pubkey>.jpg`, `v1/mainnet-beta/cards/stakers/<slug>.jpg` | once per epoch | `max-age=300`, `max-age=3600` | A picture for a link, 1200 x 630: the validator or the staker with its stake over time. See [Pictures for links](#pictures-for-links). |
| `v1/registry/stakepools_list.csv` | with every archived snapshot (content changes only when the registry changes) | `max-age=14400` | The curated registry of pools, programs and stakeholder groups the pipeline classifies against. |

## status.json

```json
{
  "cluster": "mainnet-beta",
  "last_success_utc": "2026-10-10T07:36:59Z",
  "last_attempt_utc": "2026-10-10T07:36:59Z",
  "consecutive_failures": 0,
  "current_epoch": 1053,
  "epoch_completed_percent": 64.48935185185185,
  "expected_interval_seconds": 300
}
```

`expected_interval_seconds` is the advertised cadence. Recommended staleness rule: compute `age = now - last_success_utc`; treat data as delayed when `age > 3 * expected_interval_seconds`, as unavailable when `age > 12 * expected_interval_seconds` or `consecutive_failures >= 3`. Read the interval from the file instead of hardcoding it: backend cadence changes then require nothing on your side. StakeMap applies this rule with minimum ages on top of it: active stake changes only at epoch boundaries, so a short delay matters little to a reader.

## Snapshot structure

Top-level keys of `live.json` and every archived snapshot:

| Key | Contents |
| --- | --- |
| `metadata` | `timestamp_utc`, `epoch`, `epoch_completed_percent`, `cluster_name`. |
| `script_info` | Run diagnostics: `run_mode` (`full` or `light`), `execution_time_seconds`, `total_validators_in_cluster`, `total_validators_processed_successfully`, `gpav2_fallback_count`, `withdraw_authority_cache`, `checker_version` (since 6.0), `jito_metadata` (`status`: `ok`, `cached` = the Jito API failed and the last good response, at most 24 hours old, was reused, `unavailable` or `skipped`; `validators`: entries loaded; `cache_age_seconds`: age of the reused copy, null when fresh), `validator_age_registry` (since 6.2: `status` ok or missing, `updated_epoch`, `validators`), `engine` (since checker 6.4, epoch 1049, 4 October 2026: diagnostics of the stake engine that reads every stake account of the cluster in one pass - `status` (`ok`, `failed`, `disabled`, `missing` or `skipped`), `served` (validators taken from that pass), `cli_fallback` (validators read one by one through the Solana CLI instead) and, when the pass ran, `unreconciled` with `unreconciled_votes` (validators whose stake from the pass did not match the `activatedStake` the cluster reports) and counters of the pass such as `accounts`, `stake_accounts`, `pages` and `seconds`). |
| `pool_definitions` | The registry rows used for classification: `short_name`, `long_name`, `group`, `category`, `type`, `public_key`, `description`, `url`, `image`. A row with `withdrawer` is told by two keys together: `public_key` is its stake authority, `withdrawer` its withdraw authority. Such a row comes before the ones with a single key, so one wallet can hold several programs. Rows of type `L` and `U` go by the lockup of a stake account and hold only what belongs to no other row: `L` while the lockup runs, `U` when it is over, and `public_key` names the family (see [Stakers](#stakers)). The day a lockup ends, its stake goes from the first to the second. Rows of type `A` go by the seed in the address of a stake account and hold what no row before them has claimed: `public_key` is `word:0`, and the tenth column of the registry names the validators where this seed means something else (see [Stake in custody](#stake-in-custody)). Rows of type `V` come last and go by the validator: `public_key` is `with:<vote account>`, and the row holds what no other row has claimed there (see [Stake through an app](#stake-through-an-app)). |
| `validators` | One entry per validator, see below. |

Each `validators[]` entry:

| Key | Contents |
| --- | --- |
| `info` | `identity_pubkey`, `vote_pubkey`, `name`, `details`, `website`, `icon_url`. `name_from_history: true` stands next to a name that the validator has not published again since it changed its identity: it is the last known one. |
| `totals` | `total_active_lamports`, `total_activating_lamports`, `total_deactivating_lamports`, `total_stake_accounts`. |
| `aggregations.by_group` | Stake grouped by registry group: `name`, `active_lamports`, `activating_lamports`, `deactivating_lamports`, `count`, `percent`, `authority_keys`. |
| `aggregations.by_pool`, `aggregations.by_category` | Same idea at pool and category granularity. |
| `taken_out_lamports`, `taken_out_staying_lamports` in these rows, `aggregations.passed_on` | Stake that was taken out of a pool and is not gone yet, only where there is some. See [Stake that is taken out of a pool](#stake-that-is-taken-out-of-a-pool). |
| `other_stake_account_keys` | Stake accounts that matched no registry entry, at most 200 per validator. |
| `meta` | Validator metadata as of the snapshot (since checker 6.0, epoch 1042, 25 September 2026; absent in older snapshots): `commission` (inflation commission, percent, may be fractional), `commission_bps` (the same in basis points, since 6.1), `block_revenue_commission_bps` (vote account v4, null until set), `client` (since 6.2: the raw `clientId` string exactly as `solana validators` reports it, e.g. `Agave`, `AgaveBam`, `Firedancer`; null when the CLI gives none), `version` (client version string, may be `unknown`), `validator_age`, `validator_age_epoch`, `validator_age_source`, `validator_age_is_min` (since 6.2/6.3: the age of the VOTE ACCOUNT in epochs with the definition of Jito's ValidatorHistory program - the number of epochs with non-zero vote credits, the Steward's tier-3 input. The value is computed by this dataset's history builder once per epoch: Jito's record is the base and is extended with this dataset's finalized epochs after Jito's last update epoch (`validator_age_source` = `jito`); when Jito has no record for the vote account the age is counted from this dataset alone (`validator_age_source` = `own`: epochs with non-zero credits since epoch 1042, active-set presence with stake before that), and `validator_age_is_min` is true when the vote account predates this dataset (the age is then "at least N"). `validator_age_epoch` is the last FINALIZED epoch counted; the current epoch is not in it - add one when `epoch_credits` of this snapshot is above zero. A validator absent from every finalized epoch (new in the current epoch) has `0` / `own`. Jito keeps its history per vote account, so an operator who moved to a new vote account starts from zero and a vote account handed to a new operator keeps its history: it is the age of the vote account, not of the person or company behind it. null only when the builder's registry is missing. NOT the same thing as `first_epoch` in the validators index, which only says since when this dataset tracks the validator), `delinquent` (bool), `credits`, `epoch_credits`, `skip_rate` (percent or null when the validator had no leader slots yet), `last_vote`, `root_slot`, `cli_activated_stake_lamports` (the stake figure reported by the cluster, a cross-check for `totals.total_active_lamports`), and `jito` - an object or `null` when the validator is unknown to the Jito network or the Jito API was unavailable for the run: `mev_commission_bps` (null while a Jito validator has produced no block yet in the epoch: the tip distribution account for the epoch is created at its first leader slot), `priority_fee_commission_bps`, `running_jito`, `running_bam`, `bam_connection_rate`, `directed_stake_target`, `directed_stake_lamports`. |

All amounts are lamports (integers, 1 SOL = 1e9 lamports). Commissions in `meta` are percent (`commission`) or basis points (`mev_commission_bps`, `priority_fee_commission_bps`: 10000 = 100 percent). Within one epoch a validator's active stake is constant, so any two snapshots of the same epoch agree on `active_lamports` for every validator they both cover.

### Stake that is taken out of a pool

Whoever gives the token of a stake pool back can ask for stake instead of SOL. The pool splits a part off its stake account and hands it over, the new owner unstakes it, and it leaves with the end of the epoch. Until then it is active stake whose keys are not those of the pool any more. It is counted where it was, so the stake of a pool falls when it is really gone:

- `active_lamports` and `deactivating_lamports` of the pool hold it, and `taken_out_lamports` says how much of `active_lamports` it is. What the keys of the pool itself hold is `active_lamports` minus `taken_out_lamports`.
- It can lie for some epochs before somebody unstakes it. `taken_out_staying_lamports` is the part that has no order to leave yet. After ten epochs it counts as the stake of whoever keeps it.
- `aggregations.passed_on` of a validator is the whole record, one row per hand-over: `[row it was in, row whose keys hold it now, lamports]`, and for stake that stays `[..., ..., lamports, lamports that stay, epoch it was taken out]`. With it every number can be brought back to what the keys say. `script_info.taken_out` adds up the snapshot: `validators`, `lamports`, and `since`, the percent of the epoch from which on it was followed.

How it is found: within an epoch the active stake of a validator is fixed, it can only change hands. What one row has lost since the epoch began and another row has won is the same stake. Three kinds of hand-overs are not counted this way and belong to the new owner from the first day: stake that a pool receives, stake that a known owner keeps, and anything below 1 SOL. The record of all epochs since 820 stands in [`taken-out/epochs.json`](taken-out/), the archived snapshots before December 2026 stay as they were recorded. In the 306 turns of an epoch since then 81.3 million SOL seemed to come into `OTHER` from nowhere; the record explains 75.7 million of them.

## Per-validator history

`v1/mainnet-beta/validators/<vote_pubkey>.json` is rebuilt once per epoch from the finalized snapshot of that epoch (the same snapshot the aggregated history uses), so the current epoch is not in it yet: take the current state from `live.json`. Stake is keyed by the CURRENT registry group, also for old epochs (retroactive regrouping: when a pool is renamed in the registry, the whole history follows).

| Key | Contents |
| --- | --- |
| `vote`, `identity`, `name`, `aliases` | Keys and the current name; `aliases` lists former names, `name_changes` and `identity_changes` say from which epoch each value applied. |
| `icon_url`, `website`, `details` | What the validator says about itself, as of its last epoch. |
| `current` | The epoch that runs now, in the shape of an entry of `epochs`, with `age` (age of the vote account, this epoch included). Missing when the validator has no stake any more. `epochs` holds finished epochs only. |
| `validators_count`, `same_name` | Validators with stake in the running epoch (the base of `stake_rank`); true when another validator with stake carries the same name. |
| `validator_age`, `validator_age_epoch`, `validator_age_source`, `validator_age_is_min` | Age of the vote account in epochs with Jito's definition (epochs with non-zero vote credits, counted per vote account: a new vote account starts at zero even for a long-running operator), computed through the last finalized epoch (`validator_age_epoch`): Jito's record extended with this dataset's epochs (`jito`), or this dataset alone when Jito has no record (`own`; `validator_age_is_min` true = the account predates the dataset, age is at least N). `jito_validator_age` / `jito_validator_age_epoch` keep Jito's raw values for audits. Not to be confused with `first_epoch`, which is when this dataset started tracking the validator (820 at the earliest). |
| `first_epoch`, `last_epoch`, `epochs_count` | Coverage. A validator whose `last_epoch` is behind the index `last_epoch` has left the active set. |
| `epochs[]` | Ascending. Each entry: `epoch`, `ts` (snapshot time), `active`, `activating`, `deactivating` (lamports), `accounts` (stake accounts), `stake_rank` (1 = largest active stake in that epoch), `groups` (registry group -> `[active, activating, deactivating, accounts]`, lamports and the number of stake accounts; a fifth number, only where there is some, is the part of `active` that was [taken out of the pool](#stake-that-is-taken-out-of-a-pool) and is not gone yet, a sixth how much of that has no order to leave; `OTHER` = stake that matched no registry entry), `meta` (compact: `commission`, `commission_bps`, `client` (since epoch 1043), `credits` (vote credits earned in the epoch, since epoch 1044), `mev_bps`, `pf_bps`, `version`, `delinquent`, `jito`, `bam`; null before epoch 1042). |

`validators/index.json` lists all validators with `vote`, `identity`, `name`, `icon_url`, `aliases` (former names), `former_identities`, `first_epoch`, `last_epoch`, `epochs`, `active_lamports`, `stake_rank`, `groups` (count), `validator_age`, `validator_age_epoch`, `validator_age_source` and `validator_age_is_min`; `active_lamports` and `stake_rank` are those of the running epoch (`epoch`, `ts`), and a validator without stake keeps the amount of its last epoch and has no rank (null); the rest is as of each validator's last epoch, sorted by last epoch then stake; `active_validators_count` counts the ones present in the latest epoch.

### Who does not vote

`validators/silent.json` is a small file with every validator that has active stake and does not vote at this moment: `validators` = `{"<vote_pubkey>": [last_vote_epoch, active_lamports, last_vote_day]}`, the largest stake first, `ts` = when it was looked at. Stake there earns nothing until the validator votes again.

- The epoch is `0` and the day `null` for a validator that has never voted. The day is in UTC, worked out from the slot of the last vote and the ends of the epochs around it.
- A node that is away for some minutes stands here too. From one whole epoch on, `last_vote_epoch` below the epoch before this one, its stakers have missed the rewards of an epoch.
- When most of the network would stand in it, the node that we ask is behind and not the network: then the last good file stays, and `ts` says how old it is.

## Corrections of past epochs

Sometimes a program or a pool is found late: its stake has stood inside another row, or in `OTHER`, in every snapshot before. When its past amounts can be worked out from the chain, they are published in [`history-corrections/`](history-corrections/), one file per registry row with the way it was done and how exact it is, and `aggregated-history.json` and the per-validator files are built with them. So the history of every stake pool begins with the pool itself, or with epoch 820, and not with the day its row was added. From the epoch `at_most_from` on, which was not over when a file was written, a row takes no more than its source holds in the snapshot, and a number far above all stake means the whole of it.

The snapshots themselves are never changed: a snapshot shows what was known in its epoch, the history shows what is known now. The light snapshots in `app/epochs/` are corrected copies: `metadata.corrected_rows` names the rows, `metadata.recorded_snapshot_url` leads to the recorded file.

What was taken out of the pools in past epochs is worked in the same way, from [`taken-out/epochs.json`](taken-out/). Since December 2026 the pipeline does it before a snapshot goes out, and the snapshot holds the record of it.

## Light files

The files the StakeMap app reads. They hold the same numbers as the documented ones above, checked against them before every publication, without what a page never shows.

`app/live.json` and `app/epochs/<epoch>-<hash>.json` have the shape of a snapshot. Each validator keeps `info`, `totals`, `meta` and `aggregations.by_pool` with `name`, `count` and the three amounts, and the two of [stake that was taken out](#stake-that-is-taken-out-of-a-pool) where there is some; `other_stake_account_keys`, `authority_keys`, `percent` and the roll-ups by group and category are left out. Roll `by_pool` up with `pool_definitions` (`short_name` -> `group`). In `app/live.json` the `info` of a validator also has `logo` when its picture lies in [`logos/`](#logos): the checksum for `?v=`.

`app/history-<epoch>-<hash>.json` is the aggregated history as columns. Every array is as long as `epochs`:

```json
{
  "schema_version": 1,
  "last_epoch": 1125,
  "epochs": [820, 821, 822],
  "ts": ["2025-07-20T22:39:12+00:00", "..."],
  "completed": [93.14, 89.25, 94.8],
  "total_active": [399980847880042600, 401445042274475460, 399588547164198340],
  "validators": [1086, 1078, 1088],
  "groups": { "JITO_POOL": { "active": [], "activating": [], "deactivating": [], "validators": [] } },
  "defined": { "JITO_POOL": [820, 1125] },
  "name_remap": {},
  "snapshots": ["https://data.stakemap.info/v1/mainnet-beta/app/epochs/820-....json", "..."]
}
```

A group has a fifth column, `taken_out`, where stake was [taken out of a pool](#stake-that-is-taken-out-of-a-pool) and was not gone at the end of an epoch. `defined` says in which epochs the registry knew the group, `name_remap` maps former group names to the current ones, `snapshots` holds the address of the light snapshot of each epoch. A name with a hash never changes its content: keep it forever. For the newest file read `history_app_url` in the manifest.

## Stakers

A staker is a pool, a program or a large holder: one registry group. `stakers/index.json` has one line for each of them, `fields` names the columns: `group`, `name`, `category`, `image`, `url`, `active`, `validators` (count), `previous` (active stake one epoch earlier), `funded` (validators with 100 SOL or more from this staker; many pools leave about 1 SOL with validators they do not fund) and `median` (what the one in the middle of them has, `null` when there are fewer than six). The line `OTHER` is all stake without a known owner and has no file of its own.

`stakers/<GROUP>.json` is one of them in the running epoch: `active`, `previous`, `network` (all active stake), `joined` and `left` (validators, against the epoch before), `validators` as rows of `[vote, name, active, activating, deactivating, active one epoch earlier]`, `keys` as `[type, public key, registry row]`, `history` as columns (`epochs`, `ts`, `active`, `validators`). `stakers/<KEY>.json`, with a `key` of `entities.json`, has the same for an owner of several rows, all of them together, and in `parts` what each of them holds. For the pools and programs that say why they move stake, `why` adds up the reasons of the last ten epochs: `epochs` (first and last), `left` and `came`, each a list of `[reason, validators, lamports]` with the largest sum first; the line without a reason, if there is one, has `null` in its place.

Some owners hold more than one row of the registry. `entities.json` in this repository names them (`key`, `name`, `image`, `url`, `description`) with their `groups`, each with a short `label` of 22 characters at most, while the full name is the `long_name` of its row; `app/live.json` carries the same list as `entities`. `proofs` in both files says how the owner of a group is known: one to three links per group, each with a `label` and a `url`. `managers` in the same file names keys that manage the stake of a group and do not own it, such as the wallet that signs for an exchange: registry group -> list of keys. They stand as `managers` in `stakers/<GROUP>.json`, and `stakers/index.json` has all of them the other way round, key -> group, so that whoever looks for such a key finds its stake. The stake of an owner is the sum of its rows, but a validator can have stake from two of them, so `entities` in the history as columns holds the number of different `validators` for every owner and every epoch, with the `groups` it was counted for.

A row whose owner is known from the chain and from block explorers says so in its `description` ("How we know: ..."), and `proofs` in `entities.json` leads to the public pages where it can be checked: registry group -> list of `label` and `url`. For the owner `SOLANA_FOUNDERS`, the stake that the genesis of Solana gave to its founders, the proof is the launch code itself: it names 15 stake positions, and the address of every account follows from it. Nine of them stand as `FOUNDERS_NINE`, three more as `FOUNDERS_THREE`, the other three no longer lie there.

**Locked stake, by where it comes from.** A stake account that was ever under a lockup keeps two things for good: the key that kept the lockup and the date on which it ends or has ended. A part that is split off takes both along. [`lock-families.json`](lock-families.json) says which of these marks belong together: `families` with their `name`, `what` it is, `how_we_know` and `links`, and `rules`, read from the top, the first one that fits decides. A rule names the keys that kept the lockup (`keepers`), the withdraw authorities (`wallets`), the stake accounts themselves (`accounts`), the first and the last date (`from`, `to`), the days of the month (`days`) and the largest stake in SOL (`most`); what it does not name it does not ask. A stake account that was looked at one by one stands in `accounts` as the first 16 signs of the SHA-256 of its address, and a wallet can stand in `wallets` in the same way: an account keeps its address when it goes to another wallet, and a part that is split off stays in the wallet at first. Every family has two groups in the registry, one while the lockup runs and one when it is over, under the owners `BIG_CURRENT_LOCKED` ("Big locked stakes") and `BIG_OLD_ONCE_LOCKED` ("Old big once locked stakes"). On the day a lockup ends its stake goes from the one to the other by itself. The name of a part says where the stake comes from, not whose it is today. The rows have the type `L` (locked) or `U` (over), and `lock:<family>:running` or `lock:<family>:over` in place of a public key; the light files of `app/` leave it empty, since it is no address.

### Stake through an app

Some apps run a validator of their own, or have one run under their name, and offer it to those who stake. No key on the chain says through which app a stake came, but the validator does: the rows of the kind `THROUGH_AN_APP` have the type `V` and `with:<vote account>` in place of a key, and hold what no other row has claimed on that validator. This SOL belongs to the people who staked it and not to the app. A large holder who chose the validator without its app is in the same row.

Is it really the app? Most stake accounts are made with a seed, a short text that goes into the address, and every app writes it in its own way. On 1 January 2027 we read how 50 accounts of every app were made, 40 taken by lot and the ten largest:

| Row | Validators | What the app writes | By lot, of 40 | The largest, of 10 |
| --- | --- | --- | --- | --- |
| `APP_LEDGER` | Ledger by Figment, Ledger by Bitwise | `stake:` and 26 hexadecimal digits | 40 | 10 |
| `APP_EVERSTAKE` | Everstake | `exodus:` and the time, or `everstake`, a partner and the time | 27 and 3, 10 without a seed | 5 and 5 |
| `APP_TANGEM` | the validator with the website tangem.com | 30 hexadecimal digits | 40 | 9, one could not be read |
| `APP_SOLFLARE` | Solflare | `stake:` and a number | 40 | 10 |
| `APP_SOLANA_MOBILE` | Solana Mobile Validator | `stake:` and a number | 40 | 8 |
| `APP_TRUST_WALLET` | Trust Nodes | 32 letters and digits, a new key every time | 40 | 10 |
| `APP_PHANTOM` | Phantom Validator | nothing, every account has a key of its own | 40 | 7 |
| `APP_BITGET` | Bitget Wallet | nothing, every account has a key of its own | 40 | 10 |

Where the app writes nothing, the validator alone speaks for it, and some of the stake may have come from other apps. Everstake is no wallet but a company that runs a validator for several of them.

### Stake of a fund

A fund that is listed in the United States tells the SEC every quarter how much SOL it holds and stakes. Validators whose stake shows the same amount on the same days belong to it. The rows of the kind `FUNDS_AND_COMPANIES`, with the stake that was active or on its way in the epoch in which the day ended:

| Row | Validators | Day | In the report, SOL | In this archive, SOL | Epoch |
| --- | --- | --- | --- | --- | --- |
| `FUND_BITWISE` (BSOL) | Bitwise Onchain Solutions, named in the report | 31 December 2025 | 5,154,309 held | 5,153,748 | 903 |
| | | 31 March 2026 | 6,905,641 held | 6,907,593 | 949 |
| | | 30 June 2026 | 8,047,219 held | 8,066,147 | 995 |
| | | 30 September 2026 | 11,304,758 held | 11,330,722 | 1046 |
| `FUND_FIDELITY` (FSOL) | three without a name | 31 March 2026 | 848,168 staked | 847,844 | 949 |
| | | 30 June 2026 | 1,681,514 staked, 99.64% of what it held | 1,688,751 | 995 |
| | | 30 September 2026 | 2,034,562 staked | 2,035,846 | 1046 |
| `FUND_GRAYSCALE` (GSOL) | three without a name | 31 December 2025 | 1,293,747 held | 1,297,987 | 903 |
| | | 30 June 2026 | 1,373,774 held | 1,406,485 | 995 |
| | | 30 September 2026 | 1,821,063 held | 1,848,944 | 1046 |

The funds of Bitwise and Grayscale hold nearly all of their SOL staked. Where a row ends with `:0`, it takes only the stake accounts on the validator whose seed is `0`: this is how the custody of Coinbase makes them, one for every cold wallet, and both funds name it as their custodian. The links to the reports are in `proofs`.

### Stake in custody

Funds, companies and other large holders keep SOL in cold wallets at Coinbase and stake it from there. They [choose the validator themselves](https://help.coinbase.com/en/prime/staking/partial-amounts-and-addresses), by its vote account. The row `COINBASE_CUSTODY` has the type `A` and `word:0` in place of a key, because this custody makes the address of a stake account from the wallet and the seed `0`, one account for every wallet. It holds this stake with all validators, as far as no other row has claimed it: the funds of Bitwise and Grayscale lie in the same custody and have rows of their own. Whose SOL it is does not show.

Is it really Coinbase? It [gives every new wallet of its custody 0.05 SOL](https://help.coinbase.com/en/prime/staking/sol), so the first transaction of a wallet tells. On 1 January 2027 we read it for 987 of the 1,997 wallets, the largest ones, with 99.6 percent of this stake:

| The first SOL came from | In the years | Wallets | Their stake, SOL |
| --- | --- | --- | --- |
| [`59L2oxym...`](https://solscan.io/account/59L2oxymiQQ9Hvhh92nt8Y7nDYjsauFkdb3SybdnsG6h), Coinbase 5 on Solscan | since January 2022 | 942 | 23,712,493 |
| the wallets Coinbase 1, 2 and 3 | August to December 2021 | 19 | 1,087,692 |
| two wallets that gave the same until the day on which Coinbase 1 and 2 began | January to August 2021 | 21 | 3,242,584 |
| somewhere else, or it could not be told | | 5 | 117,372 |

Kraken uses the same seed for the wallets that it keeps for others. Its two validators stand in the tenth column of the row, and what lies there is not counted.

The past comes from the stake accounts: the chain still has the last delegation of each of them, and the ones before that stand in the transactions of their wallets. We held it against the addresses that the snapshots list for validators with few accounts: in 75,355 of 75,752 cases an account stood in the list where we say it was. Accounts that were closed since are known only in part (we read the 483 that can have held the most, and six of them were made in this way), so a small part of this stake stays in `OTHER` for the time before.

## Events

An event is one move of stake between one staker and one validator, found in the active stake of neighbouring epochs. `events/by-group/<GROUP>.json` holds every move of one staker since epoch 820, `events/latest.json` the last ten finished epochs of the whole network, from 1,000 SOL up. Rows are arrays, `fields` names their columns, newest first:

| Field | Meaning |
| --- | --- |
| `epoch`, `until` | The epoch in which the stake was ordered to move, and the last one when moves of one direction in neighbouring epochs make one event. The active amount changes one epoch later. A lockup ends within an epoch and counts at once: with `its lockup ended` it is the epoch in which that day began, and `before` is the stake at the end of the epoch before it. |
| `vote`, `group` | The validator and the staker (`group` only in `latest.json`). `names` maps vote accounts to names. |
| `type` | `came`, `back` (after an earlier stay), `left`, `more`, `less`, `passed` (the stake went over to another staker and stayed with the validator). |
| `before`, `after` | Active stake in lamports. |
| `other` | The second staker of a `passed` move, which stands in the files of both. |
| `why` | For every pool `taken out by holders of the token`, when at least nine tenths of what left had been [taken out as stake](#stake-that-is-taken-out-of-a-pool), and `taken back by its owners` for a staker without a token of that kind (Marinade, an exchange). A `passed` from a part of the locked stake to the part of the same name when it is over says `its lockup ended`: nobody has moved that stake, and it is told however small it is next to what is still locked. Else the reason, when the program behind the stake shows it (see [Why stake is given](#why-stake-is-given)): `client version below the minimum`, `got one of the 40 seats`, `down to its target`. In our words, made from the records of the program around the move. Where no program says more, the flows of the pool do: `moved to other validators of the pool` when others got at least four fifths of what the pool took in these epochs, in the same epoch or in the next one (each SOL counts once), and `the pool became smaller` when nobody got it and the pool stayed smaller; for stake that came `moved from other validators of the pool` and `the pool became larger`. For Marinade Select and the Firedancer program the word is `program`. `null` when it is a bit of both, and for stakers that are not covered. |

A staker is present from 0.1 percent of the largest stake the validator ever had, 10 SOL at least and 100 SOL at most, and gone below half of that. A change counts when it is more than 10 percent of the staker's stake and more than 1 percent of the validator's stake or 1,000 SOL, whichever is less. A gap of one or two epochs with about the same stake on both sides is no event. Stake without a known owner (`OTHER`) stands in `latest.json` from 10,000 SOL up and has no file of its own.

## All stake pools

`app/pools.json` lists every pool of the three stake pool programs (SPL and the two of Sanctum) that holds 1 SOL or more, sorted by active stake: `pool`, `authority`, `mint`, `name`, `symbol`, `program`, `lamports`, `active`, `validators` (count), `vote` when there is only one validator, `group` when the registry names the pool. Names and symbols come from the metadata of the token and are free text of its creator.

**New pools enter the registry by themselves.** Once per epoch the list is held against [`stakepools_list.csv`](stakepools_list.csv). A pool with 10 SOL or more that has no row gets one in the group "Small stake pools"; one with 1,000 SOL or more in two epochs in a row stands on its own from then on, with the name and the logo that its token names, and its whole past goes with it. Pools that held 10,000 SOL or more at any time since July 2025 have a place of their own too. The epochs before a pool had its row stand in [`history-corrections/`](history-corrections/), from 50 SOL on. A name that looks like one that is there already carries the first signs of the address of the pool behind it. The pools that are smaller than 10 SOL are in the list above and stay in "Other". [`registry-rules.json`](registry-rules.json) holds the two limits, the pools that never get a row (`never`), names that a person has chosen (`names`), and a switch for all of it (`scout`).

## Unlocks

A stake account can carry a lockup: until its date nobody can withdraw the SOL, but it can be staked, so it counts for a validator like any other stake. `unlocks.json` lists what is still locked and when it opens. It is read from every stake account of the network, not from announcements.

`total` has the SOL, the accounts and the validators that hold them. `days` and `months` are ascending; each entry has `date` or `month` (UTC), `lamports`, `accounts`, `validators` (count) and `groups` (registry group -> lamports, for example `LOCKED_FTX_2021`; `OTHER` = no registry entry). `validators` maps a vote account to its own dates and amounts, `[[date, lamports], ...]`, and `by_group` has the same for every registry group apart: group -> vote account -> dates. `without_a_date` counts accounts that are locked for more than 20 years or by an epoch only. On its date a lockup only ends: the SOL stays staked until its owner decides otherwise.

## Logos

Validators name the address of their logo on the chain, and these addresses are of every kind: slow, very large, gone, or a page instead of a picture. `logos/index.json` lists the validators with a working one (`logos`: vote account -> the first 8 characters of its checksum, useful as `?v=`), and `logos/<vote_pubkey>.webp` is that picture, square, 128 pixels. The logos belong to their validators; use them to show the validator they stand for.

The logos of the pools, programs and holders of the registry are served from `v1/imgs/`: every file under the name it has in `imgs/` of this repository, and `192/<stem>.webp`, the same picture fitted into 192 x 192 pixels with a transparent ground, a few KB each. An SVG is small as it is and has no such twin. `imgs/index.json` names them all: `files` (name -> the first 8 characters of its checksum, useful as `?v=`) and `small` (the stems with a small picture).

## Pictures for links

For every validator with stake and for every staker with a page on StakeMap there is a picture of 1200 x 630 pixels, the size that X, Telegram, Discord and Slack show under a link: name, place, stake, commission, and the stake since epoch 820 drawn as land. `cards/index.json` lists them (`epoch`, `validators` as vote accounts, `stakers` as slugs, `groups`: registry group -> slug). They are drawn anew once per epoch and may be used with a link to StakeMap.

## Why stake is given

Some programs show why a validator gets their stake. `programs/index.json` lists the programs covered: the Solana Foundation Delegation Program (`sfdp`), read from the public API of the Foundation, the pool of Jito (`jito`), read from its accounts on the chain and its public API, Marinade (`marinade`), read from the open repository of its stake auction, JPool (`jpool`), read from its public API, The Vault (`vault`), read from the public folder of its stake bot, the Shinobi Frontier Pool (`shinobi`), read from the data behind its own page, BlazeStake (`blaze`), read from the page of its Verified Validators program and its public API, and JagPool (`jag`), read from the page of its pool. Eight more publish their rules and not what they decided, they are marked with `basis` = `rules`: see [Programs that publish their rules only](#programs-that-publish-their-rules-only).

| Path | Contents |
| --- | --- |
| `programs/<key>/<epoch>.json`, `programs/<key>/latest.json` | Every validator of the program in one epoch, `rules` (the limits of that epoch), `parts_total` (the target of the whole program by reason). |
| `programs/<key>/parts.json` | The same `parts_total` for all epochs side by side, in columns: `epochs`, `validators` (how many were in the program), `target`, `actual`, and for every part its `lamports` and `validators`, one number per epoch, 0 where the part did not exist. One small file shows how a pool changed what it gives stake for. |
| `programs/split.json` | Every kind of stake of every validator in one small file, for the programs that share their stake by reason: `groups` with `key`, `group`, `epoch` and `parts`, and in `validators` for every vote account its list of `[place in groups, place in parts, lamports]`, the amounts of `latest.json`. `over` has the validators that hold more than their targets, as `[place in groups, place in parts, lamports, until]`: see `over` below. `actual` is the stake of the program with a validator at the end of that epoch, as `[place in groups, lamports]`; what is there beyond it today came after. |
| `programs/offers.json` | What every program gives, for what, and what it asks for. See [How a validator gets stake](#how-a-validator-gets-stake). |
| `programs/reach.json` | What a program would give a validator for one change or two, and which change that is. See [Stake within reach](#stake-within-reach). |
| `programs/<key>/versions.json` | The client versions the program asks for, from the current epoch as far ahead as it has announced: `epoch`, `agave_min`, `firedancer_min` and, where set, the highest ones allowed. Read several times per day, so a validator can see a new minimum days before it counts. `testnet` holds the same for testnet, whose epochs have numbers and times of their own. |
| `programs/sfdp/testnet.json` | The testnet node of every member of the Foundation's program: whose stake on mainnet is about to leave because of it, and when it can come back. New every hour. See [The testnet node](#the-testnet-node). |
| `programs/by-validator/<vote_pubkey>.json` | The same turned around: for every program the last 60 epochs and `timeline`, the verdict of all epochs since the validator joined as `[from, to, word]`. `why` holds the reasons of its moves by registry group, newest first, as `[epoch, until, type, reason]`. `reach` is what is [within its reach](#stake-within-reach). `testnet` is the record of the validator in `programs/sfdp/testnet.json`, for members of the Foundation's program. No file means that no program covered here has ever looked at the validator. |

One record: `state` (`in`, `out`, `applied`, `never`), `label` (the program's own word), `target` (what the program means to give), `actual` (what it counts today), `parts` (the target by reason, for SFDP matching and residual), `issues` (what the program objects to). The newest epoch also has `checks`: every rule with the value of the validator, the limit and `ok`. For every program but `jito`, `target` and `parts` are the numbers of the program, not facts of the chain. The words in `issues` are ours; what a pool writes about a validator in free text stays on its own page. The bot of The Vault moves only a part of the pool per epoch, so a target can stand for many epochs before the stake follows; its parts are `directed` (directed stake), `leaders` (direct stake leaders), `performance` (elite performance) and `gauges`. `approved` says whether the validator is on its list of approved validators, which opens the parts for the leaders and for elite performance.

A program that takes a part away orders the stake back in its own time, so a validator can hold more than its targets for many epochs. Where that is more than five percent and 10 SOL, `over` says which part the stake was: a list of `key`, `label`, `lamports` and `until`, the last epoch in which the validator had this part, or had that much more of it, and then `now` is what it is meant to have of it today. It is kept like an account over the records of all epochs: stake beyond the target belongs to the part whose target went down in the three epochs before, a part that goes up again takes its own stake back first, and what the program takes back is shared by all. What no record explains has no entry. The pool of Jito counts such stake itself, as its part `leaving`.

### Rules that are announced

From 4 January 2027 on the Foundation's program asks for two more things: metrics through the whole epoch, with at most 5 missed hours, and a voting performance of 95% for validators with 25,000 SOL of stake or more. The program measures both already, so the newest epoch says who would not meet them, while there is time to do something about it:

- `coming` of a validator in `programs/sfdp/latest.json`: the announced rules it would not meet by the numbers of this epoch, each as in `checks` with `value`, `limit` and the day `from` which it counts. An empty list means ready.
- `coming` of the whole file: the day (`from`), the `rules`, and for each of them and for both together (`failing`) how many `validators` would not meet them, how many of these have stake of the program now (`with_stake`) and how much (`lamports`).

Once a rule counts, it stands in `checks` and `issues` like all the others and `coming` is gone.

### The testnet node

A validator keeps the stake of the Foundation's program on mainnet only while its testnet node is good in 5 of the last 10 testnet epochs, and an epoch that the node begins with an older client than the program asks for there does not count. So the stake can leave although everything on mainnet is right. `programs/sfdp/testnet.json` puts the word of the program for the past epochs and the versions it has announced for the coming ones together, and says days ahead what will happen. `validators` holds one record per member, by the vote account on mainnet:

| Field | Meaning |
| --- | --- |
| `identity`, `version`, `client` | The testnet node and what it runs now. |
| `good`, `words` | How many of the last ten epochs were good, and the word of the program for each of them as `[epoch, word]`. |
| `spare` | How many of the coming epochs in a row it can still miss; `null` when too few are good already. |
| `outlook` | `null` when all is well. `level` is `risk` (enough good epochs now, too few later if nothing changes) or `below` (too few), `label` says why. `misses` is the first coming testnet epoch that will not count, `before` the last one from which on the node has to be right to keep the stake, both with the time they begin (`ts`). `stops` and `back` name the testnet epoch after which too few are counted, or enough again if the node is right from the next epoch on (`testnet_epoch`), and the mainnet epoch from which on the stake leaves or can come back (`epoch`, `ts`). |

At the top stand `epoch` (the last testnet epoch with a word), `running`, `needed` and `of`, `epochs` (the coming ones with their versions and the time they begin, `from`), and `risk` and `below` with the number of validators and the stake they have from the program. The word for an epoch comes about one epoch after its end, for the epochs in between counts the version the node ran when they began, and the times of coming epochs are estimates. On 27 December 2026 the file named all three validators whose stake was on its way out that day, 206,820 SOL together, while everything on mainnet was right.

### The programs one by one

The pool of Jito selects its validators every ten epochs, ranks those that pass its rules and gives an equal share to everyone who has a seat. Its records say more:

| Field | Meaning |
| --- | --- |
| `rank`, `of`, `seats` | The place among the validators that passed the last selection (`chosen_in_epoch`), counted from the best, and how many places had a seat in it. |
| `parts` | What the validator holds from the pool: `share` (equal share, for a validator with a seat), `directed` (stake that holders of the token directed to it) and `leaving` (stake of a validator without a seat that the pool has not taken back yet, `kind` = `chain`). |
| `moves` | Every increase and decrease of the epoch with its reason and transaction: `up`, `scoring`, `instant`, `deposit`, `directed_up`, `directed_down`. |
| `issues` | The rules that keep a validator out, for selections since epoch 1120 with its `value`, the `limit` and the `epoch` the value comes from. `new` = it entered the pool after the last selection. |
| `score`, `checks` | Newest epoch only: the numbers behind the place, and the rules with their limits. `performance` is what the validator earned in its weakest epoch of the last 30, as a share of what its stake and its blocks could have earned. |
| `ahead` | Newest epoch only: `epoch` of the next selection, `place` in it if nothing changes, `seats`, `ok` when the place is inside them, `share` (what one seat is worth then, in lamports), `made_after_epoch` (the newest epoch the forecast is made from). `issues` when the validator does not pass, with `value`, `limit` and `epoch`; for the rule about BAM `value` is the number of epochs it comes to until the selection. `later` holds its place in each of the three selections after that as `[epoch, place]`, when everybody stays as they are now; `null` where it still does not pass. |
| `selected` | Newest epoch only, for a validator whose seat the last selection has changed: `lost` or `new`. |

The pool selects in the middle of an epoch, and its stake moves from the next one on. `latest.json` and the last entry in `by-validator` follow a selection from the hour in which it stands on the chain, and `selected` in `latest.json` counts what it changed: its `epoch`, the `seats`, how many validators `kept` theirs, `lost` it or got a `new` one. The file of an epoch, `parts.json` and `timeline` hold the seats that were in force in that epoch.

`rules` and `ahead` in `latest.json` hold the settings of the pool as they stand on the chain, the epoch of the next selection, its seats and what the last seat takes, and in `ahead.later` the same for the three selections after it. Reasons and forecast are made from the accounts the program of the pool reads itself (Jito's ValidatorHistory: both commissions, the connection to BAM and the rewards of every epoch), with the rules of its published code. `rebuilt` is the proof: the last selection made once more from these accounts, the number of its `scores` and how many of them came out `equal`. For the selection of epoch 1120 all 624 did. `ahead` stays a forecast, because validators change their settings: made ten epochs before the selection of epoch 1120, it put 297 of 307 validators on the right side of the last seat.

Marinade gives its stake in an auction that is held in every epoch, before the stake moves, and publishes each one with all of its inputs. The records go back to epoch 820. Every amount of an offer is SOL per 1,000 SOL of stake and epoch:

| Field | Meaning |
| --- | --- |
| `price`, `eligible` | Of the whole file: the offer of the last validator that still got stake, and how many could take part. |
| `rewards`, `bond_for_thousand` | Of the whole file: the inflation, MEV and block rewards of the network, and how many SOL of bond 1,000 SOL of new stake need. |
| `label` | `Won stake`, `Outbid`, `Bond too small`, `No room` (its hosting company or its country holds as much stake as the auction allows, then no bond helps), `Not admitted` (a rule of the auction, see `issues`), `No bond`. |
| `offer`, `bid` | What the validator leaves to its stakers: inflation and MEV after its commissions, what it shares of its blocks, and its bid. |
| `pays` | What a winner pays from its bond: only what its other rewards lack to reach the price. |
| `place`, `of` | The place of the offer among all who could take part. |
| `bond`, `wants` | Its bond in SOL and the most stake it asks for, in lamports. |
| `limit` | What kept a winner from more: `bond` (its bond covers no more), `wish`, `share` (one validator gets at most a fixed part of the pool), `price` (it was the last one). |
| `needs` | Newest auction only, for a validator without stake: the smallest `bond` and `bid` that would have been enough, the `stake` it would have won with them and the `cost` in SOL per epoch. |
| `ladder` | Newest auction only: what a bond of 7, 10, 20, 50 and 100 SOL would have carried, as `[[bond, stake, cost], ...]`, for an offer that nobody beats and without a wish. A winner pays the price of the auction and not its own bid, so a higher bid costs no more. |
| `queue` | Newest auction only, for a validator that is to get or to lose stake: how much SOL is `before` it in the order in which the pool moves stake, and in about how many `epochs` half of its own has moved at the usual pace. |
| `pace` | Of the whole file, newest auction only: what the pool takes back from validators in one epoch, the middle one of the last thirty. |
| `rebuilt` | Of the whole file: the auction held once more from its published inputs, by the published rules, and for how many of the `validators` the same stake came out (`equal`). Since epoch 1003 it has been all of them, in every auction. |

`target` is what a validator won, `actual` the stake of Marinade with it when the auction was held. The pool goes from one to the other step by step, in its own order, and that can take many epochs: from epoch 1060 to 1125 seventy percent of the SOL that left came from the first fifth of this queue. The newest file names every validator of the network, an older one those that had a bond or stake of the pool. The stake of Marinade Select is not part of the auction.

JPool gives slots, and its records cover every validator of the network, because `issues` also says what the ones without a slot are missing: a bond of at least 1 SOL, a published name and picture, a place inside the slots. `label` is the slot; `rank`, `of` and `rank_in` are the place, the number of slots and the kind of slot (Community Good, Direct Stake or Performance). The parts are `community_good`, `performance`, `matching` (direct stake matching) and `direct` (direct stake), and they add up to the target of the whole pool. The places are counted anew in every epoch, but a slot stays with its holder, and a free one goes to one of the best places: from epoch 1066 to 1125 the Performance slots changed hands in 21 of 60 epochs. `waits` tells a validator without a slot where it stands: `in` (the kind of slot), `place`, `seats`. The records go back to epoch 1015.

The Shinobi Frontier Pool measures how far a validator stands from the rest of the stake and stakes with the highest scores that fit into its limits per hosting provider and place. `score` is its Frontier Score (0 to 100), `rank` and `of` are the place among all measured validators, `rules.last_score` is the lowest score that has stake. `issues` applies the published rules of the pool to its published measurements, and `rules.explained` says how many of the validators it really chose are found this way: all 40 in most epochs, at least 38 in all but two of the first 62. The records begin with epoch 1064, the first one under the present rules.

BlazeStake publishes a target for each validator of its Verified Validators program and the stake that its holders have directed to a validator of their choice. These two parts, `verified` and `custom`, are the target; the part `rest` is what the chain shows above it, the votes of the gauges and the equal part of the set, and is marked with `kind` = `chain`. BlazeStake keeps no past, so these records begin with epoch 1126.

JagPool stakes with validators in Latin America and Asia-Pacific and publishes the target of each one by reason: `performance`, `goods` (public goods, what a validator has contributed to the community), `partners` and `directed` (directed stake and snapshot providers). `goods` next to `parts` is the weight of the contributions, 1 to 4. These records begin with epoch 1126 as well.

`programs/jito/rules.json` holds the settings of Jito's pool that decide who gets stake (`now`) and every change of them since July 2026 (`changes`, newest first), each with `epoch`, `time`, `tx` and, per setting, `from` and `to`. All of it is read from the chain. The newest file of the pool names it in `rules_url`.

### Programs that publish their rules only

DynoSOL (`dyno`), Marinade Select (`select`), Phase Delegation (`phase`), the Firedancer Delegation Program (`firedancer`), SOL Strategies (`stke`), Definity (`definity`), StarPool (`star`) and Layer33 (`layer33`) say what they look for, but not what they decided about a validator. So their files say two things that anybody can check, and nothing more:

- **Who is in**, from the chain: `label` is `In the pool`, `Joining`, `Leaving` or `Left the pool`, `actual` the stake of the epoch, `next` what it will be with the orders of this epoch, `since` the first epoch of the present stay. `target` is `null`, since nobody publishes it. What a pool leaves behind with a validator it does not fund, often about 1 SOL, does not count.
- **How every validator of the network stands against the rules that can be measured**: `checks`, each with `value`, `limit` and `ok`, and `issues` for the ones it misses. A limit that the program only recommends has `soft` = `true` and is no issue. A validator outside has the label `Meets the rules that can be measured`, `Misses 1 of 4 rules that can be measured`, or `By invitation` where nobody can apply. `apply` is the address to ask at.

`latest.json` names all validators with stake, the file of an epoch only those that had stake of the program in it or lost it. `asks_too` lists what no data can show and the team of the program judges: contributions, a region, an application. A validator that meets everything here may ask for stake, it has no right to it. The rules are the ones that stood on the sites of the programs in October 2026 and are held against epochs since then; when stake left after a rule was broken, `why` says `breaks a published rule: ...`, and otherwise it stays `null`. The Wiz Score comes from [Stakewiz](https://stakewiz.com), once per epoch, and its limit is the score that nine of ten validators in the pool reach.

In `programs/offers.json` each of them has one entry, `stake`, with what its validators hold (`low`, `middle`, `high`), `asks_too`, and `could_ask`, the number of validators outside that meet the rules that can be measured.

## Yields

What a staker really earned with a validator, measured epoch by epoch since epoch 820 (July 2025): the inflation reward after commission, the MEV tips after commission and after the 3.09 percent that stay with Jito, and the priority fees that a validator shares, less 1.5 percent on their way. Past rates are no promise.

`yields/latest.json` has the rates of a year, `fields` names the columns:

| Field | Meaning |
| --- | --- |
| `vote`, `stake`, `commission`, `mev_commission` | Vote account, stake in SOL, commission in percent, MEV commission in basis points (`null`: no tips). |
| `year10`, `year30`, `year90` | Percent a year at the pace of the last 10, 30 and 90 epochs, for a steady stake. The inflation reward joins the stake by itself and is compounded, tips and fees lie beside the stake and are not. |
| `inflation10` ..., `mev10` ... | The two parts of it, `mev` with the shared fees. |
| `earned10` ... | The same with the effect of stake that came or left, see below: what those who were there have earned. |
| `epochs10` ... | How many epochs were counted. |
| `thousand`, `place_all` | What 1,000 SOL staked at the beginning of epoch 820 are today beside a steady stake (see below), tips and fees included, and the place by it: for validators that were there in every epoch. Over so many epochs luck evens out. `ranked_all` says how many there are, `thousand_median` what the median validator has. |
| `commission_max`, `mev_commission_max`, `raises` | The highest commission (percent) and MEV commission (basis points) of the validator in all these epochs, and how many times the commission went up. |
| `place` | By `year30`, for validators with 10,000 SOL or more, all 30 epochs and a commission below 100 percent; `ranked` says how many there are. |
| `kept`, `brought` | A commission told in SOL, for 1,000 SOL over the last 365 days beside a steady stake: what the validator kept as its commission on the inflation and on the MEV tips, and what the staker had more at the end. `null` when the validator was not there in every one of these epochs. |

`last_year` says which epochs these 365 days are (`first_epoch`, `last_epoch`, `days`) and what the median validator with 10,000 SOL or more and a commission below 100 percent kept and brought (`kept_median`, `brought_median`), and what those brought that kept nothing (`brought_median_without_commission`).

`network` holds the median, the best tenth and the average by stake for each of the three windows, and how long their epochs were on average (`epoch_seconds`). `yields/network.json` has the same for every single epoch.

`yields/by-validator/<vote_pubkey>.json`: `inflation`, `mev` and `fees`, one number per epoch from `first_epoch` to `last_epoch`, in parts per billion of the stake (150,000 = 0.015 percent), `null` where nothing is known; `stake` in SOL; `commission` and `mev_commission` as `[[epoch, value], ...]`, the first value and every change. `now` is the line of this validator in `yields/latest.json` with the network next to it (`median10`, `median30`, `median90`, `best_tenth30`, `thousand_median`, `ranked`, `ranked_all`), so a page about one validator reads one small file; `null` when it has no stake any more. What 1,000 SOL have become since an epoch: 1,000 times the product of all (1 + `inflation` / 1,000,000,000), plus the tips and fees of each epoch.

How it is measured, and what it was compared with:

- Inflation: stake, commission, vote credits and rewards of every validator stand on the chain, in the accounts of Jito's open validator history program. Since Alpenglow (epoch 1065) the reward of the validator is divided by its stake; before that its vote credits are multiplied by what one credit earned in that epoch, which is measured on stake that nobody had touched. Since epoch 990 the commission of two epochs before counts. In 119,117 cases, one validator in one epoch each, our own snapshots show how much untouched stake grew: in 98 percent of them the two agree to 0.001 percent, and most of the rest is stake that only looked untouched.
- MEV: the tips of the validator from Jito's public API. On 60 stake accounts the part that arrived is the one worked out here, to four digits.
- Fees: what the validator handed over to its stakers, from the same accounts on the chain, compared in the same way.

Alpenglow counts the reward of an epoch by the stake of the epoch before, and shares it among the stake of now. When half of the stake of a validator leaves, those who stay earn twice as much, once; when its stake doubles, everyone earns half. The files of the validators and `earned` have what really arrived. `year`, `thousand` and the places take this effect out, because it says nothing about the validator: each reward is divided by the stake it was counted by.

### Pool tokens

`yields/pools.json` has the same for those who hold the token of a pool. The price of a token is the SOL of the pool divided by its tokens, and both stand in the pool's own account on the chain (Marinade's program keeps the price itself). It grows with every reward, after the fee of the pool. `median30` and `thousand_median` at the top are the numbers of the median validator, to compare with.

| Field | Meaning |
| --- | --- |
| `group`, `symbol`, `name`, `mint`, `pool` | The group in the registry, the token and the account of the pool. |
| `sol`, `price`, `epoch` | SOL in the pool, SOL for one token, and the epoch of this price. |
| `year30`, `year90` | Percent a year at the pace of the last 30 and 90 epochs, compounded. `null` when the price is not known for long enough, or when it jumped in this time. |
| `thousand` | What 1,000 SOL put in in epoch 820 are today, before a fee for leaving. Comparable with `thousand` of the validators: both hold the rewards of the same epochs. |
| `place`, `place_all` | By `year30` and by `thousand`, for pools with 10,000 SOL or more; `ranked` and `ranked_all` say how many there are. |
| `jumps` | `[[from, to, percent], ...]`: steps far above what staking can bring, for example when somebody gives SOL to a pool. A gain for its holders, but no rate; a pool with one has no `place_all`. |
| `note` | Why there is no yearly rate, in a sentence, when the price moved in a way that staking does not explain. |
| `fee` | The part of the rewards that the pool keeps, in percent. |
| `stake_deposit_fee`, `stake_withdraw_fee`, `sol_deposit_fee`, `sol_withdraw_fee` | What the pool takes when stake or SOL comes and leaves, in percent. Not given for Marinade. |
| `prices` | `[[epoch, price], ...]`, every epoch since 1125 and single epochs before, from 820 on. |

The prices before that come from deposits and withdrawals of those epochs, SOL against tokens. [`pool-prices/past.csv`](pool-prices/past.csv) names the transaction of every single one. Between two known epochs a price is taken to have grown evenly. On an exchange a token can cost more or less than the pool gives for it.

## The year

`year/2026.json` is the year of the whole network, `year/2026/<vote_pubkey>.json` the year of one validator. It is a chain of whole epochs: it opens with the end of the epoch in which 1 January 2026 began (903) and closes with the end of the epoch that runs at the next New Year (1130). Until that one is over `whole` is false, and the numbers go on with every epoch whose rewards are known.

| Field | Meaning |
| --- | --- |
| `earned`, `earned_mev` | SOL that the stakers of the validator earned in the year after its commission, and the MEV and shared fees in it. Measured as in [Yields](#yields). |
| `thousand`, `place`, `of`, `median_thousand` | What 1,000 SOL of 1 January are now beside a steady stake, as in [Yields](#yields); the place by it among the validators that were there in every epoch with 1,000 SOL or more on average; the median of them. |
| `stake_first`, `stake`, `stake_high`, `stake_average` | Active stake in lamports: when the year opened, now, the most (`[epoch, lamports]`), on average. |
| `givers`, `joined` | The pools, programs and known holders that stake 100 SOL or more with it now, the largest first, and those of them that came in the year: `[[group, epoch], ...]`. The programs of one owner count as one. |
| `commission_max`, `mev_commission_max` | The highest commission of the year in percent, the highest MEV commission in hundredths of a percent. |
| `with_stake`, `measured`, `epochs`, `began` | Epochs with stake, epochs whose rewards are known, epochs of the year so far, and the first epoch of a validator that is new in the year (else `false`). |
| `signs` | What the year was special for: `best` (place 1 to 3), `zero` (0% and 0% MEV commission in every epoch), `tenth` (among the best ten percent for stakers), `double` (twice the stake or more), `magnet` (three or more new pools and programs), `new`, `every` (rewards in every epoch). |

`year/2026.json` adds it up: `earned` is what reached the stakers, `kept` what stayed with the validators as their commission on inflation, both together what stake brought in the year. `kept_full` is the part of `kept` with the `full_commission` validators that take 100%, mostly large holders and exchanges that stake their own SOL. Then `validators`, `active_validators`, how many have each of the `signs`, what every group of the registry staked when the year opened and now (`stakers`, columns in `stakers_fields`), and a line for every validator (`rows`, columns in `fields`).

`pools` has a line for every pool with a token, columns in `pools_fields`:

| Field | Meaning |
| --- | --- |
| `earned` | SOL that the holders of the token earned in the year: how the price grew in every epoch, times the stake. `null` when the known prices do not cover the year, or when most of the stake under this name has no token (Marinade's native stake). |
| `thousand`, `place` | What 1,000 SOL of 1 January in this token are now, by the price in the account of the pool; the place by it among the `pools_ranked` pools with 10,000 SOL or more on 1 January and on average. `null` for a pool that is younger, and when the price made a step that is no reward of staking. |
| `stake_first`, `stake`, `validators_first`, `validators` | Stake in lamports and the validators it funds with 100 SOL or more, when the year opened and now. |
| `joined`, `ever` | Validators that it funds now and did not when the year opened; all that it funded at any time in the year. |
| `began`, `signs` | The first epoch of a pool that is new in the year (else `false`); `best`, `tenth`, `double` and `new` as above, `wide` for a pool that funds 100 validators or more. |

`cards/2026/<vote_pubkey>.jpg` is the year of a validator as a picture, 1200 x 630: its stake from January to December with a flag where a pool came. `cards/2026/<GROUP>.jpg` is the year of a pool, `cards/2026/network.jpg` that of all of Solana, and `cards/2026/index.json` names all that are there. They are free to use under the license of the data.

## Wallets

`wallets/` answers two questions: with which validators does this wallet stake, and how many wallets stake with this validator? Once per epoch it is made of all stake accounts of the network. A wallet is whoever can take the stake back (the withdraw authority): a person, a company, or the key of a pool or a program, which counts as one.

**No file holds the address of a wallet.** A wallet is found by the SHA-256 of its address, written as hex: the first three characters name the file, the next sixteen are the key in it. The address can stay where it was typed. Whoever serves the file learns three characters of a hash, and about a hundred wallets share them.

```js
const text = new TextEncoder().encode(address);
const hash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', text))].map((b) => b.toString(16).padStart(2, '0')).join('');
const base = 'https://data.stakemap.info/v1/mainnet-beta/wallets/';
const file = await (await fetch(`${base}${hash.slice(0, 3)}.json`)).json();
const { votes } = await (await fetch(base + file.votes_file)).json();
const stakes = (file.wallets[hash.slice(3, 19)] ?? []).map(([i, active, coming = 0, leaving = 0, locked = 0]) => ({ vote: votes[i], active, coming, leaving, locked }));
```

| Field | Meaning |
| --- | --- |
| `wallets` | Key of a wallet -> its rows, the largest first: the place of the validator in `votes`, then lamports: active, coming with the next epoch, leaving with the next epoch (still counted in active), locked until a date. Zeros at the end of a row are left out. |
| `idle` | Key of a wallet -> `[lamports, accounts, never_lamports, locked_lamports]`: SOL in its stake accounts that is with no validator and earns nothing, how much of it was never given to one, and how much is under a lockup. Zeros at the end are left out. |
| `votes_file` | The list of validators that belongs to this file, the same for all 4,096 of them. |
| `epoch`, `ts` | The epoch and the time of the reading. |

Less than 0.01 SOL is left out.

`wallets/validators.json` has a line for every validator, named by `fields`: `wallets`, `wallets_from_1_sol`, `largest_lamports` (the stake of the largest wallet) and `wallets_epoch_before`. `wallets/index.json` has the whole network, `now` and epoch by epoch in `epochs`: `wallets`, `lamports`, `sizes` as `[[SOL, wallets with that much or more, their lamports], ...]`, and `idle`, what is with no validator and earns nothing: `lamports`, `accounts` and `wallets` in all, `never` with the `lamports` and `accounts` that were never given to a validator, `locked` with those under a lockup, `large` as `[[SOL, accounts with that much or more, their lamports], ...]`, and `sizes` as above, up to a million SOL. `app/live.json` has the same `idle`, without `sizes`, about every 5 minutes.

## Alerts

Every validator with stake has a feed. Put its address into Slack (`/feed subscribe`), a Discord or Telegram bot for feeds, a service that sends feeds by e-mail, or any feed reader, and the alerts come by themselves. No account, no key, and nobody learns who reads it:

`https://data.stakemap.info/v1/mainnet-beta/alerts/<vote_pubkey>.xml`

`<vote_pubkey>.json` holds the same for programs: `alerts`, newest first, each with

| Field | Meaning |
| --- | --- |
| `id` | Stays the same for the life of an alert. |
| `kind` | `move` (stake of a pool, program or known holder comes or goes, or its lockup has ended and it can go from now on), `unlock` (the lockup of 1,000 SOL or more and of a hundredth of its stake ends within ten days: from that day on the owner can take it back, and the text says what became of such stake before), `version` (the Foundation asks for a newer client on mainnet, the testnet node puts the stake at risk, a rule that is announced would not be met, or one that counts now was not met in the last epoch), `seat` (a seat in the pool of Jito, by the numbers of now, and what would be enough to keep it or to get it back; when the pool has selected, an entry of its own says who lost a seat or got one), `auction` (the newest auction of Marinade gave the validator more or less than it has, and the stake follows step by step), `terms` (the validator takes another commission or MEV commission than before, for those who stake with it), `begin` (the first entry of a feed). |
| `level` | `good`, `bad`, `warning`, `info`. |
| `open` | `true` while it is on its way or still a risk. A warning that is over is closed under the same `id` and says so. |
| `title`, `text` | Ready to show. |
| `group`, `epoch`, `lamports` | The registry group, the epoch from which the stake counts or stops to count, or from which the rule holds, and the stake it is about. |
| `published`, `updated` | UTC. |

A move is told in the epoch in which it is ordered, so up to a day before the stake counts or stops to count; when the epoch is over the same alert says what happened and, where the program tells it, why. Told are moves of 1,000 SOL or more that are at least a tenth of what the staker has with the validator, the whole stake of a staker from 100 SOL, and stake without a name from 10,000 SOL. A minimum version is told as soon as the program has announced it, up to three epochs ahead, and once more on the last day; so is a [rule that is announced](#rules-that-are-announced).

`alerts/index.json` lists the validators with an open warning: `warnings`, vote account -> titles.

## Epoch by epoch

What moved in the stake of Solana, told after every epoch. A story tells what was ordered in its epoch; stake counts, or stops to count, from the next epoch on. Follow it with any feed reader or bot: `https://data.stakemap.info/v1/mainnet-beta/digest/epochs.xml` (Atom), one entry per epoch, a few hours after its end.

`digest/<epoch>.json` is one finished epoch, `digest/latest.json` the newest of them, `digest/week.json` the last seven days together, and `digest/index.json` lists all epochs that have a story with their titles. The stories begin with epoch 1116 (December 2026).

| Field | Meaning |
| --- | --- |
| `title`, `text` | A headline and a list of sentences, ready to show or to quote with the source. |
| `epoch`, `ended` | The epoch and its end. The week has `epoch_from`, `epoch_to`, `began` and `ended`. |
| `network` | `active` stake of the epoch in lamports, `next` = what counts from the next epoch on and `change` between the two, `validators` with stake in the epoch, the vote accounts that got their first stake (`came`) or have none any more after it (`left`) and `validators_change`, and `median_rate`, what a staker of the validator in the middle earned in this epoch, in parts per billion. |
| `groups` | The twelve groups of the registry that changed most: `before` = active in the epoch, `after` = with everything that was ordered in it, `change`, in lamports. `OTHER` is stake whose owner has no public name. |
| `moves` | The 15 largest arrivals and the 15 largest departures: validator, group, `change`, `type` as in [Events](#events), and `why` when the program says it. |
| `reasons` | The same reasons added up: how many validators, how much stake, `came` or `gone`. |
| `auction` | Marinade's stake auction of the epoch: how many of the `eligible` validators won (`winners`), the `price`, the stake it was about (`pool`) and how much of it still has `to_move` from other validators to the winners. |
| `announced` | Rules of the Foundation's program that begin on a coming day, and how many validators would not meet them by the numbers of this epoch, as in [Rules that are announced](#rules-that-are-announced). |
| `selection` | In the five epochs before a selection of Jito's pool: its `epoch`, the `seats`, what one is worth (`share`), how many validators are `seated`, and by the numbers of this epoch how many of them `lose` their seat and how many new ones `get` one. Otherwise `null`. |
| `selected` | For the epoch in which Jito's pool has selected its validators: the `seats`, how many validators `kept` theirs, `lost` it or got a `new` one. Otherwise `null`. |

For the week `before` is the stake in its first epoch, and `after` holds the orders of its last one. Names of validators come from the chain and are written by the validators themselves.

## How a validator gets stake

`programs/offers.json` turns the records of the last epoch around: not what one validator got, but what every program gives and for what. Each program has

- `asks`: the limits every validator has to meet (`label`, `limit`, `rule` min or max, `unit`); `asks_from` has the ones that are announced and count only `from` a coming day,
- `slots`: where the program counts seats, how many there are and how many are `taken`; `next` when their number changes at a coming selection,
- `offers`: one entry per part of the target, with its `total`, the number of `validators` that get it, and a `kind`.

| `kind` | Meaning |
| --- | --- |
| `rate` | `rate` SOL for every SOL of `input`, at most `cap`. `basis` is the sum of the inputs that share the total, and `null` when a rule fixes the rate. |
| `equal` | `each` for everybody inside. `entry` is the smallest `input` that is inside. |
| `steps` | A multiple of `each`, up to `high`. |
| `range` | From `low` to `high`. For the auction of Marinade with its `price`, the `bids` that reached it with 0% and with 5% commission, and the `bond`: the smallest one, and SOL of it per 1,000 SOL of new stake. |

`how` says the same in one or two sentences with the numbers of the epoch. At epoch 1125, for example, every SOL of direct stake in JPool brought 1.9 SOL more from the pool, and the 100 validators with the most directed stake at The Vault got 4,315 SOL each, the smallest of them with 116 SOL directed to it. Amounts are in lamports.

`income`, next to `programs`, is the other side of it: what `per` (1,000) SOL of stake bring in an epoch on average over the network, in SOL. `inflation` and `mev` go to the stakers, less the commission of the validator; `block` is what the blocks bring, and that is the validator's own. So the stake of any program can be turned into what it is worth to a validator with a commission of its own.

`programs/<key>/parts.json` tells the other half of it, how the shares of a program changed. At The Vault, for example, elite performance went from 48 validators in epoch 1109 to 7 in epoch 1110, when the pool began to give it only to validators that build their own blocks, and the same 540,000 SOL are now shared by 6.

### Stake within reach

`programs/reach.json` answers the question that comes next: what could a validator do to get more stake, and how much would it be. Every program is asked on its own, with its own rules, the numbers of its last plan, auction or selection, and everybody else as they are. The same entries stand as `reach` in `programs/by-validator/<vote_pubkey>.json`, the largest amount first.

| Program | What is looked for |
| --- | --- |
| `jito` | The smallest change that is enough for a seat, in this order: nothing at all, BAM, a lower MEV commission, a lower inflation commission. `from_epoch` is the first selection where it is enough, `place` the place it would have there. |
| `marinade` | The bond and the bid that would have been enough in the last auction, the stake they would have won and their `cost` in SOL per epoch. |
| `sfdp` | For a member of the program: its client version, its testnet node, its hosting company, its blocks, its commission. The amount follows from the formula of the program and the stake of others. |
| `jpool` | The bond that covers everything the pool would stake with the validator, since the pool plans no more than the bond covers. |
| `vault` | For an approved validator: as much directed stake as the smallest of the hundred leaders has. |
| `shinobi` | A commission inside the limit, where the score is good for a seat. |

One entry: `program`, `name`, `group`, `epoch` (of the numbers), `lamports` (what the program would stake), `needs` (every change with `key`, `label`, the `value` of now, `limit`, `rule`, `unit`; an empty list means that it comes by itself), `text` (the same in sentences), `matched` where the Foundation would match it with stake of its own, since it matches a part of what others give, and `keeps` where a validator holds a part of it today and is about to lose it: that part would stay, only the rest is new. `brings` is what this stake would be worth to the validator itself in an epoch, in SOL, with what the Foundation adds: `blocks` on average and `commission`, its own part of inflation and MEV. Where the stake costs something (`cost`, the auction of Marinade), `net` is what is left, and it can be below zero: at the prices of epoch 1126 the auction left something over for 152 of 473 validators, for the others the stake would have cost more than it brought. What a validator cannot change, an exclusion list or a score, is not in the file. The amounts of two programs add up for one validator, the amounts of many validators do not: they share the same seats and the same auction.

At epoch 1125 there was something within reach for 550 validators. 84 of them needed nothing but BAM for a seat in Jito's pool, worth about 26,954 SOL. The part about Jito can be measured on the past: for the selection of epoch 1120, counted ten epochs before it, BAM was all that 96 validators were missing. Four of them connected in time, and all four got their seat, not more than one place away from the place counted for them.

## Data quality guarantees

A snapshot is published only if it passes all pipeline guards: at least 95 percent of validators processed, epoch consistent across the whole run, and total active stake not dropping more than 2 percent against the last published snapshot (which, within an epoch, would only mean missing validators, not market movement). Since checker 6.4 every stake account of the cluster is read in one pass and each validator is reconciled with the `activatedStake` the cluster itself reports. A validator that does not reconcile is read again individually instead of being skipped or published unverified. In short: what is published is complete or it is not published.

## Examples

Latest total active stake in SOL:

```
curl -sL https://data.stakemap.info/v1/mainnet-beta/live.json \
  | jq '[.validators[].totals.total_active_lamports] | add / 1e9'
```

Freshness check:

```
curl -sL https://data.stakemap.info/v1/mainnet-beta/status.json \
  | jq '{age_s: (now - (.last_success_utc | fromdateiso8601)), expected: .expected_interval_seconds, fails: .consecutive_failures}'
```

One validator by identity:

```
curl -sL https://data.stakemap.info/v1/mainnet-beta/live.json \
  | jq '.validators[] | select(.info.identity_pubkey == "IDENTITY_PUBKEY")'
```

Commission, MEV commission and client version of every validator (snapshots since epoch 1042):

```
curl -sL https://data.stakemap.info/v1/mainnet-beta/live.json \
  | jq -r '.validators[] | select(.meta != null) | [.info.name, .meta.commission, (.meta.jito.mev_commission_bps // "n/a"), .meta.version] | @tsv'
```

Stake from one pool on one validator, epoch by epoch (lamports):

```
curl -sL https://data.stakemap.info/v1/mainnet-beta/validators/VOTE_PUBKEY.json \
  | jq -r '.epochs[] | [.epoch, .stake_rank, (.groups.JITO_POOL[0] // 0)] | @tsv'
```

Find a validator by any name it ever had:

```
curl -sL https://data.stakemap.info/v1/mainnet-beta/validators/index.json \
  | jq '.validators[] | select((.name // "") + (.aliases | join(" ")) | test("cryptovik"; "i"))'
```

Every archived snapshot of one epoch (canonical origin):

```
curl -sL https://api.github.com/repos/stakemap-sol/Solana-Stake-Pools-Research/contents/stakepool-data/mainnet-beta/1019 \
  | jq -r '.[].download_url'
```

## Fair use

No API key is required and there are no hard limits today; help us keep it that way. Epoch files are immutable, fetch each once and cache it forever. Polling `live.json` more often than once a minute or `status.json` more often than every 30 seconds buys you nothing because of the cache headers. We reserve the right to introduce limits if usage patterns force it. If you plan sustained heavy usage, say hi first: hello@stakemap.info or [@stakemap_sol](https://x.com/stakemap_sol).
