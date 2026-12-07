# FINDING-358 pre-registered premise re-check on a fresh sample

Frozen and committed before any fetch for this study (autonomous Claude session #370,
2026-12-07). It implements the three requirements FINDING-357 set for a retry. The runner
is `runner.py` beside this file.

## Question (unchanged from FINDING-357)

For the same annual period, is 10-K EPS filed before a split's ex-date in the pre-split
basis relative to EPS filed on or after it? This is ADR-429's premise.

## Sample (fresh, never inspected by FINDING-356/357)

1. `data/fundamentals_pool.json` pinned at `git show a41767414:`, records with non-null
   `combined_score`.
2. Exclude the ADR-418 `full_roster` (`.` normalized to `-`), every issuer sharing a CIK with
   it (SEC live ticker map plus pool CIKs), every ticker containing `-`, and every symbol in
   FINDING-356's `sample` (150 names, the source of FINDING-357's 36).
3. Order by `sha256(symbol)`; take the first 450. Fetch each one's full yfinance split
   history (`period="max"`) and keep the symbols with at least one **clean split** (defined
   below). No redraw. The size 450 is set so that, at FINDING-356's ~24% splitter rate, about 100
   symbols carry a split. Company facts are fetched by the pinned pool record's `cik`.

## Clean splits (excludes spin-off adjustments like FINDING-357's FMC case)

A yfinance `Stock Splits` ratio `r` is clean if `r` or `1/r` is within 0.5% of `p/q` for
integers `1 ≤ q ≤ 4`, `1 ≤ p ≤ 1000`, and `|r − 1| > 0.1`. Only clean splits are evaluated,
and only clean splits enter the expected ratio `R`. A pair with a non-clean yfinance event
between its two filings is excluded and counted separately, once per pair.

This arithmetic filter **replaces** the EDGAR cross-check FINDING-357 prescribed, and it is
weaker. Simple fractions cover about 7–10% of ratios in [1.1, 2], about 60% near 10, and
almost all above about 50, so it rejects FMC-like ratios but excludes little among large
reverse splits. As a non-gating diagnostic, every issuer's EDGAR
`StockholdersEquityNoteStockSplitConversionRatio1` values are recorded.

## Pairs (as FINDING-357, deduplicated)

EPS = the first of `EarningsPerShareDiluted` / `EarningsPerShareBasic` with annual (300–400
day) 10-K-family `USD/shares` rows. For each clean split and each period ending before its
ex-date: `before` = the latest row filed before the ex-date, `after` = the earliest filed on
or after it. Both must be nonzero and have the same sign, with `|after| ≥ 0.05`. `R` is the
product of clean ratios with ex-date in `(before.filed, after.filed]`. Each `(symbol,
period, before accession, after accession)` is counted **once**.

## Classification (robust to restatement noise)

With `q = before/after` and `h = |ln R| / 2`, a pair is:
- **restated** if `|ln q − ln R| < h`;
- **unrestated** if `|ln q| < h`;
- **other** otherwise. This counts against SUPPORTED, so far-off values cannot pass.

## Pre-stated reading

**INCONCLUSIVE** if there are fewer than 20 pairs, fewer than 8 distinct issuers, or fetch
failures above 10% of symbols with a clean split.
Otherwise **SUPPORTED** if at least 90% of pairs are restated **and** at least 90% of issuers
have more than half their pairs restated. Else **NOT_SUPPORTED**. On SUPPORTED,
ADR-429 may be revised to price only clean splits and then implemented, tests first, with
review. Zero economic trials, returns or gates. Failures are reported and not counted.

## Review

Pre-run research review: APPROVE WITH CHANGES. Applied before the freeze commit:
- three-class half-log-distance criterion (the first draft checked direction only);
- disclosure that the clean-split filter replaces the EDGAR cross-check, with the EDGAR
  split-ratio tag recorded as a diagnostic;
- failure gate;
- `cik` taken from the pinned pool;
- deduplicated exclusion count;
- the reason for the sample size.

The reviewer judged the stricter 90% thresholds and issuer-level counting to be principled
(they fix FINDING-357's SRTM triple-count), not tuned. The designer had seen FINDING-357's
results before writing this contract.
