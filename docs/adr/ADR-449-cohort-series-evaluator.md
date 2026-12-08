# ADR-449: Evaluator for the ADR-448 cohort series, with blind price custody for delistings

- **Status:** Accepted. Research and data pre-reviews: APPROVE WITH CHANGES, all applied.
  Custody is implemented first, because it is needed from 2026-12-15. The window evaluator waits
  for the peer's ADR-445.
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

## Decision

### 1. Blind price custody (`app/research/cross_sectional/cohort_custody.py`)

- **When it runs.** At most once per ISO week (New York date), from the day after a cohort's entry
  through its exit label. Any autonomous session in a holding week with no receipt for that week
  runs custody **before other work**. A skipped week needs a recorded mechanical cause, as for
  ADR-448's MISSED.
- **Refusals.** Custody refuses to run:
  - before entry + 1 day;
  - after the exit label;
  - a second time in the same ISO week. An exclusive lock file,
    `cohort-<i>/week-<YYYY-Www>.lock`, is created before the first request;
  - with a store path inside the repo.
- **All names or none.** Each run requests every sealed **eligible** name, in sealed order. There
  is no single-name or ad-hoc API. SPY is excluded, because it never delists.
- **Requests.**
  - Each request is a paced per-name `Ticker.history(auto_adjust=False, actions=True)` call,
    with 2 s between calls and one attempt (about 13 minutes per run).
  - Bounds are [entry, now).
  - The raw `Close`, `Adj Close`, `Dividends` and `Stock Splits` are stored. `PriceBar` would drop
    actions and round factors.
  - The raw downloader is a new function; the pinned `yfinance.py` is not edited.
  - A failure on one name is counted, and the run continues.
- **Store.** It lives outside the repo, at `~/.quantforge-custody/adr448/cohort-<i>/`.
  - There is one file per run, `<YYYY-Www>.json.gz`, written at the end.
  - It is gzip with `mtime=0` and deterministic JSON.
  - The write goes to a temp file in the same directory, then fsync, an exclusive `os.link`, and
    an fsync of the directory.
- **Committed receipt.** One file per run, `docs/evidence/ADR-448/custody/cohort-<i>/<YYYY-Www>.json`,
  holding only:
  - the fetch time (UTC) and the request bounds;
  - the git blob hash of the custody module;
  - the yfinance version;
  - the file's sha256;
  - the total requested and failed counts.

  It has **no per-name fields** and no prices.
- **Firewall.** Custody never computes a return, never runs DataQualityEngine (its warnings leak
  price information) and never prints a price. Its exceptions are logged without row content.
  Its import graph excludes `cohort_series_stats`, `prospective_portfolio`, the account code and
  DataQualityEngine, which a test checks.
- **Usable files.** A custody file is usable at evaluation only if its receipt reached
  `origin/master` **before** that cohort's evaluation window opened, and its sha256 verifies.

### 2. The evaluation window

The window follows ADR-444's order and mechanics, as fixed by ADR-445. It is implemented after
ADR-445 lands.

**One source per name, never joined.** The candidate sources are the window fetch and each usable
custody file.
- Each source's own adjusted closes form one consistent basis.
- `net_value` uses only the entry close and the last available close, so the ratio survives a
  later restatement.
- Bars must fall on sealed labels, or the source is rejected for that name.
- A source whose first bar falls after the entry label counts as having no rows.
- A source missing some labels is padded with `None` in label order, and the forward-fill rule
  then applies.

**Identity.** The reference is the earliest usable custody file that has rows for the name. Any
other source must keep its adjusted-close ratio to the reference constant within 2% (max/min ≤
1.02) over shared labels. This holds across splits and dividend restatements, which rescale
history uniformly, but fails for a reused ticker. With no custody rows, the window source is
accepted on the first-bar rule alone.

**Choosing the source.** The choice goes by coverage, never by values. Among identity-valid
sources, use the one whose last label is latest. Ties go to the window, then to the later
custody file.

**A window `OSError` or NaN row** falls back to custody only if custody shows the name had
stopped trading, meaning its last custody bar comes before the latest custody file's last label.
Otherwise the cohort is UNEVALUABLE, as in ADR-444.

**Cash from entry.** A name with no valid source is held as cash from entry. A receipt whose
file is missing or corrupt is counted and never silently skipped. The cohort is **UNEVALUABLE**
if more than 2 selected **or** more than 5 eligible names are held as cash from entry.
- One missed takeover premium of 30% costs about 0.39% in the cohort and 0.08% in EW.
- A missing name tends to be an acquired one, so UNEVALUABLE correlates with good quarters, and
  the bias runs against the cohort. This is disclosed.

### 3. Aggregate

Per cohort, `cohort_series_stats.excess(cohort, eligible, 0.001)` is computed only inside that
cohort's window, and it is published with FINDING-370's context line. `aggregate()` runs once,
after cohort 8.

## Alternatives considered

- **No custody; a missing name is cash from entry.** Simple, but it drops takeover premia in a
  way that biases against the cohort, which is the outcome under test.
- **No custody; a missing name makes the cohort UNEVALUABLE (ADR-442's rule).** At about one M&A
  exit per quarter, most cohorts would become unevaluable, and the 6-of-8 floor would fail.
- **A scheduled workflow that commits prices.** That adds a generated-data writer and puts
  interim prices in the public repo, which invites looking. Rejected.
- **A second vendor for delisted names.** None is available without a key (Polygon is Phase 3+
  and paid).

## Pre-review answers (research-expert and data-engineer; both APPROVE WITH CHANGES, all applied above)

1. **Weekly is enough.** An acquired name trades near its deal price in its final days, so a few
   days of staleness cost well under 0.1%. A dividend paid in the gap is lost; this is disclosed.
2. **Custody covers all eligible names.** Selected-only custody would treat the cohort and EW
   asymmetrically.
3. **Sources are never mixed.** The window is not automatically primary; coverage decides.
4. **A local store outside the repo suffices.** A loss there is an accident, not an
   outcome-driven choice, and it is counted.

Conflict resolved: the data review suggested per-symbol row counts in receipts. The research
review forbade per-name fields, because they reveal which names stopped trading. Receipts carry
totals only.

## Consequences

- Each holding week adds about 13 minutes of paced requests (383 names at 2 s each), and only
  when a session runs.
- The evaluator is a new module that imports ADR-444's helpers and edits no ADR-418, ADR-442 or
  ADR-444 file. It must land, with research and data reviews, before 2027-03-17.
- ADR-448's delisting rule is unchanged. This ADR only specifies where the last close comes from.

## How to reverse

Before any cohort is evaluated, drop custody and fall back to "cash from entry" through a new
ADR. Custody files never change a result except as the declared fallback.
