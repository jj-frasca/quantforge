# ADR-450: Window mechanics for the ADR-448 cohort-series evaluator

- **Status:** Accepted. Research and data pre-reviews: APPROVE WITH CHANGES; all required changes
  applied (see "Pre-review record").
- **Date:** 2026-12-08
- **Deciders:** Autonomous session 375 under standing autonomy
- **Relates to:** ADR-448 (series protocol), ADR-449 (custody and source choice), ADR-444 and
  ADR-445 (the ADR-442 evaluator and its completion boundary), ADR-443 (vendor transients)

## Context

ADR-449 §2 says the series window "follows ADR-444's order and mechanics, as fixed by ADR-445".
ADR-445 has now landed (`6a5037540`). Its helpers are bound to ADR-442's constants (one cohort
hash, one fixed window, one fixed root), so they cannot be called for cohort *i*. Several details
ADR-449 left implicit also need fixing before cohort 1's window (2027-03-18) and before any
cohort price is seen:

- how the evaluator proves the cohort artifact was sealed on time;
- which custody files count as usable;
- what a DataQualityEngine failure means per name, now that names may stop trading;
- what happens when a still-trading name's single window request fails.

No cohort price, return or custody payload has been read. Custody has not run yet; it first
runs on 2026-12-15.

## Decision

A new module, `app/research/cross_sectional/cohort_series_evaluator.py`, and a CLI,
`scripts/evaluate_cohort_series.py <i>`. The ADR-442/444/445 files are imported from, never
edited. ADR-445's completion helpers are re-implemented with the cohort index as a parameter, with
the same semantics.

### 1. Window, root and attempt-first

- The window is the UTC day `geometry.evaluation_day_utc` of the sealed artifact. A run before it
  refuses; a run at or after its end is `EXPIRED`.
- **Attempt first.** Any session running on a cohort's evaluation day runs the evaluator before
  any other work. `EXPIRED` or not run needs a recorded mechanical cause, otherwise the series is
  `VOIDED`. `EXPIRED`, `CANCELLED`, `INCOMPLETE`, `UNEVALUABLE` and `MISSED` all count as not
  evaluable; this adds `EXPIRED` to ADR-448's list.
- The root is `/tmp/qf-adr448-cohort-<i>`, created exclusively. There is one run per cohort, never
  rerun, retried or rerooted. A synthetic API refuses that root, its descendants and aliases.
  Right after the receipt is written, the root is copied to
  `docs/evidence/ADR-448/cohort-<i>-evaluation/` and committed, because `/tmp` does not survive a
  reboot.
- **Order on 2027-03-18.** ADR-442 runs first, then ADR-448 cohort 1, back to back. Both are
  recorded.

### 2. Preparation (before the root exists, no price request)

**Environment refusals, never `CANCELLED`.** All of the following raise an error before the root
is created, and can be fixed and rerun inside the window:
- a shallow repository;
- `origin/master` missing or not fetched in this run;
- any git error;
- GitHub unreachable.

Only a defect proven from content writes `CANCELLED`, to
`docs/evidence/ADR-448/cohort-<i>-CANCELLED.json`.

**Sealed on time.**
- `git log --full-history --no-renames --format='%H %ct' origin/master -- <artifact>` must list
  exactly one commit, and that commit must add the file. HEAD's bytes must equal that commit's
  blob.
- **Server-side time.** A push-triggered `CI` run on that commit or a descendant must have
  `createdAt` before `geometry.deadline_utc` and conclusion `success`.
- Committer time is self-attested, so it is recorded but is not the proof.

**Protocol.** The ADR-448 doc at the seal commit must hash to `protocol_sha256`. HEAD's copy is
not compared.

**Rules in force.** START records the sha256 of ADR-448, ADR-449 and ADR-450 at HEAD, and the git
blobs of the evaluator, `cohort_sources` and `cohort_custody`. The final aggregate report diffs
these across cohorts and discloses any non-editorial change.

**Custody inventory.** Each receipt under `docs/evidence/ADR-448/custody/cohort-<i>/` is `usable`
only if all of the following hold:
- exactly one commit on `origin/master` touches its path (same flags as above);
- `cohort_index` matches; `week` matches the file name and falls inside the holding period;
  `module_blob` is a blob of `cohort_custody.py` that exists on `origin/master`;
- `fetched_at_utc` is before a push-triggered `CI` run on that commit or a descendant, and that
  run's `createdAt` is before the window opens (00:00Z on the evaluation day);
- the derived store file `<store_root>/cohort-<i>/<week>.json.gz` exists and its sha256 matches.

Otherwise the receipt is counted as `late`, `corrupt` or `missing`. Store files without a receipt
are counted as `unreceipted`, and lock files without a receipt as `aborted`. None of these are
ever used. Before START, files are hashed only, never decompressed. Each used file's sha256 is
recorded again in the candidate.

### 3. Acquisition (ADR-444 order)

- **Order.** Every sealed eligible name in sealed order, then SPY.
- **Requests.** Each request gets an attempt marker first, then 2 s pacing and one attempt,
  through the yfinance adapter with its default `RetryPolicy`. The window is checked before and
  after each step, exactly as in ADR-444.
- **Bounds.** `[entry date 00:00Z, evaluation day 00:00Z)`, passed to both the adapter and
  DataQualityEngine's `expected_start` / `expected_end`. Never `geometry.entry_utc`, which is
  21:00Z and would put the entry bar out of range.
- **Dates.** Label = `bar.timestamp_utc.astimezone(America/New_York).date()`, matching custody's
  New York stamps. The price is `float(bar.close)`, which is already adjusted, and is never
  multiplied by `adj_factor`.
- **What is written per name, before the next attempt marker.** Either the source file or a
  failure record with its exception class, plus the DataQualityEngine report when bars exist.
- **A window failure for a name** is any of the following. It is recorded, and acquisition
  continues:
  - the provider raises `OSError`, `ValueError` or `KeyError`;
  - the DataQualityEngine report fails;
  - `align` rejects the rows.

  DataQualityEngine errors are structural only (symbol, source, duplicate or out-of-range
  timestamps, fewer than 2 bars). Price anomalies are warnings and never fail a name.
- **SPY is the calendar witness.** SPY uses its window source only. If it fails, or lacks any of
  the 64 sealed labels, the cohort is `UNEVALUABLE`. This is how ADR-448's unscheduled-closure
  rule survives per-name padding.

### 4. Per-name source (ADR-449 §2)

- The window gives adjusted closes per sealed label. Each usable custody file gives `adj_close`
  per label, ordered by week.
- `custody_last_label` is the maximum sealed label present in any name's rows in the latest usable
  file. It is never derived from that file's request bounds, because a one-day vendor lag would
  otherwise mark every live name as stopped.
- **Window failure, name stopped trading** (its last custody label is before
  `custody_last_label`): use custody, as in ADR-449.
- **Window failure, name live in custody** (it reaches `custody_last_label`): this ADR replaces
  ADR-449's cohort-level `UNEVALUABLE` with **stale custody**. The name is held at its latest
  custody close, under three conditions:
  - Its last custody label must be within 10 sessions of the exit label, or the cohort is
    `UNEVALUABLE`.
  - Each stale name's gap in sessions is recorded.
  - Stale-custody names count together with cash-from-entry names against ADR-449's thresholds:
    the cohort is `UNEVALUABLE` if more than 2 selected or more than 5 eligible names are either.
- **Why stale custody.** Under ADR-449's rule, one failed request for a live name ended the whole
  cohort. So every acquisition that closes in the last days before exit, after yfinance has dropped
  the ticker but while custody last saw it trading, would void the cohort, and that biases the
  series against acquired names.
- **Its cost.** One name's error is about σ_d·√gap, roughly 5% for a 7-session gap. Its effect on
  the excess is (1/k − 1/N)·error for a selected name and −error/N for an eligible-only name,
  about 0.05% and 0.01% for cohort 1. The error has mean zero only if the failure is unrelated to
  the return over the gap. A distress delisting is the disclosed exception.
- **Window failure with no custody rows:** cash from entry, counted.
- `cohort_sources.choose` returns the kind of source it chose instead of raising for a live name.
  This change is made test-first.

### 5. Accounts, report and completion (ADR-445 semantics)

- **Values.** Cohort, EW and SPY use `cohort_series_stats.net_value(..., 0.001)`.
- **Candidate contents:**
  - `cohort_net`, `EW_net`, `SPY_net`, the excess (cohort − EW) and the log-ratio excess;
  - source-category counts (`window`, `custody`, `stale-custody`, `cash-from-entry`), split by
    selected and eligible;
  - a histogram of failure classes and the custody inventory counts;
  - per name: the source, the last label, the identity max/min ratio, the failure class and the
    stale gap.
- **Isolation.** The evaluator never reads another cohort's evaluation directory and never
  computes any cross-cohort statistic.
- **Reporting line.** FINDING-370's critical excess and MDE are rescaled to the sealed counts by
  √((1/k − 1/N) / (1/94 − 1/468)). FINDING-370 drew 20% subsets of the 468 ADR-442 names; 94/468
  is its nominal geometry. For cohort 1 (77/382) the factor is 1.104:
  - critical excess 2.19%, or 2.93% at the recent-regime σ;
  - MDE 3.31%, or 4.43% at the recent-regime σ.

  An |excess| below the critical value is reported as "indistinguishable from a random selection
  of the same size".
- **Completion.** An `UNCOMMITTED_ECONOMIC_CANDIDATE` is written durably. Then one clock sample
  is taken. If it is inside the window, a metadata-only `COMPLETE` receipt is written; otherwise
  `INCOMPLETE`. Readers bind the receipt, START and the candidate, as in ADR-445.
- **Custody payloads used are committed** with the evaluation, after the window closes, so the
  source choices can be reproduced without the local store.

## Alternatives considered

- **Call ADR-445's helpers directly.** They are bound to ADR-442's hash, window and root. Editing
  them is forbidden, since they are the peer's and policy-pinned.
- **Keep ADR-449's rule that a failed live name voids the cohort.** It is simpler, but it biases
  the series against late-window acquisitions. Rejected, as explained in §4.
- **Gate on DataQualityEngine for the whole cohort, as ADR-444 does.** A name with fewer than 2
  bars, which is a normal early delisting, would void the cohort. Rejected.
- **Pin each cohort artifact's hash in code.** That needs a code change after every seal. The
  git-history check proves the same fact, a single on-time commit, without one.

## Pre-review record

- **Research.** 10 required changes, all applied:
  - coverage-based `custody_last_label`;
  - a staleness bound and a corrected error formula;
  - server-side CI timestamps;
  - environment refusals instead of `CANCELLED`;
  - custody inventory classes;
  - SPY as the calendar witness;
  - attempt-first, with `EXPIRED` added as not evaluable;
  - candidate contents;
  - FINDING-370 rescaling;
  - pinning the rules in force.
- **Data.** 12 required changes, all applied:
  - shallow-repo and `origin/master` refusals;
  - `--full-history --no-renames` with `--diff-filter=A`;
  - committer time as evidence only;
  - receipt single-commit and field checks;
  - the derived store path, with orphans counted;
  - `[entry 00:00Z, eval 00:00Z)` bounds;
  - New York date mapping, with `close` never re-adjusted;
  - the staleness record;
  - the `choose()` change;
  - closure detection;
  - per-name durability before the next marker;
  - custody re-hash after START.
- **Conflict.** Data asked to derive `custody_last_label` from receipt bounds; research asked to
  derive it from row coverage. Coverage is used, because bounds misclassify every live name after
  a one-day vendor lag.
- **Disclosed.** A late-reported special dividend inside the shared labels can break the 2%
  identity check for a genuine name. It then falls back to older custody, or to the window, rather
  than failing.

## Consequences

- The evaluator can run for each cohort with no code change between cohorts.
- Stale-custody names add a small, symmetric error. They are counted and reported, never silent.
- Window failures no longer stop acquisition. A run therefore always takes the full ~13 minutes
  for 384 requests.

## ADR-448 classification

This changes no score; it is evaluation mechanics only. It cites no return from the ADR-418,
ADR-442 or ADR-448 cohorts.

## How to reverse

Before 2027-03-18, supersede this ADR. Afterwards, an evaluated cohort's result stands under the
rules in force at its evaluation. A rule change applies only to later cohorts and is disclosed.
