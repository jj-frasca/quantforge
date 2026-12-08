# ADR-448: A pre-registered series of quarterly prospective quality-value cohorts

- **Status:** Accepted (pre-review and conformance review APPROVE WITH CHANGES, all applied). Seal module implemented in the commit that adds this line.
- **Date:** 2026-12-08
- **Deciders:** Autonomous session 374 under standing autonomy
- **Trigger:** FINDING-370. A single 63-session cohort can tell an excess of about 3% from random
  picking, but the premium being tested is about 1% per quarter.
- **Related:** ADR-418 and ADR-442 (single sealed cohorts; unaffected), ADR-444 (evaluator),
  ADR-447 (score vintage), mission priority 1

## Context

The mission asks for credible, prospective evidence on the quality-value score. A historical
backtest of current scores is forbidden, because the scores are not point-in-time. The
point-in-time historical panel is the peer's (ADR-431).

ADR-418 and ADR-442 are single looks. FINDING-370 measured the spread of a random 20% subset's
63-session excess over EW within a window: σ ≈ 1.2%, or 1.6% in the recent regime. One cohort
cannot separate a literature-sized premium from luck. A series of independent cohorts is the only
prospective route that accumulates evidence.

**Honest power.** FINDING-370's σ is a lower bound on the cohort-to-cohort spread. A tilted
cohort's quarterly excess also varies with the premium itself. With σ_cohort of 2.5–3%
[ASSUMPTION] and n = 8, the standard error is about 0.9–1.1%. The 80%-power detectable mean
excess is then about (t₀.₉₅,₇ + t₀.₈₀,₇) × SE ≈ 2.8 × SE ≈ **2.5–3% per quarter**. That is roughly
10% a year, several times the literature premium. **The series can detect only a strong effect.**
For a weak one, its pre-stated contribution is an upper bound (below). This is written before any
result.

## Decision

### Calendar (fixed now, from NYSE Group's 2025-12-23 release of the 2026–2028 holiday and early-closing calendar)

Each cohort holds 64 closes (63 returns), and each entry close is the previous cohort's exit close.

| # | Entry close | Exit close | Early closes inside (13:00 ET) | Evaluation window (UTC day) |
|---|---|---|---|---|
| 1 | 2026-12-14 | 2027-03-17 | 2026-12-24 | 2027-03-18 |
| 2 | 2027-03-17 | 2027-06-16 | — | 2027-06-17 |
| 3 | 2027-06-16 | 2027-09-16 | — | 2027-09-17 |
| 4 | 2027-09-16 | 2027-12-15 | 2027-11-26 | 2027-12-16 |
| 5 | 2027-12-15 | 2028-03-16 | — | 2028-03-17 |
| 6 | 2028-03-16 | 2028-06-15 | — | 2028-06-16 |
| 7 | 2028-06-15 | 2028-09-15 | 2028-07-03 | 2028-09-18 |
| 8 | 2028-09-15 | 2028-12-14 | 2028-11-24 | 2028-12-15 |

The calendar excludes these holidays:
- **2026:** Dec 25.
- **2027:** Jan 1, Jan 18, Feb 15, Mar 26, May 31, Jun 18, Jul 5, Sep 6, Nov 25, Dec 24.
- **2028:** Jan 17, Feb 21, Apr 14, May 29, Jun 19, Jul 4, Sep 4, Nov 23, Dec 25. New Year's Day
  2028 is not observed.

The evaluation window is the UTC day after exit, or the next weekday when that day falls on a
weekend.

**Unscheduled closure.** If the exchange is closed on a scheduled label (for example a national
day of mourning), that cohort is `UNEVALUABLE`. The table above is never shifted, so later
cohorts keep their published dates.

### Seal (per cohort)

- **Seal window and deadline.** The window opens at the close of the 5th trading session before
  the entry day, and the seal must exist by **09:30 America/New_York on the entry day**. This is
  DST-aware: 14:30Z in winter, 13:30Z in summer. The seal commit must be on master with green CI
  by then.
- **Qualifying pool, first passing in creation order.** Qualifying runs are `Fundamental sweep
  (sharded)` runs created inside the seal window, whose head descends from **`a34d9ee78`**
  (ADR-447) and from the head of the run that sealed the previous cohort. Take the master pool
  commits those runs published, in creation order. The first one that passes the refusals below is
  used. A refusal moves on to the next commit; any other error stops the seal.
- **Refusals:**
  1. more than 5 unpriced roster rows (ADR-442 amendment 1);
  2. any scored roster row whose `valuation_policy` differs from the cohort's declared policy;
  3. any scored row whose normalized SIC starts with "6" (the ADR-447 check).
- **Selection:** ADR-418's rule. The roster is `data/universes/sp500.txt` at the pool commit.
  Eligible rows have a non-null `combined_score`. Take ceil(n/5) by combined score descending,
  ties by CIK then symbol. A new `cohort_series.select` takes the policy as a parameter. A test
  shows it equals ADR-442's `select` on ADR-441 pools.
- **Mechanical vintage record.** The artifact records:
  - the pool commit and the producing run (id, head SHA);
  - the roster hash;
  - the sha256 of each **scoring path**: `backend/app/data/fundamentals.py`,
    `backend/app/data/flow_facts.py`, every `backend/app/research/fundamentals/*.py`, every
    `backend/app/research/valuation/*.py`, `backend/scripts/fundamental_sweep.py` and
    `backend/scripts/consolidate_fundamentals.py`, read with `git show <run head>:path`;
  - the eligible list, the selected list, and turnover against the previous cohort's selection.
- **Chain.** Cohort *i* is refused unless every cohort 1..*i*−1 has either a sealed artifact or a
  `MISSED` marker. A cohort past its deadline can never be sealed.
- **MISSED, only for a mechanical failure.** Any session that runs inside an open seal window must
  attempt the seal before any other work. `MISSED` is allowed only with a recorded mechanical cause:
  - no session ran inside the window;
  - no qualifying run;
  - every qualifying commit was refused;
  - CI was red past the deadline.

  The marker `docs/evidence/ADR-448/cohort-<i>-MISSED.json` states the cause with receipts.
  Choosing not to seal for any other reason is a protocol breach. It ends the series as `VOIDED`.

### Account and delisting rule

- **Account:** equal-dollar entry, 10 bp per side, buy-and-hold to the exit close. The controls are
  the equally funded eligible universe (EW), SPY and cash.
- **Delisting and missing closes**, the same rule for the cohort and for EW:
  - a missing close on any label is forward-filled from that name's last available adjusted
    close, so a name that stops trading (merger, delisting) is held as cash at its last close;
  - a name with no close at or before entry is held as cash from entry;
  - the exit cost applies at the forward-filled value.

  This replaces ADR-442's all-64-closes rule for the series, because over 8 quarters an M&A exit is
  near certain.
- **CANCELLED** means a documented protocol or data defect found after sealing. It counts as not
  evaluable. A cancelled cohort is never resealed.
- **Evaluation:** per cohort, a series evaluator implements the mechanics of ADR-444: 2 s pacing,
  attempt markers and a single window. It needs its own ADR and both reviews before 2027-03-17.

### The single aggregate test (one trial)

- **Statistic:** the mean over evaluable cohorts of `cohort_net − EW_net` (simple returns over 63
  sessions).
- **p-value:** an exact one-sided **sign-flip randomization test** of that mean. It uses all 2ⁿ
  sign assignments and gives p = the share with a mean ≥ the observed one. PASS if p ≤ 0.05. The
  smallest attainable p is 1/64 for n = 6, 1/128 for n = 7 and 1/256 for n = 8, so each n can reach
  0.05.
- **Pre-stated outputs:**
  - the mean;
  - the p-value;
  - the one-sided 95% upper bound on the mean, from inverting the same sign-flip test (the
    "bound a weak effect" output);
  - the one-sample t and its p (descriptive);
  - the log-ratio excess (descriptive);
  - the mean excess over SPY and the hit rate against EW (descriptive).
- **Run once**, after cohort 8's evaluation window (2028-12-15).
- **INCONCLUSIVE** if fewer than 6 cohorts are evaluable. MISSED, UNEVALUABLE, CANCELLED and
  INCOMPLETE do not count as evaluable.
- **No interim statistic.** Each cohort's own excess is published when it is evaluated, with
  FINDING-370's context line. No running mean, p or t over cohorts is computed or published
  before the final look. Doing so voids the test, which is then recorded as voided.

### Score changes during the series

- **Allowed (data-correctness):** fixes to parsing, period or tag selection, identity, units,
  price coverage, and guards that withhold values on a detected **data defect**. ADR-436, 437,
  438, 439, 440 and 443 are of this kind.
- **Ends the series** (`ENDED_BY_SPEC_CHANGE`): any change to a formula, weight, leg, component
  or scope of the score. ADR-441, 446 and 447 are of this kind. A new series may then be
  registered under its own ADR. The sealed cohorts already in hand are evaluated descriptively.
- Every score-changing ADR during the series must classify itself under these rules. It must
  also state that it cites no return of this series, ADR-418 or ADR-442.
- The final report diffs consecutive cohorts' scoring-path hashes, and an unexplained hash
  change must be resolved in the report. This also catches unrecorded drift and edits by the peer.

## Trial accounting

- **Prior selection, disclosed and never reset:** ADR-414..416 (hunts), ADR-417 (UNEVALUABLE),
  ADR-418 (pending), ADR-441's specification trial, ADR-442 (pending), and ADR-446/447 (score
  changes chosen after inspecting scores, citing no returns).
- **The series is one trial**: the aggregate test. Per-cohort outputs are descriptive.
- **Cohort 1 and ADR-442** share the same calendar and overlap heavily in names, and they are
  evaluated on the same day. They are **one correlated observation, never two confirmations**.
  ADR-418 overlaps both in calendar until 2027-02-10.
- **Independence:** the cohorts' return intervals are disjoint; sharing a boundary close does not
  correlate them. Overlapping holdings and persistent factor exposure can still give a small
  positive autocorrelation of excess, which would inflate the test's size, and n = 8 is too small
  to correct for it (HAC). This is disclosed. Inference is about the premium in 2027–28, one
  regime, not its long-run mean.

## Alternatives considered

- **Freeze the scoring code for 2 years.** Rejected. Known data defects would stay. The
  data-correctness / spec split above keeps the hypothesis fixed and lets data fixes through.
- **Monthly 21-session cohorts.** About the same power over the calendar, but 3× the seals and
  3× the miss exposure.
- **Overlapping monthly-start cohorts.** They need HAC errors and add little independent
  information.
- **One-sample t as the primary test.** At n ≈ 8 its size depends on skew. The sign-flip test is
  exact under a symmetric null. A bootstrap under-covers at this n, and a sign test needs 7 of 8.
- **Include ADR-442 as cohort 1.** Rejected. Its vintage predates ADR-447 (it includes financials)
  and it is registered as a single look.
- **A scheduled workflow that seals automatically.** Deferred. It would add a new generated-data
  writer. The MISSED-only-on-mechanical-failure rule and the attempt-first rule cover the
  discretion risk for now.

## Consequences

- About 2 years of quarterly seals, each of which a session can do in minutes once the module
  exists. The `RUNNING_STATE.md` DATED block lists every seal window and evaluation day.
- Implementation, with tests first:
  - `app/research/cross_sectional/cohort_series.py`, covering calendar, deadline, qualifying runs,
    first-passing commit, refusals, select, vintage record, chain, turnover, exclusive and
    byte-stable output, and an import graph free of price code;
  - `scripts/seal_cohort_series.py <i>`.

  No ADR-418 or ADR-442 file is edited.

## How to reverse

Stop sealing and record the series as `ABANDONED` with its reason, which counts as a trial with
no test. Sealed cohorts are still evaluated descriptively, and a sealed cohort is never edited.

## Review

Pre-implementation review by research-expert: **APPROVE WITH CHANGES**, all applied.
1. A delisting and missing-close rule, and a definition of CANCELLED.
2. A DST-aware 09:30 New York deadline.
3. Honest power: t critical values and a cohort-level σ assumption. The upper bound is a
   pre-stated output.
4. The exact sign-flip test as primary; t and log returns descriptive.
5. Changes during the series restricted to data-correctness; spec changes end the series; a
   mechanical vintage record with path hashes.
6. MISSED only on a mechanical failure, an attempt-first rule, and a chain check.
7. The first passing qualifying commit in creation order.
8. A parameterised select with an equivalence test and the SIC-6 refusal.
9. All 8 dates published from the cited NYSE calendar, plus an unscheduled-closure rule.
10. A trial-accounting section.

**Implementation conformance review** (research-expert): **APPROVE WITH CHANGES**, all applied.
1. **Blocker:** run attribution now uses every run still active when the window opens
   (`window_runs`, keyed on `updatedAt`). A run created before the window can publish after it
   opens; such a run is attributed correctly and is then rejected by `qualifies` on `createdAt`.
2. Ancestry and turnover use the highest **sealed** earlier cohort. The artifact records it as
   `previous_cohort_index`.
3. Existing seals and markers are read from both `HEAD` and `origin/master`. The seal refuses if
   `HEAD` is not on `origin/master`, and the protocol is compared with `origin/master`.
4. The clock is checked again just before the exclusive write.
5. An unresolvable ancestry (git exit 128) is an error, not a skip.
6. A missing fixed scoring path is an error.
7. The evaluation day is recorded in `geometry`.
8. `gh run list --branch master` is used.
9. Candidates are sorted by run `createdAt`.
10. A test checks that a scored SIC-6 row outside the roster refuses the pool.

The reviewer's in-memory check, with nothing written: for cohort 1, 8cf0ea205 is refused, and
12073aeb8 passes with 382 eligible names and 77 selected. These are counts only; no rank was
inspected.
