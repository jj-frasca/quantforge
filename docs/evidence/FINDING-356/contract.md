# FINDING-356 pre-registered measurement contract

Frozen and committed **before** any EDGAR or price fetch for this study
(autonomous Claude session #370, 2026-12-07). The runner is `runner.py` beside
this file; its hash at freeze is recorded in the commit that adds this contract.

## Question

FINDING-354 demonstrated, on one constructed fixture, that the sweep's
dividend+split-adjusted historical closes reach the own-history P/E and P/S
percentiles and hence `value_score`/`combined_score`, and stated that real
incidence was NOT measured. This study measures real incidence on a fixed
sample: how much do actual live-source scores move when only the historical
price basis joined at each fiscal period end changes?

Separately, `_annual_facts` keeps the latest-filed row per reported `fy` label,
and those 10-K rows are usually the original-period filings, so EPS and diluted
shares are commonly in the as-filed share basis, while yfinance `Close` is
split-adjusted. That second mismatch is measured by arm C.

## Sample (fixed before fetching)

1. `data/fundamentals_pool.json` pinned at `git show 0c8510e33:` (its SHA256 and
   the roster's are recorded in `result.json`).
2. Keep records with non-null `combined_score`.
3. Exclude every symbol in `docs/evidence/ADR-418/cohort.json.gz` `full_roster`
   (503 names, `.` normalized to `-`) AND every pool symbol sharing a CIK with
   a roster member, using SEC's live ticker→CIK map fetched at run start (hash
   recorded) plus pool CIKs, so no ADR-418 issuer price is acquired (its
   no-interim-look rule). Also exclude every ticker containing `-` (preferred,
   warrant or secondary share classes, whose quote is not in common EPS basis).
4. Order by `sha256(symbol.encode()).hexdigest()` ascending; take the first 150.

No replacement, redraw or extension. Fetch failures (including non-finite or
non-positive vendor closes, recorded explicitly) are reported and excluded.
Each row records all three arms' current price and flags any relative mismatch
above 1e-9. Rows are written before summarizing.

## Arms (same EDGAR history fetch, same yfinance fetch per symbol)

yfinance `Ticker.history(start=min period_end, end=now, auto_adjust=False,
actions=True)`; history from `SecEdgarFundamentalsSource.fetch_history`.

- **A (production):** `Adj Close` at each period end (dividend+split adjusted),
  current price = last `Adj Close`. Mirrors `scripts/fundamental_sweep.py`.
- **B (dividend-unadjusted):** `Close` (split-adjusted only).
- **C (as-quoted nominal):** `Close` multiplied by the product of all
  `Stock Splits` ratios on dates strictly after the bar. Not certified to match
  the selected EDGAR row's share basis (a later restating filing may be selected).

Current price is identical across arms up to the final bar's factor (1 by
construction for B/C after the last split; A's last bar is unadjusted by vendor
convention). Each arm goes through `attach_fiscal_year_prices` and
`compute_fundamental_record` unchanged. Quality is price-free and must be
identical across arms (checked).

## Pre-stated summary statistics (descriptive; no decision threshold)

Over symbols scored (non-null combined) in all three arms:
1. Fraction with `value_score` A != B, and A != C (abs diff > 1e-12).
2. Median and 90th percentile of |Δvalue_score| for B−A and C−A.
3. Spearman rank correlation of `combined_score`, A vs B and A vs C.
4. Within-sample top-quintile (by `combined_score`, ties by symbol) membership
   overlap: |top_A ∩ top_X| / |top_A|, for X in {B, C}.
5. Mean signed Δvalue_score B−A among symbols with any dividend in the window,
   and C−A among symbols with any split in the window.

No production code, generated data, threshold, gate, roster or sealed cohort
changes. Zero economic trials: no returns, funded account, benchmark, PBO/DSR/
walk-forward or graduation is measured. Sample caveats: excluding the ADR-418
(S&P 500-like) roster makes this a small/mid-cap sample, not representative of
the roster's universe; the within-sample top quintile is not the production
universe's quintile. Pre-run research review: APPROVE WITH CHANGES, all seven
required changes applied before the freeze commit (`prerun-research-review.md`). Interpretation is limited to "how
sensitive the live score is to historical price basis on this sample"; it does
not certify which basis is correct for any issuer.
