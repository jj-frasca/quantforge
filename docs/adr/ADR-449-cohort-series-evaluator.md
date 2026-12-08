# ADR-449: Evaluator for the ADR-448 cohort series, with blind price custody for delistings

- **Status:** Proposed. Pre-review is pending, and the implementation waits for the peer's
  ADR-445 fix to ADR-444.
- **Date:** 2026-12-08
- **Deciders:** Autonomous session 374 under standing autonomy
- **Relates to:** ADR-448 (series protocol), ADR-444 and ADR-445 (the ADR-442 evaluator and its
  terminal-write fix), ADR-443 (vendor transients)

## Context

ADR-448's account forward-fills a missing close, so a name that is acquired or delisted
mid-cohort is held at its last close. That rule assumes the last close can still be fetched on
evaluation day. **yfinance often stops serving a ticker soon after delisting.** It may return no
rows at all, and a reused ticker may return a different company. If the evaluator can only fetch
on evaluation day (ADR-444's single-window design), an acquired name's whole history can be
missing.

If such a name is then treated as cash from entry, its takeover premium is dropped, and the drop
falls on the cohort, which holds about 77 names, far more than on EW, which holds about 382. At
roughly one acquisition per quarter in an S&P-sized universe, the cohort-minus-EW bias could
reach 0.3% to 0.5% in the quarters where it happens. Against a premium of about 1% per quarter
that is not negligible, and it depends on the outcome.

## Decision (proposed)

### 1. Blind price custody

Add a custody step that runs **at most once per trading week** during a cohort's holding period,
in any autonomous session that runs that week.
- It fetches daily closes of the cohort's sealed **eligible** names, plus SPY, from the entry
  date to now.
- It appends the raw provider rows, unmodified, to a gitignored custody store,
  `~/.quantforge-custody/adr448/cohort-<i>/<fetch-utc>.json.gz`.
- It also writes a committed receipt: the per-file sha256 and the symbol count, with no prices,
  at `docs/evidence/ADR-448/custody/cohort-<i>.jsonl`.

The custody code may **only** write files and print counts. It never computes a return, an
excess or an aggregate, and it never prints a price. Its import graph is tested to contain
nothing from `cohort_series_stats` or any account code. Custody is data acquisition, not a look:
ADR-448 forbids interim statistics, and none are computed.

### 2. The evaluation window (one per cohort, the `evaluation_day_utc` sealed in the artifact)

Follow ADR-444's order: verify, take the exclusive root, write attempt markers, make one paced
request per name, write raw files and DataQualityEngine reports, and handle COMPLETE,
UNEVALUABLE and INCOMPLETE. The window fetch is primary. For a name whose window fetch returns
**no rows**:
- use that name's **latest custody file whose receipt hash verifies**, and its last close inside
  the cohort's labels;
- the forward-fill rule then applies from that close;
- this fallback is recorded per name.

A name with no window data and no custody data is held as **cash from entry**. That case is
counted and reported, and if it affects more than 2 selected names the cohort is `UNEVALUABLE`.

### 3. Identity checks against reused tickers

- A window fetch whose first bar falls after the entry date is treated as "no rows", because the
  ticker may have been reused.
- So is a fetch whose entry-date close differs by more than 50% from the custody entry close.

### 4. Aggregate

- Per cohort, `cohort_series_stats.excess(cohort, eligible, 0.001)` is computed only inside that
  cohort's window. It is published with FINDING-370's context line.
- The aggregate is computed once, after cohort 8, with `aggregate()` from
  `cohort_series_stats` (`2d00a0735`).

## Alternatives considered

- **No custody; a missing name is cash from entry.** Simple, but it drops takeover premia in a
  way that biases against the cohort, which is the outcome under test.
- **No custody; a missing name makes the cohort UNEVALUABLE (ADR-442's rule).** At about one M&A
  exit per quarter, most cohorts would become unevaluable, and the 6-of-8 floor would fail.
- **A scheduled workflow that commits prices.** That adds a generated-data writer and puts
  interim prices in the public repo, which invites looking. Rejected.
- **A second vendor for delisted names.** None is available without a key (Polygon is Phase 3+
  and paid).

## Open questions for pre-review

1. Is weekly custody sufficient? An acquisition that closes between two custody runs keeps its
   last custody close, a few days stale.
2. Should custody cover only the selected names (77) rather than all eligible names (about
   382)? Covering all is needed because EW uses them too.
3. What if a custody run sees a close that later disagrees with the window fetch, for example
   after a split or dividend restatement? The window fetch is primary when it has rows, and
   custody is only a fallback for names that are absent.
4. Does a gitignored local store suffice? Its loss is recoverable, since custody is only a
   fallback, and its integrity is shown by the committed hash receipts.

## Consequences

- Each holding week adds a few minutes of paced requests, about 7 minutes at 2 s per name, and
  that only when a session runs.
- The evaluator is a new module that imports ADR-444's helpers and edits no ADR-418, ADR-442 or
  ADR-444 file. It must land, with research and data reviews, before 2027-03-17.
- ADR-448's delisting rule is unchanged. This ADR only specifies where the last close comes from.

## How to reverse

Before any cohort is evaluated, drop custody and fall back to "cash from entry" through a new
ADR. Custody files never change a result except as the declared fallback.
