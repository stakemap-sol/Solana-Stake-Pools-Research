![Solana Stake Pools Research 2026: streams run down from the mountains into lakes of different colours, as stake runs into pools](solana-stake-pools-banner.png)

# 🔥 Solana Stake Pools Research (2025-2026)

This repository provides a structured and technical overview of major Solana stake pools and delegation programs as of December 2026. It is also the open dataset behind **[StakeMap](https://stakemap.info/)**, which shows whose stake is where on Solana, and it links to **live tools** that help validators check their eligibility and performance across these pools.

The detailed notes below cover pools that have a formal, published path for validators to join. The underlying registry tracks 100+ entries in total - CEX pools, the SOL that exchanges such as Coinbase, Kraken and Upbit stake themselves, what people stake through apps such as Ledger and Solflare, the funds of Bitwise, Fidelity and Grayscale, DEX and DeFi pools, locked stakes, Foundation wallets and more - and all of them are visible on StakeMap.

The research is intended for validator operators, contributors, and tooling developers who want to understand delegation criteria, performance benchmarks, and integration points with each pool.

Built and run by [CryptoVik](https://cryptovik.info/), an independent Solana validator. Rules checked on December 24, stake numbers on December 27, 2026 (epoch 1126).

---

## 🚀 StakeMap & Live Tools

These are the primary tools developed from this research, now available for public use.

* ### 🗺️ **[StakeMap](https://stakemap.info/)**
    The main result of this project. StakeMap shows whose stake is where on Solana: a live, network-wide view of stake flows with per-pool, per-validator and per-epoch history since epoch 820 (July 2025). Live data is refreshed continuously throughout the epoch, and complete snapshots are archived several times per epoch and at every epoch boundary. Every pool section below links straight to its live page. Until October 2026 StakeMap was known as the CryptoVik StakePools Dashboard, and its old links redirect to the new address.

* ### ⚙️ **[Validator Stake Pools Checker (CLI)](https://github.com/SOFZP/Solana-Stake-Pools-Checker)**
    A command-line script to check a specific validator's Stake Set for various stake pools. Ideal for automated checks and integrations, with support for JSON output. The data pipeline behind StakeMap grew out of this script.

---

## 📚 Table of Contents

- [StakeMap & Live Tools](#-stakemap--live-tools)
- [Program Status at a Glance](#-program-status-at-a-glance)
- [What Changed Since August 2026](#-what-changed-since-august-2026)
- [Data & Resources](#️-data--resources)
- [Notes on Stake Pools](#-notes-on-stake-pools)
  - <picture><img src="imgs/guide/jito.png" height="20" align="absmiddle" alt=""></picture> [1. Jito Stake Pool](#-jito-stake-pool)
  - <picture><img src="imgs/guide/shinobi.png" height="20" align="absmiddle" alt=""></picture> [2. Shinobi Frontier Pool (ex-Performance Pool)](#-shinobi-frontier-pool-ex-performance-pool)
  - <picture><img src="imgs/guide/jpool.png" height="20" align="absmiddle" alt=""></picture> [3. JPool Delegation Program](#-jpool-delegation-program)
  - <picture><img src="imgs/guide/vault.png" height="20" align="absmiddle" alt=""></picture> [4. Vault Stake Pool](#-vault-stake-pool)
  - <picture><img src="imgs/guide/blazestake.png" height="20" align="absmiddle" alt=""></picture> [5. Blazestake](#-blazestake)
  - <picture><img src="imgs/guide/phase.png" height="20" align="absmiddle" alt=""></picture> [6. Phase Delegation (ex-AeroPool)](#-phase-delegation-ex-aeropool)
  - <picture><img src="imgs/guide/dynosol.png" height="20" align="absmiddle" alt=""></picture> [7. DynoSOL](#-dynosol)
  - <picture><img src="imgs/guide/jagpool.png" height="20" align="absmiddle" alt=""></picture> [8. Jagpool](#-jagpool)
  - <picture><img src="imgs/guide/definity.png" height="20" align="absmiddle" alt=""></picture> [9. Definity Staked SOL](#-definity-staked-sol)
  - <picture><img src="imgs/guide/marinade.png" height="20" align="absmiddle" alt=""></picture> [10. Marinade (PSR)](#-marinade-psr-program)
  - <picture><img src="imgs/guide/marinade-select.png" height="20" align="absmiddle" alt=""></picture> [11. Marinade Select](#-marinade-select)
  - <picture><img src="imgs/guide/sol-strategies.png" height="20" align="absmiddle" alt=""></picture> [12. SOL Strategies (STKESOL)](#-sol-strategies-stkesol)
  - <picture><img src="imgs/guide/starpool.png" height="20" align="absmiddle" alt=""></picture> [13. StarPool](#-starpool)
  - <picture><source media="(prefers-color-scheme: dark)" srcset="imgs/guide/layer33-dark.png"><img src="imgs/guide/layer33.png" height="20" align="absmiddle" alt=""></picture> [14. Layer33 (IndieSOL)](#-layer33-indiesol)
  - <picture><img src="imgs/guide/firedancer.png" height="20" align="absmiddle" alt=""></picture> [15. Firedancer Delegation Program](#-firedancer-delegation-program)
- [Dormant and Wound-Down Programs](#-dormant-and-wound-down-programs)
  - <picture><source media="(prefers-color-scheme: dark)" srcset="imgs/guide/doublezero-dark.png"><img src="imgs/guide/doublezero.png" height="20" align="absmiddle" alt=""></picture> [DoubleZero Delegation Program](#-doublezero-delegation-program)
  - <picture><img src="imgs/guide/edgevana.png" height="20" align="absmiddle" alt=""></picture> [Edgevana Liquid Staking](#-edgevana-liquid-staking)
  - <picture><img src="imgs/guide/sharkpool.png" height="20" align="absmiddle" alt=""></picture> [SharkPool](#-sharkpool)
- [My Other Validator Scripts](#️-my-other-validator-scripts)
- [Further Reading & Resources](#-further-reading--resources)
- [Disclaimer](#️-disclaimer)
- [License, Usage & Attribution](#-license-usage--attribution)

---

## 🚦 Program Status at a Glance

Statuses reflect what is actually observable on-chain (see the StakeMap links) as of December 27, 2026 (epoch 1126), not just what the docs promise.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Pool | Type | Status | Entry gate | Live data |
|---|---|---|---|---|---|
| <picture><img src="imgs/guide/jito.png" height="20" align="absmiddle" alt=""></picture> | [Jito](#-jito-stake-pool) | Performance | Active | Mandatory BAM, 4-tier ranking | [StakeMap](https://stakemap.info/?pool=JITO_POOL) |
| <picture><img src="imgs/guide/shinobi.png" height="20" align="absmiddle" alt=""></picture> | [Shinobi](#-shinobi-frontier-pool-ex-performance-pool) | Decentralization | Active, new strategy | Measured distance from other stake | [StakeMap](https://stakemap.info/?pool=SHINOBI_POOL) |
| <picture><img src="imgs/guide/jpool.png" height="20" align="absmiddle" alt=""></picture> | [JPool](#-jpool-delegation-program) | Community | Active | Bond + 3 cohorts (DS / CG / PF) | [StakeMap](https://stakemap.info/?pool=JPOOL_POOL) |
| <picture><img src="imgs/guide/vault.png" height="20" align="absmiddle" alt=""></picture> | [The Vault](#-vault-stake-pool) | Community | Active | Validator Board approval | [StakeMap](https://stakemap.info/?pool=VAULT_POOL) |
| <picture><img src="imgs/guide/blazestake.png" height="20" align="absmiddle" alt=""></picture> | [Blazestake](#-blazestake) | Community | Active | Verified Validators program | [StakeMap](https://stakemap.info/?pool=BLAZESTAKE) |
| <picture><img src="imgs/guide/phase.png" height="20" align="absmiddle" alt=""></picture> | [Phase](#-phase-delegation-ex-aeropool) | Community | Active | IPS score, quarterly updates | [StakeMap](https://stakemap.info/?pool=PHASE_POOL) |
| <picture><img src="imgs/guide/dynosol.png" height="20" align="absmiddle" alt=""></picture> | [DynoSOL](#-dynosol) | Community | Active | Application + track record | [StakeMap](https://stakemap.info/?pool=DYNO_POOL) |
| <picture><img src="imgs/guide/jagpool.png" height="20" align="absmiddle" alt=""></picture> | [Jagpool](#-jagpool) | Community | Active | LATAM and APAC regions | [StakeMap](https://stakemap.info/?pool=JAG_POOL) |
| <picture><img src="imgs/guide/definity.png" height="20" align="absmiddle" alt=""></picture> | [Definity](#-definity-staked-sol) | Community | Active | Operator in focus regions, SFDP stake | [StakeMap](https://stakemap.info/?pool=DEFIN_POOL) |
| <picture><img src="imgs/guide/marinade.png" height="20" align="absmiddle" alt=""></picture> | [Marinade (PSR)](#-marinade-psr-program) | Paid (bonds + bids) | Active | Bond + SAM bid | [StakeMap](https://stakemap.info/?pool=MARINADE) |
| <picture><img src="imgs/guide/marinade-select.png" height="20" align="absmiddle" alt=""></picture> | [Marinade Select](#-marinade-select) | Institutional | Active, closed for new stake | KYB + bond + vetting | [StakeMap](https://stakemap.info/?pool=MAR_SELECT) |
| <picture><img src="imgs/guide/sol-strategies.png" height="20" align="absmiddle" alt=""></picture> | [SOL Strategies](#-sol-strategies-stkesol) | Performance | Active | Algorithmic (Wiz Score) | [StakeMap](https://stakemap.info/?pool=STKE_POOL) |
| <picture><img src="imgs/guide/starpool.png" height="20" align="absmiddle" alt=""></picture> | [StarPool](#-starpool) | Community | Active (very small) | Region + size + Jito MEV | [StakeMap](https://stakemap.info/?pool=STAR_POOL) |
| <picture><source media="(prefers-color-scheme: dark)" srcset="imgs/guide/layer33-dark.png"><img src="imgs/guide/layer33.png" height="20" align="absmiddle" alt=""></picture> | [Layer33](#-layer33-indiesol) | Community | Active (very small pool) | Indie coalition membership | [StakeMap](https://stakemap.info/?pool=LAYER33_POOL) |
| <picture><img src="imgs/guide/firedancer.png" height="20" align="absmiddle" alt=""></picture> | [Firedancer](#-firedancer-delegation-program) | Delegation program | Active again since October 2026 | SFDP membership, 50,000+ SOL, Firedancer client | [StakeMap](https://stakemap.info/?pool=FIREDANCER) |
| <picture><source media="(prefers-color-scheme: dark)" srcset="imgs/guide/doublezero-dark.png"><img src="imgs/guide/doublezero.png" height="20" align="absmiddle" alt=""></picture> | [DoubleZero](#-doublezero-delegation-program) | Delegation program | Wound down (Edge rewards continue) | - | [StakeMap](https://stakemap.info/?pool=DOUBLEZERO) |
| <picture><img src="imgs/guide/edgevana.png" height="20" align="absmiddle" alt=""></picture> | [Edgevana](#-edgevana-liquid-staking) | Performance | Dormant | Edgevana hosting | [StakeMap](https://stakemap.info/?pool=EDGEVANA) |
| <picture><img src="imgs/guide/sharkpool.png" height="20" align="absmiddle" alt=""></picture> | [SharkPool](#-sharkpool) | Community | Dormant | U.S. universities | [StakeMap](https://stakemap.info/?pool=SHARK_POOL) |

---

## 🔄 What Changed Since August 2026

The short version of this update. Details and links are in the sections below.

- **All pools**: Alpenglow went live on October 21, 2026, and pools that scored validators by votes had to change their formulas.
- <picture><img src="imgs/guide/shinobi.png" height="20" align="absmiddle" alt=""></picture> **Shinobi** no longer ranks validators by voting performance. It measures how far a validator is from the rest of the stake, and pays for distance. The old set of validators was replaced between epochs 1061 and 1068 (October 19-26).
- <picture><img src="imgs/guide/jito.png" height="20" align="absmiddle" alt=""></picture> **Jito** moved a quarter of its pool to its own validator (JIP-39). The equal share of everyone else fell from about 30,000 SOL at epoch 1070 to about 22,000 SOL at epoch 1126. From epoch 1130 (New Year's Eve) the pool takes 250 validators instead of up to 400 (JIP-43), so the place in the ranking decides again.
- <picture><img src="imgs/guide/vault.png" height="20" align="absmiddle" alt=""></picture> **The Vault**: since December 10 its largest bucket goes only to 0% commission validators that build their own blocks. BAM and Harmonic are not eligible.
- <picture><img src="imgs/guide/jpool.png" height="20" align="absmiddle" alt=""></picture> **JPool** published new Community Good criteria in November: impact proven by evidence, no bonus points. The first round of applications closed on December 15.
- <picture><img src="imgs/guide/solana.png" height="20" align="absmiddle" alt=""></picture> **SFDP**: since November 6 a membership lasts 12 months and has to be renewed by application. Two more rules start on January 4, 2027: metrics have to be reported through the whole epoch, and validators with 25,000 SOL or more need at least 95% voting performance.
- <picture><img src="imgs/guide/solana.png" height="20" align="absmiddle" alt=""></picture> **Solana Foundation** also delegates outside SFDP: in December it gave 1.2M SOL to 45 validators under a separate stake authority.
- <picture><img src="imgs/guide/firedancer.png" height="20" align="absmiddle" alt=""></picture> **Firedancer**: the delegation program is active again. Since October 14 it delegates from a new wallet, and at epoch 1126 it has 883,000 SOL on 22 validators.
- <picture><source media="(prefers-color-scheme: dark)" srcset="imgs/guide/doublezero-dark.png"><img src="imgs/guide/doublezero.png" height="20" align="absmiddle" alt=""></picture> **DoubleZero** wound down its delegation pool at the end of October. Rewards for publishing shreds continue.
- <picture><img src="imgs/guide/jagpool.png" height="20" align="absmiddle" alt=""></picture> **Jagpool** works with two regions, LATAM and APAC. Contributions are declared on its site and signed with the validator identity key.
- <picture><img src="imgs/guide/marinade-select.png" height="20" align="absmiddle" alt=""></picture> **Marinade Select** does not take new stake for now.
- <picture><img src="imgs/guide/edgevana.png" height="20" align="absmiddle" alt=""></picture> **Edgevana** moved to the dormant programs: the pool has been almost empty since July.

---

## 🗃️ Data & Resources

This repository also serves as a source for curated stake pool data.

* **[Stake Pools Registry (CSV)](https://github.com/stakemap-sol/Solana-Stake-Pools-Research/blob/main/stakepools_list.csv)**
    The master registry powering StakeMap and the CLI tool. New stake pools enter it by themselves once per epoch ([how](DATA_API.md#all-stake-pools)). One row per on-chain authority, for stake that only its lockup tells one per family of lockups, and for what people stake [through an app](DATA_API.md#stake-through-an-app) one per validator of the app: ```short_name```, ```type```, ```group```, ```category```, ```public_key```, ```long_name```, ```description```, ```url```, ```image```.

* **[On-Chain Stake Data Archive](https://github.com/stakemap-sol/Solana-Stake-Pools-Research/tree/main/stakepool-data/mainnet-beta)**
    Historical on-chain data showing stake distribution across all validators in the ```mainnet-beta``` cluster. Live data refreshes continuously during the epoch; full snapshots are archived several times per epoch and at the epoch boundary, epoch by epoch since epoch 820.

What else is in the open data, free and without a key:

* **What a staker really earned** with every validator and with the token of every pool, epoch by epoch since July 2025, measured on the chain: [Yields](DATA_API.md#yields). The prices of the pool tokens in past epochs are in [`pool-prices/`](pool-prices/), each with its transaction.
* **Stake alerts:** a feed for every validator with what comes, what is about to leave and what puts stake at risk: [Alerts](DATA_API.md#alerts).
* **The story of every epoch:** who added stake, who took it back and why, in plain sentences and as a feed: [Epoch by epoch](DATA_API.md#epoch-by-epoch).
* **Why stake is given:** what the pools and programs of this guide say about each validator, how it stands against their rules, and what a place with them brings: [Why stake is given](DATA_API.md#why-stake-is-given), [How a validator gets stake](DATA_API.md#how-a-validator-gets-stake).
* **Locked stake:** every date on which staked SOL opens: [Unlocks](DATA_API.md#unlocks), and where locked stake comes from, with the proof for each part: [lock-families.json](lock-families.json).

**Public JSON API:** the same data is served from `https://data.stakemap.info/v1/` with a live endpoint, a machine-readable status file and immutable epoch archives. See [DATA_API.md](DATA_API.md) for the endpoint reference and [ARCHITECTURE.md](ARCHITECTURE.md) for how the pipeline works.

---

## 📘 Notes on Stake Pools

-   **Scope**: this document describes pools and programs with formal, published rules that a validator can act on to join. Discretionary stakes have no such rules and are tracked only on StakeMap. The <picture><img src="imgs/guide/solana.png" height="20" align="absmiddle" alt=""></picture> Solana Foundation has two of them: the older [Incentive Stake](https://stakemap.info/?pool=SF_INCENTIVE) and the [Discretionary Stake](https://stakemap.info/?pool=SF_DISCRETIONARY) of December 2026 - 250,000 SOL each to three new validators and 10,714 SOL each to 42 others. Disclosure: the validator of the author is one of the 42.
-   <picture><img src="imgs/guide/solana.png" height="20" align="absmiddle" alt=""></picture> **SFDP** (Solana Foundation Delegation Program) is intentionally not detailed here - it is documented exhaustively at [solana.org/delegation-program](https://solana.org/delegation-program). One change there matters for other programs too: since November 6, 2026 a membership lasts 12 months and can be renewed by application, and it also ends when stake from other sources passes 300,000 SOL ([FAQ](https://solana.org/faq)). The announcement also named a limit of 100 validators in the program at a time (quoted by [SFDP Watch](https://sfdp-watch.vercel.app/transition)). On December 24 the Foundation announced two more rules for January 4, 2027: metrics reported through the whole epoch, with at most 5 missed hours, and at least 95% voting performance for validators with 25,000 SOL or more ([criteria](https://solana.org/delegation-criteria)). Phase, Jagpool and Definity look at SFDP membership when they pick validators.
-   **Client updates in SFDP**: the program sets a minimum client version for every epoch, and a validator below it loses the whole delegation until it updates. Between December 1 and 27, 2026 this happened 55 times, to 3.8M SOL in total, and it was the reason for three of every four full losses of SFDP stake. Most of these validators had the stake back one or two epochs later. The versions for the next epochs are listed in the [delegation criteria](https://solana.org/delegation-criteria), for example Agave 4.5.2 from epoch 1129 (around December 30).
-   **Alpenglow** went live on mainnet on October 21, 2026 (epoch 1064). To vote, a validator now needs a registered BLS key and a vote account that can pay the Validator Admission Ticket, about 0.8 SOL per epoch. A validator that cannot pay is left out of the next epoch, and its stakers lose rewards. Votes are no longer transactions, so vote latency is gone and vote credits no longer mean what they did before.
-   **Recommended Commission** refers to the typical commission level expected by the pool to qualify for delegation. It is not always a hard requirement but reflects what is practically needed to receive stake.
-   **Status** lines reflect on-chain stake observable on StakeMap as of December 2026. Rules on paper and stake on chain do not always match - both are noted where they differ.
-   All data was collected from **publicly available sources** including official documentation, stake pool dashboards, APIs, and Solana community forums.
-   This document is for **informational purposes only**. Interacting with any stake pool or program is your own responsibility and should be done after reviewing their official policies and terms. Do your own research (DYOR).

---

<!-- pool:JITO_POOL:start -->
## <picture><img src="imgs/guide/jito.png" height="28" align="absmiddle" alt=""></picture> Jito Stake Pool

**Status**: Active. Running BAM is mandatory since 2026. Under [JIP-39](https://forum.jito.network/t/jip-39-maximising-jitosol-performance-the-next-phase-of-jitosol-economics/988) a quarter of the pool now sits on Jito's own validator, and all other validators share the rest.  
**Website**: [jito.network](https://www.jito.network/stakenet/steward/)  
**Docs**: [Delegation criteria](https://www.jito.network/docs/jitosol/jitosol-liquid-staking/stake-pool-operations/delegation-criteria/) | [Steward overview](https://www.jito.network/docs/stakenet/jito-steward/program-overview/) | [Scoring system](https://www.jito.network/docs/stakenet/jito-steward/validators/scoring-system/) | [How and when stake arrives](https://github.com/jito-foundation/stakenet/blob/master/agent-guides/jitosol-stake-timing-reference.md)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/Jito4APyf642JPZPx3hGc6WWJ8zPKtRbRs4P815Awbb)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=JITO_POOL)  
**Delegation Frequency**: steward cycles of 10 epochs; since November 24 at most 3.75% of the pool per cycle is taken from validators that lost their place, so shares still move slowly  
**Recommended Commission**: 0% inflation / lower MEV always ranks higher. Up to 5% inflation / 10% MEV passes the checks, but with 250 seats it is no longer enough: in the ranking of epoch 1120 place 250 was at 5% inflation / 7.75% MEV  
**Blacklist Policy**: subject to DAO vote; instant unstaking on commission rugs, heavy delinquency, or blacklisting  
**Requirements**:
- Run **BAM** (Block Assembly Marketplace): connected in at least 6 of the last 10 full epochs, otherwise the score is zero
- Enter the pool validator set: at least 5 epochs of voting and 25,000 SOL of active stake. Until December 22, 2026 the minimum was 5,000 SOL; the settings in force are on the [config page](https://www.jito.network/stakenet/steward/config) of the steward
- Pass all binary checks: commission and MEV commission under thresholds, not in the superminority, not blacklisted, correct merkle upload authorities, and a performance ratio of at least 0.5 in every epoch of the window (0.97 before Alpenglow). The ratio now compares the rewards a validator earned with the rewards it was expected to earn, so skipped leader slots lower it too
- Eligible validators are then ranked by a strict 4-tier score: **inflation commission**, then **MEV commission**, then **validator age** (epochs with vote credits), then **performance ratio** - a higher tier always dominates lower ones
- Every member of the set gets an equal share of the undirected stake. The set held up to 400 validators until December 2026 and was never full, so passing the checks was enough. The next selection, at epoch 1130 (around December 31), takes the best 250 ([JIP-43](https://thedefiant.io/news/defi/jito-proposal-would-cut-jitosol-validator-target-to-250); the setting is on chain since December 22). At epoch 1120 312 validators passed the checks, so about 60 of them stand behind the last seat
- The share itself became smaller: about 30,000 SOL at epoch 1070, about 22,000 SOL at epoch 1126, after 25% of the pool moved to Jito's validator

<details>
<summary><b>APIs</b></summary>

```
https://kobe.mainnet.jito.network/api/v1/validators
https://kobe.mainnet.jito.network/api/v1/steward_events?limit=100&vote_account=...
https://kobe.mainnet.jito.network/api/v1/steward_events?limit=10000&event_type=ScoreComponents&epoch=...
```
</details>
<!-- pool:JITO_POOL:end -->

---

<!-- pool:SHINOBI_POOL:start -->
## <picture><img src="imgs/guide/shinobi.png" height="28" align="absmiddle" alt=""></picture> Shinobi Frontier Pool (ex-Performance Pool)

**Status**: Active, with a new strategy since October 2026. The Shinobi Performance Pool merged with the Frontier Pool. Voting metrics no longer decide: stake goes to validators that run well and sit far from the rest of the stake.  
**Website**: [xshin.fi](https://xshin.fi/)  
**Docs**: [Why](https://xshin.fi/#/why) | [How the location is measured](https://xshin.fi/#/how) | [Where the pool is full](https://xshin.fi/#/validators/full) | [Roadmap](https://xshin.fi/#/roadmap)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/spp1mo6shdcrRyqDK2zdurJ8H5uttZE6H6oVjHxN1QN)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=SHINOBI_POOL)  
**Delegation Frequency**: every epoch; locations are measured in the first half of an epoch and used for the stake of the next one  
**Recommended Commission**: up to 7% inflation commission  
**Blacklist Policy**: blocklisted validators are excluded; the pool can also hold a whole hosting provider at 0% (Teraswitch in December 2026)  
**Requirements**:
- **Answer pings.** The pool does not trust a declared location. It measures round-trip times from independent RIPE Atlas probes and works out where the validator can be. No answer means no score
- **Frontier Score** (0 to 100): the distance from the network's densest stake, counted at the least remote point of the measured area. The farther from the crowd, the higher the score
- Pass the checks: commission at or below 7%, no excess delinquency, no low vote credits in recent epochs, not in the superminority, less than 750,000 SOL of existing stake
- Be among the top 40 after the seat limits: at most 6 validators per hosting provider, at most 6 per place (within about 100 km), and at most 4 from one provider in one place. Seats go to the best Frontier Scores first
- Each validator's page on [xshin.fi](https://xshin.fi/) shows its score and the reason if it is held out. In December 2026 the pool stakes with 40 validators, 14,000 to 31,000 SOL each, 38 of them above 23,000

<details>
<summary><b>APIs</b></summary>

```
https://xshin.fi/frontier/data/distance.json
https://xshin.fi/frontier/data/history/index.json
```
</details>
<!-- pool:SHINOBI_POOL:end -->

---

<!-- pool:JPOOL_POOL:start -->
## <picture><img src="imgs/guide/jpool.png" height="28" align="absmiddle" alt=""></picture> JPool Delegation Program

**Status**: Active. The delegation strategy was overhauled in 2026: mandatory validator bonds, stake buckets, and a community Validator Council. The Community Good criteria were replaced in November 2026.  
**Website**: [jpool.one](https://jpool.one/), [app.jpool.one/validators](https://app.jpool.one/validators)  
**Docs**: [docs.jpool.one](https://docs.jpool.one/) | [Eligibility and slots](https://docs.jpool.one/validator-docs/delegation-strategy/inclusion-and-removal-criteria) | [Stake distribution](https://docs.jpool.one/validator-docs/delegation-strategy/stake-distribution) | [Community Good](https://docs.jpool.one/validator-docs/delegation-strategy/community-good)  
**Live slots board**: [app.jpool.one/delegation/slots](https://app.jpool.one/delegation/slots) - who currently holds a delegation seat in each cohort (DS / CG / PF)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/CtMyWsrUtAwXWiGr9WjHT5fC3p3fgV8cyGpLTo2LJzG1)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=JPOOL_POOL)  
**Delegation Frequency**: every epoch; at most 2.5% of the pool moves per epoch  
**Recommended Commission**: up to 10% on inflation; both commissions count in the expected yield, so lower fees rank higher within the performance slots  
**Blacklist Policy**: internal and external block lists (including Solana Foundation and Jito Foundation lists); suspicious behavior flags  
**Requirements**:
- **Mandatory on-chain bond**, at least 1 SOL, before receiving any delegation. It holds 0.5 SOL per 1,000 SOL of JPool stake for security, plus a part that covers the gap when a validator's expected yield falls below the Target APY (the mean of the top 30 mid-size validators). As bond health falls, stake steps down: a grace period below 100%, stake capped to what the bond covers below 80%, suspension below 50%
- Baseline checks: not blacklisted, not in the superminority, under 750,000 SOL of stake outside JPool, published name and logo, commission under the threshold, an Alpenglow-ready client, a registered BLS key and a vote account that can pay the admission ticket
- **Slots**: one per 10,000 SOL in the pool. 40% are for Community Good, 40% for direct stake, at least 20% for performance; unused slots pass to the next group
- **Stake** is split into three buckets: **Direct Stake matching (DS)** 45%, proportional to direct stake, from 10 SOL and up to 10 times the direct stake; **Community Good (CG)** 30%, proportional to the score; **Performance (PF)** 25%, by expected yield, which takes the luck of leader slots out. No validator gets more than 5% of the pool

**Community Good and the Validator Council**: a council of five validator operators scores the applications. Under the criteria published in November 2026 an application lists up to five contributions, and each one gets an impact level from 0 to 5. The level rests on evidence that a Council member can open and check. The business model does not matter any more, and there are no bonus points: open source, users and media coverage count only as evidence. The status lasts 6 months, and applications are taken in rounds. The first round was open from November 26 to December 15, 2026. Details: [Community Good criteria](https://docs.jpool.one/validator-docs/delegation-strategy/community-good), [The JPool Validator Council](https://jpool.one/blog/jpool-validator-council). Disclosure: the author of this guide is a member of the Council. This section uses only what JPool has published.

Note: JPool updated its site and docs in 2026 - older ```docs.jpool.one/technical-details/...``` links may no longer resolve.

<details>
<summary><b>APIs</b></summary>

JPool now runs two documented APIs as a service for the ecosystem - entry point: [Developer Hub](https://jpool.one/developer-hub):

- **JPool API** (public, no key) - validator stake, APY and commission, delegation breakdown (who delegates to a validator), blacklist membership and sources, MEV data, historical network-wide metrics. Docs: [api.jpool.one/docs](https://api.jpool.one/docs/)
- **Solana Validator Toolkit API** (free key issued on request) - per-validator performance and MEV yield, leader and skipped-slot history, operational stats with cluster comparison, epoch data, SOL/JSOL price history. Docs: [api.svt.one/docs](https://api.svt.one/docs)

The legacy ```api.thevalidators.io``` endpoints moved to a new domain and keep working there, for example:

```
https://api.validators.svt.one/jpool-scores/<EPOCH>/<VOTE_ACCOUNT>
https://api.validators.svt.one/validators-history/history?network=mainnet&vote_id=<VOTE_ACCOUNT>&epoch_count=1000&epoch_from=<EPOCH>
https://api.validators.svt.one/validators/list?network=mainnet&select=...
Testnet History:
https://api.validators.svt.one/validators-history/history?network=testnet&identity=<TESTNET_IDENTITY>&epoch_count=200
```

The two documented APIs expose more than these legacy routes - check the Swagger docs for the full surface.
</details>
<!-- pool:JPOOL_POOL:end -->

---

<!-- pool:VAULT_POOL:start -->
## <picture><img src="imgs/guide/vault.png" height="28" align="absmiddle" alt=""></picture> Vault Stake Pool

**Status**: Active. Since December 10, 2026 its largest bucket is closed for validators that run BAM or Harmonic.  
**Website**: [thevault.finance](https://thevault.finance/) | [Validators page with live ratings](https://thevault.finance/validators)  
**Docs**: [Application process](https://docs.thevault.finance/delegation/validator-application-process) | [Delegation FAQs](https://docs.thevault.finance/delegation/delegation-faqs) | [Elite Performance bucket](https://docs.thevault.finance/delegation/elite-performance-bucket)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/Fu9BYC6tWBo1KMKaP3CFoKfRhqv9akmy3DuYwnCyWiyC)  
**Twitter**: [x.com/thevaultfinance](https://x.com/thevaultfinance)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=VAULT_POOL)  
**Delegation Frequency**: every epoch  
**Recommended Commission**: up to 5% inflation / 10% MEV; **0% inflation and 0% MEV are required for Elite Performance**  
**Blacklist Policy**: misbehavior such as sandwiching, ignoring governance (e.g. SIMD votes), or inactivity  
**Requirements**:
- Approval by the **Validator Board** (this replaced the old waitlist): the Board votes on ecosystem contributions - apps, tools, infrastructure, open-source work, community activity
- Agree to the Stake-as-a-Service model (25% of the earnings on the delegated stake) and keep the invoices paid: 15 unpaid invoices block the stake
- Approved validators then receive stake from three sources:
  - **Elite Performance** (50% of the undirected stake) - equal shares for every approved validator that had 0% / 0% commission and at least 95% of the average vote credits in each of the last 10 epochs, and that **builds its own blocks**: stock Agave, Firedancer, or Jito-Solana with the standard block engine. BAM and Harmonic do not qualify. The old limit of 50 validators is gone. In December 2026 only 6 validators qualify, with a target of about 90,000 SOL each
  - **Direct Stake Leaders** (40%) - equal shares for the top 100 approved validators by their own direct stake through vSOL or Kamino, about 4,300 SOL each in December 2026. BAM does not matter here
  - **Gauges** (10%) - locked $V votes direct this share. Through the [Community Pool](https://docs.thevault.finance/community-pool/overview) a validator that is already in the stake pool can opt in for an equal part of the pooled votes (about 490 SOL each in December 2026) and pays 75% of the earnings on that stake
- Rankings and bucket standings are now visible directly on [thevault.finance/validators](https://thevault.finance/validators)

<details>
<summary><b>APIs</b></summary>

```
https://raw.githubusercontent.com/SolanaVault/stakebot-data/main/bot-stats-latest.txt
https://raw.githubusercontent.com/SolanaVault/stakebot-data/main/<EPOCH>/<FILENAME_FROM_PREVIOUS_QUERY>
https://raw.githubusercontent.com/SolanaVault/stake-as-a-service-data/refs/heads/main/<EPOCH>/invoices.json
```
</details>
<!-- pool:VAULT_POOL:end -->

---

<!-- pool:BLAZESTAKE:start -->
## <picture><img src="imgs/guide/blazestake.png" height="28" align="absmiddle" alt=""></picture> Blazestake

**Status**: Active. The old APY-based algorithmic strategy and email applications are gone - delegation now runs through the Verified Validators program, gauges, and targeted bonuses.  
**Website**: [stake.solblaze.org](https://stake.solblaze.org/validators)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/stk9ApL5HeVAwPLr3TLhDXdZS8ptVu7zp6ov8HFDuMi)  
**Twitter**: [x.com/solblaze_org](https://x.com/solblaze_org)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=BLAZESTAKE)  
**Delegation Frequency**: every epoch  
**Recommended Commission**: 5% inflation / 10% MEV; 0% commission validators receive double the Verified allocation (in December 2026: 2,603 SOL against 1,302; 52 of the 133 verified validators have a larger base, 3,954 against 1,978)  
**Blacklist Policy**: sybil operators are filtered out during Verified Validators review  
**Requirements**:
- **SolBlaze Verified Validators** program is the main path: apply with a hot wallet (not your validator keys) at [stake.solblaze.org/verified](https://stake.solblaze.org/verified/); reviews reward non-sybil operators with a track record of unique ecosystem contributions
- **Custom Liquid Staking and BLZE gauges**: stakers and gauge voters can direct extra stake to specific validators; optional [direct staking integration](https://stake-docs.solblaze.org/developers/integrate) on your own site
- **Bonuses** for Verified Validators come from time to time and are applied for at [stake.solblaze.org/verified/bonus](https://stake.solblaze.org/verified/bonus). The one of May 2026 ([announcement](https://x.com/solblaze_org/status/2056848314432455140)) went to validators that ran a node on the Alpenglow community test cluster. The targets on the Verified page still include it in December 2026

<details>
<summary><b>APIs</b></summary>

```
https://stake.solblaze.org/api/v1/validator_set
https://stake.solblaze.org/api/v1/validator_count
https://stake.solblaze.org/api/v1/apy
https://stake.solblaze.org/api/v1/cls_applied_validator_stake?validator=<VOTE_ACCOUNT>
https://stake.solblaze.org/api/v1/cls_boost?validator=<VOTE_ACCOUNT>
```
</details>
<!-- pool:BLAZESTAKE:end -->

---

<!-- pool:PHASE_POOL:start -->
## <picture><img src="imgs/guide/phase.png" height="28" align="absmiddle" alt=""></picture> Phase Delegation (ex-AeroPool)

**Status**: Active. AeroPool was rebranded into **Phase Delegation** - the delegation program of the long-running Phase validator - and its old criteria were replaced with the Index Power Score. In December 2026 about 90 validators share 1.1M SOL, most of them 9,000 to 15,000 SOL each.  
**Website**: [phase.cc/delegation](https://phase.cc/delegation) | [Participants](https://phase.cc/delegation/validators)  
**Docs**: [Apply](https://phase.cc/apply) | [What is IPS?](https://phase.cc/delegation/ips)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/aero2ePURjuEgLKTzcUmF6RypBncBGd7pMUYCoSsVJ6)  
**Twitter**: [@phase_](https://x.com/phase_)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=PHASE_POOL)  
**Delegation Frequency**: unspecified; contribution reviews run quarterly  
**Recommended Commission**: unspecified (allocation is need- and contribution-driven, not fee-driven)  
**Blacklist Policy**: missing two consecutive contribution updates removes the validator from the program  
**Requirements**:
- To apply: SFDP membership, contributions to the Solana ecosystem (reviewed quarterly), under 300,000 SOL of total stake, and a refundable Phase Pass that is bonded with the application
- Validators are evaluated by the **Index Power Score (IPS)**, currently built from four components: **Contributions** (~30%: infrastructure, open-source tooling, education, community work; reviewed quarterly - one missed update zeroes the component until reinstated), **Sustainability** (~30%: the closer a validator's simulated annual profit is to zero, the more stake it receives), **Phase Partner** (~25%: currently, running DoubleZero MultiCast), and **Infrastructure Diversity** (~15%: minority client and low-stake ASN score higher)
- The weights above are as read in October 2026. They change over time - always check the [IPS page](https://phase.cc/delegation/ips) for the current formula

**APIs**:  
The public endpoints listed here before no longer answer (December 2026). The member list is at [phase.cc/delegation/validators](https://phase.cc/delegation/validators).
<!-- pool:PHASE_POOL:end -->

---

<!-- pool:DYNO_POOL:start -->
## <picture><img src="imgs/guide/dynosol.png" height="28" align="absmiddle" alt=""></picture> DynoSOL

**Status**: Active.  
**Website**: [dynosol.io](https://www.dynosol.io)  
**Docs**: [docs.dynosol.io](https://docs.dynosol.io)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/DpooSqZRL3qCmiq82YyB4zWmLfH3iEqx2gy8f2B6zjru)  
**Twitter**: [@DynoSOLPool](https://x.com/DynoSOLPool)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=DYNO_POOL)  
**Delegation Frequency**: likely every epoch  
**Recommended Commission**: 5% inflation / 10% MEV  
**Blacklist Policy**:
- Excessive commission increases
- Sandwiching or harmful MEV practices
- Lack of validator activity

**Requirements**:
- Application via the form on [dynosol.io](https://www.dynosol.io)
- 100+ epochs of consistent activity and 99%+ uptime
- The team reviews contributions by hand and combines them with a score for how the stake of the validator grows over time
- The application optionally accepts **business registration documents** - legally registered operators can qualify for significantly larger allocations
- Launched in epoch 797

**APIs**:  
Not available. Participant list not available on site.
<!-- pool:DYNO_POOL:end -->

---

<!-- pool:JAG_POOL:start -->
## <picture><img src="imgs/guide/jagpool.png" height="28" align="absmiddle" alt=""></picture> Jagpool

**Status**: Active.  
**Website**: [jagpool.xyz](https://www.jagpool.xyz/pool)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/jagEdDepWUgexiu4jxojcRWcVKKwFqgZBBuAoGu2BxM)  
**Twitter**: [@JagPool_xyz](https://x.com/JagPool_xyz)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=JAG_POOL)  
**Delegation Frequency**: every 3 epochs scoring cycle  
**Recommended Commission**: hard caps - 5% inflation / 10% MEV  
**Blacklist Policy**:
- Excessive commission hikes
- Sandwiching or malicious MEV
- Long-term online inactivity

**Requirements**:
- Operate from Latin America (LATAM) or Asia-Pacific (APAC), for at least the last 10 epochs
- SFDP membership or 40,000+ SOL of external stake; under 1,000,000 SOL in total
- At least 20 active epochs, under 10 hours of downtime in the past 30 days, Jito MEV enabled
- An active website and an active X account, both required
- Apply at [jagpool.xyz/apply](https://www.jagpool.xyz/apply): the page gives a message to sign with the validator identity key, and a person reviews the queue every week
- Stake in each region is split into 54% by performance score, 23% for Community Goods, 15% for active partners of the pool, 7% directed and 2% for snapshot providers
- **Community Goods** are declared on the validator's page on jagpool.xyz and signed the same way. Each one needs a link that proves its impact. An approved contribution adds stake at the next rebalancing, and approvals are checked again about every six months
- Full criteria:
  - [Delegation Criteria](https://docs.jagpool.xyz/DELEGATION-STRATEGY/Delegation-Criteria)
  - [Performance Score](https://docs.jagpool.xyz/DELEGATION-STRATEGY/Performance-Score)
  - [Application Process](https://docs.jagpool.xyz/DELEGATION-STRATEGY/Validator-Application-Process)
  - [Community Goods](https://docs.jagpool.xyz/DELEGATION-STRATEGY/Community-Goods)

<details>
<summary><b>APIs</b></summary>

```
https://api-v2.jagpool.xyz/api/buckets/summary
https://api-v2.jagpool.xyz/api/pool/stake-by-region
```
</details>

The validator list is at [jagpool.xyz/pool](https://www.jagpool.xyz/pool).
<!-- pool:JAG_POOL:end -->

---

<!-- pool:DEFIN_POOL:start -->
## <picture><img src="imgs/guide/definity.png" height="28" align="absmiddle" alt=""></picture> Definity Staked SOL

**Status**: Active.  
**Website**: [definity.finance/validators](https://www.definity.finance/validators)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/Bvbu55B991evqqhLtKcyTZjzQ4EQzRUwtf9T4CcpMmPL)  
**Twitter**: [@realdefinity](https://x.com/realdefinity)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=DEFIN_POOL)  
**Delegation Frequency**: every epoch (rebalanced)  
**Recommended Commission**: hard caps - up to 5% inflation and up to 10% MEV (the exact boundary passes, 5.01% or 10.01% rejects)  
**Blacklist Policy**: not published as a separate list; a validator that no longer receives Foundation stake is withdrawn from the pool  
**Requirements** (published with sources at [definity.finance/validators](https://www.definity.finance/validators)):
- Hard thresholds: commission and MEV commission under the caps above; actively voting on mainnet (no more than 4 hours offline in any 7-day window); skip rate below 10% across recent epochs; still funded by SFDP (checked on every scan); **Jito MEV enabled** (Jito-Solana client participating in the MEV auction)
- **Team based in one of the focus regions**: APAC (East / Southeast / South Asia and Oceania), the Middle East (GCC + Turkey + Israel), Africa, and South America. It is the operator's location that matters - not corporate domicile and not hosting. Hosting location is not an admission gate; it only affects how much stake an admitted validator receives
- Preference above the eligibility bar goes to **verifiable, measurable contributions** in the region: shipped products, dev tooling, hackathons, education and community work - real outputs with public evidence
- **How much stake**: every epoch the pool is split by how rare the country, city and network (ASN) of each validator are. A rare location gets the most, a crowded one gets the minimum
- Part of the pool fees is reinvested into developer programs, hackathons and early-stage support for teams in the focus regions
- **Direct staking**: validators that bring and maintain their own direct stake through the pool can additionally receive matched delegation on top - see [definity.finance/direct-staking](https://definity.finance/direct-staking)

**GD Index**: the Definity team also builds the [Geographic Decentralisation Index](https://gdindex.app/) - a per-epoch ranking of Solana stake pools by how widely their stake is spread across countries, cities and network operators (ASN), with open methodology and raw JSON data.

**APIs**:  
Not available.
<!-- pool:DEFIN_POOL:end -->

---

<!-- pool:MARINADE:start -->
## <picture><img src="imgs/guide/marinade.png" height="28" align="absmiddle" alt=""></picture> Marinade (PSR Program)

**Status**: Active.  
**Website**: [psr.marinade.finance](https://psr.marinade.finance)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/marinade)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=MARINADE)  
**Delegation Frequency**: every epoch  
**Recommended Commission**: flexible; any value allowed - the market decides through bids  
**Blacklist Policy**: delegation is algorithmic, but the DAO can exclude sandwichers  
**Requirements**:
- Place a **bond** (Protected Staking Rewards - the bond compensates stakers for underperformance) and submit a **bid** in the Stake Auction Marketplace (SAM), where validators compete for stake by sharing rewards
- [Eligibility](https://docs.marinade.finance/marinade-protocol/protocol-overview/stake-auction-market/eligibility-criteria/) is checked every epoch: not blacklisted, a supported client version, a funded bond, uptime of at least 80% of the network average in each of the last 3 epochs (measured from vote rewards since Alpenglow), and a vote account that can pay the admission ticket
- The yield offered to stakers has to reach the full network rewards base. In practice a validator shares MEV and block rewards too, on chain or through the bond
- Caps: at most 15% of Marinade's stake per validator, plus limits per hosting provider and country
- Technical guide: [Validator Bonds CLI](https://github.com/marinade-finance/validator-bonds/blob/main/packages/validator-bonds-cli/README.md)

<details>
<summary><b>APIs</b></summary>

```
https://validators-api.marinade.finance/validators?epochs=10&limit=1000000
https://validators-api.marinade.finance/validators?epochs=0&limit=10&query_vote_accounts=<VOTE_ACCOUNT>
https://validators-api.marinade.finance/validators?limit=9999&query_vote_accounts=<VOTE_ACCOUNT>
https://validators-api.marinade.finance/rewards?epochs=10
https://validators-api.marinade.finance/reports/staking
```
</details>
<!-- pool:MARINADE:end -->

---

<!-- pool:MAR_SELECT:start -->
## <picture><img src="imgs/guide/marinade-select.png" height="28" align="absmiddle" alt=""></picture> Marinade Select

**Status**: Active, but closed for new stake: staking to Select is temporarily unavailable in the app (December 2026). Existing positions stay and keep earning.  
**Website**: [marinade.finance/native-staking/marinade-select](https://marinade.finance/native-staking/marinade-select)  
**Docs**: [Marinade Select overview](https://docs.marinade.finance/marinade-protocol/protocol-overview/marinade-select)  
**Stake distribution**: [select.marinade.finance](https://select.marinade.finance)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=MAR_SELECT)  
**Delegation Frequency**: rebalanced over time to keep allocations consistent across a limited validator set  
**Recommended Commission**: unspecified; selection is compliance- and quality-driven  
**Blacklist Policy**: non-compliance can lead to removal from the set and loss of bond funds  
**Requirements**:
- A curated, institutional-grade validator set built on top of Marinade Native: only **KYB-verified, real-world entities** - no anonymous operators
- By invitation only: separate vetting process, **KYC**, and a **Select-specific bond** of about 1 SOL per 2,000 SOL of stake
- Zero tolerance for malicious MEV; high uptime standards
- Exit requires notifying the Marinade team
- Built for regulated and large-scale stakers; the Canary Marinade Solana ETF (SOLC, launched November 2025) stakes exclusively through Marinade Select

**APIs**:  
Not available. Stake distribution is monitored at [select.marinade.finance](https://select.marinade.finance).
<!-- pool:MAR_SELECT:end -->

---

<!-- pool:STKE_POOL:start -->
## <picture><img src="imgs/guide/sol-strategies.png" height="28" align="absmiddle" alt=""></picture> SOL Strategies (STKESOL)

**Status**: Active.  
**Website:** [solstrategies.io](https://solstrategies.io)  
**Solana Compass Pool Page:** [View](https://solanacompass.com/stake-pools/StKeDUdSu7jMSnPJ1MPqDnk3RdEwD2QbJaisHMebGhw)  
**Blog Announcement:** [Everything is liquid: SOL Strategies' new liquid staking solution - STKESOL](https://solstrategies.io/blog/everything-is-liquid-sol-strategies-new-liquid-staking-solution-stkesol)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=STKE_POOL)  
**Delegation Frequency:** not specified (algorithmic delegation using the Stakewiz Wiz Score with a 30-day mean)  
**Recommended Commission:** unspecified (selection is based on a network-health focused score, not solely APY or commission)  
**Blacklist Policy:** not specified  
**Requirements:**
- No application, no KYC, no token purchase required - inclusion is algorithmic
- Delegation is based on the [Stakewiz Wiz Score](https://stakewiz.com/), using a 30-day mean to smooth temporary peaks and troughs
- The score [blends multiple factors](https://stakewiz.com/faq#faq-wizscore): performance, decentralization signals, published validator info, software freshness, avoiding high-concentration locations, and more. In version 88 (December 2026) vote success, block production and commission weigh 20% each
- Target is roughly 40-60 validators with near-equal delegation; the set size and weighting may change over time

<details>
<summary><b>APIs</b></summary>

```
https://api.stakewiz.com/validators
https://api.stakewiz.com/validator/<VOTE_ACCOUNT>
https://api.stakewiz.com/wiz_score
```
</details>
<!-- pool:STKE_POOL:end -->

---

<!-- pool:STAR_POOL:start -->
## <picture><img src="imgs/guide/starpool.png" height="28" align="absmiddle" alt=""></picture> StarPool

**Status**: Active. Early-stage and very small: about 280 SOL on 27 validators at epoch 1126.  
**Website**: [starpool.global](https://starpool.global) | [App](https://starpool.global/app) | [Docs](https://starpool.global/docs/) | [Strategy](https://starpool.global/docs/strategy.html)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=STAR_POOL)  
**Focus**: advance Solana's decentralization by delegating stake to underrepresented validators across Africa, Latin America, Asia, Canada, and beyond  
**Delegation Frequency**: rebalanced every two weeks (following the next Wednesday epoch)  
**Recommended Commission**: at most 5%; Jito MEV required  
**Requirements:**
- Based outside OFAC-sanctioned countries, russia and Belarus; not flagged for malicious behavior
- Total stake between 50,000 and 250,000 SOL
- Skip rate at most 10%, vote success at least 90%, a client version within the current SFDP range
- A known location, on a hosting provider with less than 25% and in a data center with at most 15% of the network's stake
- Half of the pool is shared equally. The other half follows a score: country diversity 30%, hosting provider diversity 25%, client diversity 20%, performance 15%, published identity 10%, plus a bonus for renewable energy
<!-- pool:STAR_POOL:end -->

---

<!-- pool:LAYER33_POOL:start -->
## <picture><source media="(prefers-color-scheme: dark)" srcset="imgs/guide/layer33-dark.png"><img src="imgs/guide/layer33.png" height="28" align="absmiddle" alt=""></picture> Layer33 (IndieSOL)

**Status**: The coalition is active (22 validators). Its IndieSOL pool is tiny: about 70 SOL at epoch 1126.  
**Website**: [layer33.com](https://www.layer33.com/) | [Validators](https://www.layer33.com/#validators) | [Leaderboard](https://www.layer33.com/#leaderboard)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=LAYER33_POOL)  
**Focus**: a coalition of independent Solana validators (launched around Breakpoint 2025) with the mission of keeping at least **33% of network stake** with independent operators  
**Requirements:**
- Membership in the coalition: independent, value-contributing operators free from institutional or VC funding
- The **IndieSOL** LST distributes stake evenly across member validators
- There are no public algorithmic criteria - joining works through direct contact with the coalition

**APIs**:  
Not available. Member validators and stake distribution at [layer33.com/#validators](https://www.layer33.com/#validators).
<!-- pool:LAYER33_POOL:end -->

---

<!-- pool:FIREDANCER:start -->
## <picture><img src="imgs/guide/firedancer.png" height="28" align="absmiddle" alt=""></picture> Firedancer Delegation Program

**Status**: Active again. Since October 14, 2026 the program delegates from a new wallet: 883,000 SOL on 22 validators at epoch 1126. Its site has not announced this phase yet (December 2026), so the numbers here are read from the chain.  
**Website**: [delegation.firedancer.io](https://delegation.firedancer.io/delegation-program)  
**Solscan**: [Current wallet](https://solscan.io/account/7qEUESqKRPPKE2jycEPuLW8TWtEwHHHBp6Gxf6Ewz9SS#stakeAccounts) | [First wallet](https://solscan.io/account/AjLzAtJHDVQ4c2WMnSXt94a5BNt4CorH63af2uEmgkyF#stakeAccounts)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=FIREDANCER)  
**Delegation Frequency**: irregular. 20 validators received stake between October 19 and 26, one more on December 16 and one on December 23  
**Size of a delegation**: 10,000 to 32,000 SOL, mostly about 20,000. The part that is not given out yet, about 433,000 SOL, stays with one validator  
**Requirements** (from the program's site, where the text of the first phase still stands):
- SFDP membership in good standing. Leaving SFDP ends the delegation, except for operators that outgrew it with more than 1M SOL
- At least 50,000 SOL delegated
- The team's client on mainnet. The site still names Frankendancer, but its support ended when Alpenglow went live, so today this means Firedancer
- Apply at [delegation.firedancer.io/apply](https://delegation.firedancer.io/apply): the form takes the identity of your node on mainnet and on testnet, each with a signature, and your validator at SFDP. The Firedancer team approves or declines every operator

**History**: the first phase started in June 2025, had about 2M SOL on 100 validators in October 2025, and was wound down between October 2025 and April 2026.

**References**:
- Winding down announcement (Sep 20, 2025): https://delegation.firedancer.io/blog/winding-down-delegation-program
- Introducing the program (Jun 9, 2025): https://delegation.firedancer.io/blog/introducing-the-firedancer-delegation-program

Note: the first Firedancer operators got their initial stake from a separate wallet of the <picture><img src="imgs/guide/solana.png" height="20" align="absmiddle" alt=""></picture> Solana Foundation, which has no formal rules. StakeMap tracks it as [Solana Foundation Incentive Stake](https://stakemap.info/?pool=SF_INCENTIVE).
<!-- pool:FIREDANCER:end -->

---

## 📦 Dormant and Wound-Down Programs

These programs no longer delegate meaningful stake. They are kept here for reference and history - their stake curves are still visible on StakeMap.

<!-- pool:DOUBLEZERO:start -->
### <picture><source media="(prefers-color-scheme: dark)" srcset="imgs/guide/doublezero-dark.png"><img src="imgs/guide/doublezero.png" height="20" align="absmiddle" alt=""></picture> DoubleZero Delegation Program

**Status**: Wound down. The dzSOL pool grew to **13M SOL** after the mainnet launch (October 2025), was cut to about 700,000 SOL on August 19, 2026 (epoch 1018), and left its validators at the end of October (epochs 1071-1072). About 9,000 SOL on one validator is left.  
**Website:** [doublezero.xyz](https://doublezero.xyz) | [For validators](https://doublezero.xyz/validator)  
**Solana Compass Pool Page:** [View](https://solanacompass.com/stake-pools/3fV1sdGeXaNEZj6EPDTpub82pYxcRXwt2oie6jkSzeWi)  
**Discord**: [Join](https://discord.com/invite/doublezerotech)  
**Twitter**: [x.com/doublezero](https://x.com/doublezero)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=DOUBLEZERO)  
**Network fee**: the initial flat 5% fee on block rewards and priority fees (epochs 859-938) was **removed as of epoch 939** - there is currently no DoubleZero network fee

**Edge rewards continue** and do not depend on delegation: validators that publish leader shreds to DoubleZero Edge earn a share of its revenue, paid in 2Z. Payouts start only after the validator registers a wallet with its identity key; then they arrive by themselves every epoch. The amounts are small. How to set it up: [Validator Rewards](https://docs.doublezero.xyz/solana/edge/rewards/).

**Useful links**
- Mainnet-beta launch (Oct 2, 2025): https://doublezero.xyz/journal/doublezero-launches-mainnet-beta-a-high-performance-global-network-for-distributed-systems-underpinned-by-2z-token
- Stake pool growth to ~13M SOL: https://doublezero.xyz/journal/doublezero-stake-pool-grows-10m-sol-expanding-total-to-13m-sol
<!-- pool:DOUBLEZERO:end -->

---

<!-- pool:EDGEVANA:start -->
### <picture><img src="imgs/guide/edgevana.png" height="20" align="absmiddle" alt=""></picture> Edgevana Liquid Staking

**Status**: Dormant. The pool held about 820,000 SOL until mid-July 2026 (epoch 1000) and was almost fully unstaked one epoch later. About 540 SOL on one validator is left at epoch 1126. The rules below are still published.  
**Website**: [stake.edgevana.com](https://stake.edgevana.com/validators)  
**Docs**: [Delegation strategy algorithm (V3)](https://stake.edgevana.com/docs/validators/delegation-strategy-algorithm)  
**Solana Compass Pool Page**: [View](https://solanacompass.com/stake-pools/edgejNWAqkePLpi5sHRxT9vHi7u3kSHP9cocABPKiWZ)  
**Discord**: [Join](https://discord.gg/edgevana)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=EDGEVANA)  
**Rules on paper**:
- Must be hosted on Edgevana infrastructure
- **Formula V3** (since epoch 886): 50 delegation slots and a ranking by commission (up to 5% inflation / 10% MEV at no penalty, averaged over 100 epochs), vote credits (100-epoch median) and **Edgevana Age Tier**, which grows with the epochs spent on Edgevana nodes
- In practice Age Tier decided, because healthy validators had the same rounded performance and fees (confirmed by Edgevana support, January 2026)

<details>
<summary><b>APIs</b></summary>

```
https://api.stake.edgevana.com/api/v2/scores
```
</details>
<!-- pool:EDGEVANA:end -->

---

<!-- pool:SHARK_POOL:start -->
### <picture><img src="imgs/guide/sharkpool.png" height="20" align="absmiddle" alt=""></picture> SharkPool

**Status**: Dormant. The pool's stake was withdrawn in July 2026 and nothing is left on chain.  
**Solana Compass Pool Page:** [View](https://solanacompass.com/stake-pools/HQLwnQJFH7t9nBTP4vbdW4eHy62aecfDnj8te8VzqkFL)  
**StakeMap**: [Live stake flows](https://stakemap.info/?pool=SHARK_POOL)  
**Focus**: stake allocation to validators run in partnership with U.S. universities (launched with about 20 schools including Princeton and UPenn); SharkLabs funded initial nodes, trained student teams, then transitioned operations to campus groups  
**Notes**: delegation criteria were never fully standardized in public docs  
**Useful links**:
- Program announcement thread: https://x.com/ghostofharvard/status/1940054139192721618
- Coverage: [Blockworks feature on SharkLabs' university validator program](https://blockworks.co/news/solana-teen-brooklyn-manannikov)
<!-- pool:SHARK_POOL:end -->

---

## 🛠️ My Other Validator Scripts

A collection of other custom tools created to support validator operations.

### ✅ Active Projects

-   🔍 **[CVK - See Your Stake v3.0](https://github.com/SOFZP/CVK-See-Your-Stake-v3.0)** Display all stake accounts for your validator with aggregation by authority, totals by status (active, activating, deactivating), and interactive sorting.

-   👀 **[Solana Validator Glance](https://github.com/SOFZP/Solana-Validator-Glance)** Hourly table of the validators you choose: stake and stake moves, blocks, rewards, balances, versions, and how much of the possible Alpenglow rewards each one earned. One Python file, no dependencies.

-   🚨 **[Solana Delinquency Alert Bot](https://github.com/SOFZP/Solana-Delinquency-Alert-Bot)** Lightweight Bash bot that tracks validator delinquency and sends instant Telegram alerts. Configurable for any number of validators.

### 🗃️ Archived Projects (Legacy)

> These scripts are no longer maintained, but remain public for reference:

-   🪞 [see-your-solana-node-stake](https://github.com/SOFZP/see-your-solana-node-stake)
-   🪞 [see-your-solana-node-stake-v-2](https://github.com/SOFZP/see-your-solana-node-stake-v-2)
-   🪞 [show-solana-node-info_v2](https://github.com/SOFZP/show-solana-node-info_v2)

---

## 🔗 Further Reading & Resources

-   [🛡️ SFDP - Solana Foundation Delegation Program](https://solana.org/delegation-program)
-   [⚡ Alpenglow explained: Solana's new consensus, tested from the inside](https://cryptovik.info/news/solana-alpenglow-explained/) - my hands-on write-up from the community test cluster, including the open questions on how Alpenglow will affect pool scoring and validator metrics
-   [🌍 GD Index - Solana Stake Pool Geographic Decentralisation Index](https://gdindex.app/)
-   [📘 Solana Compass - Stake Pools Overview](https://solanacompass.com/stake-pools)
-   [📂 Validators.app Dashboard](https://www.validators.app)
-   [📈 Stakewiz - Validator Scoreboard](https://stakewiz.com)
-   [🔝 Topvalidators Leaderboard](https://topvalidators.app)
-   [🧰 JPool Developer Hub - open Solana validator and network APIs](https://jpool.one/developer-hub)
-   [🔍 Solana Validator Grafana](https://metrics.stakeconomy.com)
-   [🥪 Solana Sandwich Finder Reports](https://github.com/FixedLocally/sandwich-finder/tree/master/reports)

---

## ⚠️ Disclaimer

The tools and data provided in this repository automate validator eligibility checks across multiple Solana stake pools using official APIs and on-chain data.

All data in this document is sourced from **open and public sources** as of December 2026.  
While care has been taken to ensure accuracy, **I am not responsible for changes in delegation policies, pool criteria, or any decisions made by these third-party stake pools**.

Use at your own discretion.

Community feedback and contributions are welcome!

---

## 🧾 License, Usage & Attribution

Everything in this repository and everything served from `data.stakemap.info` - the epoch snapshots and the live data, the stake pools registry (`stakepools_list.csv`), the aggregated history, the per-validator history files and the documentation - is licensed under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** license. Full text: [LICENSE](LICENSE), summary: https://creativecommons.org/licenses/by/4.0/

You may copy, redistribute, remix and build upon the data for any purpose, including commercially, as long as you give credit. **Please attribute to "StakeMap by CryptoVik"** with a link to this repository or to [stakemap.info](https://stakemap.info/), and indicate if you changed the data. A ready-made line: `Data: StakeMap by CryptoVik, as of epoch N`. The validator tools listed above are separate repositories with their own (MIT) licenses.

If you use this research in a **comprehensive way** (e.g. integrating into documentation, validator tooling, or your product), a visible reference or active link back to this repository is kindly appreciated.

> Let's make validator knowledge transparent and accessible across Solana.
