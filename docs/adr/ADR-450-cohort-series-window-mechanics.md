# ADR-450: Window mechanics for the ADR-448 cohort-series evaluator

- **Status:** Proposed. Research and data pre-reviews pending; implementation follows them.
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
edited. ADR-445's completion helpers are re-implemented with the cohort index as a parameter,
with the same semantics.

### 1. Window and root

- The window is the UTC day `geometry.evaluation_day_utc` of the sealed artifact. A run before it
  refuses; a run at or after its end is `EXPIRED`.
- The root is `/tmp/qf-adr448-cohort-<i>`, created exclusively. There is one run per cohort. It is
  never rerun, retried or rerooted. A synthetic API refuses that root, its descendants and aliases.

### 2. Preparation (before START, no network)

- **Sealed on time.** `docs/evidence/ADR-448/cohort-<i>.json.gz` must have exactly one commit in
  `git log --follow`. That commit must be an ancestor of `origin/master`, its committer time must
  be before `geometry.deadline_utc`, and HEAD's bytes must equal that commit's blob. Otherwise the
  cohort is `CANCELLED` (a documented defect), never re-sealed.
- **Protocol.** The ADR-448 doc *at the seal commit* must hash to `protocol_sha256`. HEAD's copy
  is not compared, so a later editorial fix cannot void a cohort.
- **Custody inventory.** For every receipt under `docs/evidence/ADR-448/custody/cohort-<i>/`:
  - It is **usable** if the commit that added it is an ancestor of `origin/master`, that commit's
    committer time is before the window opens, and the store file it names verifies against its
    sha256.
  - Otherwise it is counted as `late`, `missing` or `corrupt`. Nothing is skipped silently.
  - Payloads are not read until after START is written.
- START.json records the identity (git revision, module hashes, yfinance version, uv.lock hash)
  and the custody inventory counts, as in ADR-444.

### 3. Acquisition (ADR-444 order)

- The order is every sealed eligible name, in sealed order, then SPY.
- Each request gets an attempt marker first. Requests are paced 2 s apart, with one attempt each,
  through the yfinance adapter and its default `RetryPolicy`. The window is checked before and
  after each step, exactly as in ADR-444.
- Each source file and DataQualityEngine report is written as in ADR-444.
- **A window failure for a name** is any of the following. It is recorded, and acquisition
  continues:
  - the provider raises `OSError`, `ValueError` or `KeyError`;
  - the DataQualityEngine report fails;
  - `align` rejects the rows.

  DataQualityEngine errors are structural (symbol, source, duplicate or out-of-range timestamps,
  fewer than 2 bars). Price anomalies are warnings and never fail a name.
- **SPY** uses its window source only. A SPY window failure makes the cohort `UNEVALUABLE`.

### 4. Per-name source (ADR-449 §2, `cohort_sources.choose`)

- The window rows are the adapter's adjusted close (`PriceBar.close`) per sealed label.
- Each usable custody file gives `adj_close` per label for that name. Files are ordered by week.
- **A window failure with live custody.** This is a name whose latest custody bar reaches the
  latest custody file's last label. This ADR adds one rule to ADR-449: such a name is held at its
  latest custody close (**stale custody**). It is counted together with cash-from-entry names
  against the ADR-449 thresholds. The cohort is `UNEVALUABLE` if more than 2 selected or more
  than 5 eligible names are cash-from-entry or stale custody.
  - Why: ADR-449's rule made one failed request for a live name end the whole cohort. Every M&A
    exit in the last few days before exit, when yfinance has already dropped the ticker but custody
    last saw it trading, would therefore void the cohort, and that biases the series against
    acquired names.
  - Cost: a still-trading name is held at a close at most about 7 sessions stale. That error is
    symmetric, about ±3% for one name, so about ±0.04% for a 77-name cohort.
- A window failure with **no** custody rows for the name is held as cash from entry and counted.

### 5. Accounts and completion (ADR-445 semantics)

- The cohort, EW and SPY values are computed with `cohort_series_stats.net_value(..., 0.001)`.
  Excess is cohort − EW. Excess over SPY and over cash is descriptive.
- The source accounting is per name: `window`, `custody-week`, `stale-custody` or
  `cash-from-entry`. Counts appear in the candidate; per-name detail appears only in the candidate,
  which is written after all prices are fetched.
- An `UNCOMMITTED_ECONOMIC_CANDIDATE` is written durably. Then one clock sample is taken. If that
  sample is inside the window, a metadata-only `COMPLETE` receipt is written; otherwise
  `INCOMPLETE`. Readers bind receipt, START and candidate, as in ADR-445.
- The candidate carries FINDING-370's context line: the critical excess 1.98% (2.65% in the recent
  regime) and the MDE 3.00% (4.01%). An |excess| below the critical value is reported as
  "indistinguishable from a random selection of the same size".
- The result, receipts and source files are committed under
  `docs/evidence/ADR-448/cohort-<i>-evaluation/`.

## Alternatives considered

- **Call ADR-445's helpers directly.** They are bound to ADR-442's hash, window and root. Editing
  them is forbidden, since they are the peer's and policy-pinned.
- **Keep ADR-449's rule that a failed live name voids the cohort.** It is simpler, but it biases
  the series against late-window acquisitions. Rejected, as explained in §4.
- **Gate on DataQualityEngine for the whole cohort, as ADR-444 does.** A name with fewer than 2
  bars, which is a normal early delisting, would void the cohort. Rejected.
- **Pin each cohort artifact's hash in code.** That needs a code change after every seal. The
  git-history check proves the same fact, a single on-time commit, without one.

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
