# FINDING-361 pre-registered measurement: does first-matching revenue tag freeze live histories?

This protocol was frozen and committed before any company-facts fetch for this study, in
autonomous Claude session #372 on 2026-12-07. The runner is `runner.py` beside this file.

## Question

`_selected_flow_rows` returns rows only from the **first** tag in `_REVENUE_TAGS`
(`RevenueFromContractWithCustomerExcludingAssessedTax`, `Revenues`, `SalesRevenueNet`) that has
any FY 10-K rows. A filer that reported under one tag and later switched to another keeps the
old tag's series. Its latest fiscal year then freezes, and current prices are valued against
fundamentals that are years old.

In the pool at `927ac973c`, 554 rows have a latest fiscal year of 2023 or earlier, and 41 of
them are in the combined-score top quintile. They include active filers such as PYPL (2019),
WYNN (2018) and HAL (2010). That is the exploratory motivation. This study measures whether the
cause is tag switching, and whether a per-year merge across tags is a safe repair.

## Sample (fresh, never inspected)

The ordering is the same frozen one as FINDING-358/359/360: `data/fundamentals_pool.json` at
`git show a41767414:`, non-null `combined_score`, the ADR-418 roster and its CIKs excluded,
dashed tickers and FINDING-356's 150 names excluded, sorted by `sha256(symbol)`.
- FINDING-358 used positions 0–449.
- FINDING-359 used 450–849.
- FINDING-360 used 850–1249.
- **This study uses positions 1250–1649 (400 names).**

Before any fetch, the runner aborts unless the three earlier slices equal their recorded
samples. It prints the new list's SHA-256 and records it in `result.json`. The list is fixed by
the ordering, so it cannot be redrawn.

## Measurement

The production `_annual_facts` row selection is used per tag, unchanged, with the pool CIK
pinned. For each name:
- **current:** latest `fy` under the first-matching-tag rule, which is production behaviour.
- **merged:** latest `fy` when each fiscal year takes its value from the first tag in
  `_REVENUE_TAGS` order that has that year.
- **advanced:** `merged > current`.
- **boundaries:** for each advanced name, every adjacent pair of merged years after `current`
  whose tags differ. A boundary is **checkable** only when all of these hold:
  - the two fiscal years are consecutive;
  - both rows last 350–380 days (`start` → `end`);
  - their `end` dates are 350–380 days apart;
  - the prior value is positive;
  - the ratio is not within 1e-9 of 1.0. A ratio of exactly 1.0 is flagged `identical`, because
    it may be a comparative-period row (FINDING-322).

  A checkable boundary is **smooth** if `0.5 ≤ rev[y]/rev[y−1] ≤ 2`. A name is smooth only if
  **all** its checkable boundaries are. This gate catches gross scope or scale errors only. A
  tighter band, 0.8–1.25, is **reported only**. If the result is SUPPORTED, the repair ADR must
  address that finer tag-definition difference, such as excise or interest income.

Also reported: names with `current ≤ 2023` and the share of them that are advanced. That share
is the fraction of stale rows explained by tag switching.

## Decision rule

- **INCONCLUSIVE** if fewer than 10 advanced names, or fewer than 10 advanced names with at least
  one checkable boundary.
- **SUPPORTED** if both of these hold:
  - at least 90% of names with a checkable boundary are smooth;
  - at least 50% of `current ≤ 2023` names are advanced, so tag switching is a main cause of
    staleness.

  An ADR will then propose a per-year tag merge in `_selected_flow_rows`, with tests first and
  review. It will record the selected tag per year, as `SelectedFlowFact` already does.
- **NOT_SUPPORTED** otherwise. No parser change. Staleness would instead need a
  latest-year-age guard, under its own ADR.

Pre-run review (research-expert, APPROVE WITH CHANGES) has been applied:
- duration and end-gap checkability,
- flagging of identical ratios,
- all switches checked, at name level,
- the reported-only tight band,
- an assertion that the sample has 400 names.

The stale denominator includes acquired, delisted and 20-F filers, which biases the result
toward NOT_SUPPORTED. Fetch failures are reported and not counted. Zero economic trials, returns or gates.

## Amendment 1 (runner defect, before any outcome was observed)

The first run, `result-run1-runner-bug.json.gz`, failed on all 400 names with the same
`ValueError: too many values to unpack`, raised before any classification.

The cause: when the pre-run review changes were applied, the merged series values became
dicts. One summary line in `main` still unpacked them as `(tag, value)` tuples.

The fix changes only that line, to `sorted({v["tag"] for v in merged.values()})`. It was
smoke-tested on a synthetic two-tag history. The protocol, sample, thresholds and decision rule
are unchanged. No revenue series, boundary or verdict was computed or inspected in run 1. This
amendment is committed before run 2.
