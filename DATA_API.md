# StakeMap Data API

Free, public, no-auth JSON data behind [StakeMap](https://stakemap.info/), built and run by [CryptoVik](https://cryptovik.info/).
Stake distribution of the Solana mainnet validator set across stake pools, delegation programs, CEXes and other stakeholder groups, collected continuously since epoch 820 (July 2025).

If you build something with this data, please attribute **StakeMap by CryptoVik**. See [Attribution](#attribution) for ready-made lines.

## Attribution

The data is licensed under CC BY 4.0: free for any use, commercial included, as long as you attribute the source. A visible link is enough, no logo required:

- Text: `Data: StakeMap by CryptoVik - https://stakemap.info/`
- HTML: `<a href="https://stakemap.info/">Data: StakeMap by CryptoVik</a>`
- Research or media: `Data: StakeMap by CryptoVik, as of epoch N` with a link to https://stakemap.info/ or to this repository.

## Base URLs

| Origin | Purpose |
| --- | --- |
| `https://data.stakemap.info/v1/` | Fast CDN mirror. Live data and the whole archive. CORS enabled (GET/HEAD from any origin). |
| `https://raw.githubusercontent.com/stakemap-sol/Solana-Stake-Pools-Research/main/stakepool-data/` | Canonical archive in git. Same epoch files, full history, diffable. |

Earlier addresses keep working. `https://data.cryptovik.info/v1/` serves the same files as `data.stakemap.info`, and the raw path under the previous owner of this repository (`SOFZP`) still resolves. In `manifest.json` the snapshot URLs of epochs archived before the repository moved in October 2026 carry that earlier owner. New integrations should use the addresses in the table.

The `/v1/` prefix is a compatibility contract: fields may be added, but existing fields and paths will not change or disappear. A breaking change would ship as `/v2/` while `/v1/` keeps serving.

## Endpoints

| Path (after `https://data.stakemap.info/`) | Refreshed | Cache-Control | Contents |
| --- | --- | --- | --- |
| `v1/mainnet-beta/live.json` | continuously during the epoch, after every published run | `max-age=60` | The latest full snapshot (same schema as archived snapshots). |
| `v1/mainnet-beta/status.json` | after every pipeline run attempt | `max-age=30` | Pipeline health. Drive your own staleness checks from it. |
| `v1/mainnet-beta/manifest.json` | after every archived snapshot | `max-age=60` | Index: latest snapshot URL, live/status URLs, one snapshot URL per past epoch. |
| `v1/mainnet-beta/aggregated-history.json` | once per epoch | `max-age=300` | Compact epoch-by-epoch history used by the StakeMap charts. |
| `v1/mainnet-beta/<epoch>/<file>.json` | never (immutable) | `max-age=31536000, immutable` | Archived snapshots, several per epoch. Cache them forever. |
| `v1/mainnet-beta/validators/index.json` | once per epoch | `max-age=300` | Every validator seen since epoch 820, active or gone: vote and identity keys, current and former names, first and last epoch, latest active stake and stake rank. |
| `v1/mainnet-beta/validators/<vote_pubkey>.json` | once per epoch | `max-age=300` | One validator's history: an entry per finalized epoch with total stake, stake by registry group, stake rank and (since epoch 1042) commission, client version, delinquency and Jito fields. See [Per-validator history](#per-validator-history). |
| `v1/registry/stakepools_list.csv` | with every archived snapshot (content changes only when the registry changes) | `max-age=60` | The curated registry of pools, programs and stakeholder groups the pipeline classifies against. |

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
| `pool_definitions` | The registry rows used for classification: `short_name`, `long_name`, `group`, `category`, `type`, `public_key`, `description`, `url`, `image`. |
| `validators` | One entry per validator, see below. |

Each `validators[]` entry:

| Key | Contents |
| --- | --- |
| `info` | `identity_pubkey`, `vote_pubkey`, `name`, `details`, `website`, `icon_url`. |
| `totals` | `total_active_lamports`, `total_activating_lamports`, `total_deactivating_lamports`, `total_stake_accounts`. |
| `aggregations.by_group` | Stake grouped by registry group: `name`, `active_lamports`, `activating_lamports`, `deactivating_lamports`, `count`, `percent`, `authority_keys`. |
| `aggregations.by_pool`, `aggregations.by_category` | Same idea at pool and category granularity. |
| `other_stake_account_keys` | Stake authorities that did not match any registry entry. |
| `meta` | Validator metadata as of the snapshot (since checker 6.0, epoch 1042, 25 September 2026; absent in older snapshots): `commission` (inflation commission, percent, may be fractional), `commission_bps` (the same in basis points, since 6.1), `block_revenue_commission_bps` (vote account v4, null until set), `client` (since 6.2: the raw `clientId` string exactly as `solana validators` reports it, e.g. `Agave`, `AgaveBam`, `Firedancer`; null when the CLI gives none), `version` (client version string, may be `unknown`), `validator_age`, `validator_age_epoch`, `validator_age_source`, `validator_age_is_min` (since 6.2/6.3: the age of the VOTE ACCOUNT in epochs with the definition of Jito's ValidatorHistory program - the number of epochs with non-zero vote credits, the Steward's tier-3 input. The value is computed by this dataset's history builder once per epoch: Jito's record is the base and is extended with this dataset's finalized epochs after Jito's last update epoch (`validator_age_source` = `jito`); when Jito has no record for the vote account the age is counted from this dataset alone (`validator_age_source` = `own`: epochs with non-zero credits since epoch 1042, active-set presence with stake before that), and `validator_age_is_min` is true when the vote account predates this dataset (the age is then "at least N"). `validator_age_epoch` is the last FINALIZED epoch counted; the current epoch is not in it - add one when `epoch_credits` of this snapshot is above zero. A validator absent from every finalized epoch (new in the current epoch) has `0` / `own`. Jito keeps its history per vote account, so an operator who moved to a new vote account starts from zero and a vote account handed to a new operator keeps its history: it is the age of the vote account, not of the person or company behind it. null only when the builder's registry is missing. NOT the same thing as `first_epoch` in the validators index, which only says since when this dataset tracks the validator), `delinquent` (bool), `credits`, `epoch_credits`, `skip_rate` (percent or null when the validator had no leader slots yet), `last_vote`, `root_slot`, `cli_activated_stake_lamports` (the stake figure reported by the cluster, a cross-check for `totals.total_active_lamports`), and `jito` - an object or `null` when the validator is unknown to the Jito network or the Jito API was unavailable for the run: `mev_commission_bps` (null while a Jito validator has produced no block yet in the epoch: the tip distribution account for the epoch is created at its first leader slot), `priority_fee_commission_bps`, `running_jito`, `running_bam`, `bam_connection_rate`, `directed_stake_target`, `directed_stake_lamports`. |

All amounts are lamports (integers, 1 SOL = 1e9 lamports). Commissions in `meta` are percent (`commission`) or basis points (`mev_commission_bps`, `priority_fee_commission_bps`: 10000 = 100 percent). Within one epoch a validator's active stake is constant, so any two snapshots of the same epoch agree on `active_lamports` for every validator they both cover.

## Per-validator history

`v1/mainnet-beta/validators/<vote_pubkey>.json` is rebuilt once per epoch from the finalized snapshot of that epoch (the same snapshot the aggregated history uses), so the current epoch is not in it yet: take the current state from `live.json`. Stake is keyed by the CURRENT registry group, also for old epochs (retroactive regrouping: when a pool is renamed in the registry, the whole history follows).

| Key | Contents |
| --- | --- |
| `vote`, `identity`, `name`, `aliases` | Keys and the current name; `aliases` lists former names, `name_changes` and `identity_changes` say from which epoch each value applied. |
| `validator_age`, `validator_age_epoch`, `validator_age_source`, `validator_age_is_min` | Age of the vote account in epochs with Jito's definition (epochs with non-zero vote credits, counted per vote account: a new vote account starts at zero even for a long-running operator), computed through the last finalized epoch (`validator_age_epoch`): Jito's record extended with this dataset's epochs (`jito`), or this dataset alone when Jito has no record (`own`; `validator_age_is_min` true = the account predates the dataset, age is at least N). `jito_validator_age` / `jito_validator_age_epoch` keep Jito's raw values for audits. Not to be confused with `first_epoch`, which is when this dataset started tracking the validator (820 at the earliest). |
| `first_epoch`, `last_epoch`, `epochs_count` | Coverage. A validator whose `last_epoch` is behind the index `last_epoch` has left the active set. |
| `epochs[]` | Ascending. Each entry: `epoch`, `ts` (snapshot time), `active`, `activating`, `deactivating` (lamports), `accounts` (stake accounts), `stake_rank` (1 = largest active stake in that epoch), `groups` (registry group -> `[active, activating, deactivating]` lamports; `OTHER` = stake that matched no registry entry), `meta` (compact: `commission`, `commission_bps`, `client` (since epoch 1043), `credits` (vote credits earned in the epoch, since epoch 1044), `mev_bps`, `pf_bps`, `version`, `delinquent`, `jito`, `bam`; null before epoch 1042). |

`validators/index.json` lists all validators with `vote`, `identity`, `name`, `aliases`, `first_epoch`, `last_epoch`, `epochs`, `active_lamports`, `stake_rank`, `groups` (count), `validator_age`, `validator_age_epoch`, `validator_age_source` and `validator_age_is_min` as of each validator's last epoch, sorted by last epoch then stake; `active_validators_count` counts the ones present in the latest epoch.

## Corrections of past epochs

Sometimes a program or a pool is found late: its stake has stood inside another row, or in `OTHER`, in every snapshot before. When its past amounts can be worked out exactly from the chain, they are published in [`history-corrections/`](history-corrections/), one file per registry row, and `aggregated-history.json` and the per-validator files are built with them.

The snapshots themselves are never changed: a snapshot shows what was known in its epoch, the history shows what is known now.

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
