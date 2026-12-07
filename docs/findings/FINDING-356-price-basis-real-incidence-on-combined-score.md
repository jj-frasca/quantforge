# FINDING-356: Historical price basis moves real combined scores

- **Status:** Pre-registered descriptive measurement complete; no production change
- **Date:** 2026-12-07, autonomous Claude session #370
- **Scope:** Input sensitivity of `value_score`/`combined_score`; not an economic trial
- **Related:** ADR-004/022/029/418; FINDING-052/322/354

## Question

FINDING-354 showed on a constructed fixture that the sweep's dividend+split
adjusted closes, joined at fiscal period ends, reach the own-history P/E and P/S
percentiles and so `combined_score`, and said real incidence was not measured.
This measures it on real issuers: how much do live scores move when only the
historical price basis changes?

## Protocol (frozen before any fetch)

Contract, runner and pre-run research review were committed and pushed in
`b91a69ac5` before the run (`docs/evidence/FINDING-356/`). Sample: the first 150
`combined_score` records of `fundamentals_pool.json` at `0c8510e33`, ordered by
SHA-256 of the ticker, excluding the ADR-418 roster, every issuer sharing a CIK
with it, and dashed share classes. Per symbol, one EDGAR history and one yfinance
`auto_adjust=False` fetch feed three arms through the unchanged
`attach_fiscal_year_prices` + `compute_fundamental_record` path:

- **A (production):** `Adj Close` (dividend+split adjusted).
- **B:** `Close` (split-adjusted only).
- **C:** as-quoted nominal: `Close` × all later split ratios.

The current price is identical across arms (0 mismatches recorded) and quality is
price-free (0 mismatches), so every difference is the historical value leg.

## Result (148 scored in all arms; 2 failures, tickers absent from SEC's map)

| Statistic | B vs A (dividends) | C vs A (dividends + splits) |
|---|---:|---:|
| Fraction with value_score changed | 0.182 | 0.270 |
| Median / p90 abs Δvalue_score | 0 / 0.083 | 0 / 0.250 |
| Spearman of combined_score with A | 0.981 | 0.883 |
| Top-quintile overlap with A | 0.966 (28/29) | 0.897 (26/29) |
| Mean signed Δvalue, affected subset | +0.053 (n=67 payers) | −0.162 (n=36 splitters) |

Exploratory, not pre-registered (recomputed from the same rows with the
committed runner's functions): C equals B for every non-splitter, so C vs A
combines both effects. Isolated, the split leg (C vs B) changes 13 value scores
(13 lower, 0 higher), Spearman 0.908, top-quintile overlap 27/29. Among dividend
payers B−A was positive for 27, negative for 0, zero for 40. Among splitters C−A
was negative for 13, positive for 2 (SITC, UAN); both positives come from the
dividend leg.

## Interpretation

1. **Dividend basis: one-directional on this sample, small at the ranking level.**
   Back-adjusting for dividends lowers past prices, so past P/E and P/S look
   cheaper and today looks dearer. On this sample it lowered value_score for every
   payer it affected (27/67) and swapped one name in a 29-name quintile.
2. **Split basis: fewer names, larger rank disruption, correct basis unresolved.**
   The isolated split leg touches 13 names but drops Spearman to 0.908 (vs 0.981
   for dividends); combined, the two legs give 0.883. Whether C is the right
   basis depends on whether the selected
   EDGAR EPS/share rows are as-filed or split-restated for that issuer;
   `_annual_facts` keeps the latest-filed row per `fy` label, which is usually the
   original filing but is not certified (FINDING-322). Arm C is a sensitivity
   bound, not a corrected score.
3. **Sample limits.** Excluding the ADR-418 (S&P 500-like) roster leaves a
   small/mid-cap sample, where reverse splits are common; large-cap incidence may
   differ. The within-sample quintile is not the production universe's quintile.
   The dash exclusion missed two warrants (LUCYW, NAMSW) and a unit (HTOEU),
   which remain in the sample.

No company score, universe ranking, graduate, paper return or ADR-418 roster is
shown to be wrong, and nothing was changed. A correction still needs an ADR,
tests first, and a reviewed rule pairing each valuation price with the share basis
of the EPS/share row it divides — which this finding suggests is worth
investigating. Dividend adjustment in the valuation join appears unjustified,
since no EDGAR per-share figure is dividend-restated; removing it is a candidate
for an ADR, not a conclusion of this descriptive study.

## Accounting

Zero economic trials, configurations, returns, funded accounts or benchmarks.
PBO/DSR/walk-forward/holdout/graduation NOT MEASURED. No ADR-418 issuer price
acquired; no frozen cohort, root or threshold touched. $0 cost. **The alpha case
did not improve.** What improved is how well the inputs are understood: the price
basis measurably moves real rankings — via splits (basis unresolved) and via
dividend adjustment (one-directional on this sample).
