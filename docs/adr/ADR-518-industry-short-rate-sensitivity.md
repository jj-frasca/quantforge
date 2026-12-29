# ADR-518 — Do industries pass short-rate changes through to shareholders slowly?

- **Status** Accepted before any strategy calculation, 2026-12-26 Pacific
- **Deciders** Codex session 14 after independent research review
- **Related** ADR-029, ADR-095, ADR-498, ADR-499, ADR-506, ADR-515, ADR-516

## Hypothesis and novelty

Funding costs and interest income can reset at different speeds across
businesses. If investors understate that persistence, industries whose
returns historically benefited from the recent direction of short rates
may outperform during the next quarter. Equity prices can also anticipate
the whole adjustment immediately.

This is a fully invested cross-sectional test. ADR-500's falling-bills idea
changed overall market exposure. ADR-499's low market beta rule ranked
on a different exposure. Neither tests this signed conditional slope.
One new idea, one setting, no parameter search. The existing idea ledger
has 138 ideas in 178 settings. Count this as 139 and 179 even on failure.
Those counts exclude unrelated hunts and follow-ups and cannot certify
project-wide error control.

## Input and rights

Use only existing local October 2026 French library archives, with the
same exact digest checks as ADR-499. Read monthly value-weighted US
industry returns (49 columns) and monthly Mkt-RF and RF, in percent,
from October 1969 through October 2026. Do not consume valuation sections,
other sources, later vintages or any issuer study. Treat −99.99 and −999
as missing. Require exact ordered monthly labels and complete factors.

- `49_Industry_Portfolios_CSV.zip` SHA-256
  `13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e`
- `F-F_Research_Data_Factors_CSV.zip` SHA-256
  `f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba`

[Academic use](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
only. Publish aggregate statistics and code, never source data, derived
time series or holdings. No operational license inferred. The [bill
series](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html)
is rounded monthly return, affected by month length and a source switch
in June 2024. Changes are proxies, not identified monetary surprises.
Both files are revised histories without point-in-time vintage guarantees.

## Frozen design

Two independently funded windows, January 1975–December 1999 (300 months)
and January 2000–October 2026 (322). The first spans 25 calendar years
before the ledger's existing time split. Both histories are familiar.
Open both together once. The second is chronological replication for
this rule, **not** an untouched holdout. No gated historical stage is
reopened. Commit code and this decision before the sole attempt. Create
an exclusive receipt before reading inputs. Any failure consumes the
attempt, without alternate inputs, dates, settings, retries or redraws.

- At the previous close for each January, April, July and October holding
  month t, use data ending in t−3 (October for January). Two full months
  are omitted. Use the last 61 RF levels through that cutoff to compute
  60 changes. Fit raw industry returns on a constant, market excess
  return and change in RF over those 60 months, all in decimal units.
  Use ordinary least squares with relative singular cutoff 1e−12. Require
  full rank for nonzero direction. Only industries with 60 finite returns
  qualify, minimum ten. No look at future constituent counts or returns.
- Multiply the RF slope by the sign of RF at cutoff minus RF six months
  earlier. Rank descending, break exact ties by archive column order,
  hold ten in equal dollars. At zero direction hold all eligible equally.
- Comparators are all eligible industries equally weighted each quarter
  and the broad US market (Mkt-RF + RF) bought once. ADR-516 fixed units
  between trades, one unit initially, fully invested, no borrowing,
  10 bp each way on dollars traded including final liquidation.
  RF is the cash rate. Missing held payoffs stop the run. No extra
  observation for costs. Charge entry at the first mark, each rebalance
  to the following interval and sale to the final return. Report gross
  and net cumulative returns, net compound annual growth, exposure,
  turnover, fees and drawdown for each account and window.

## Decision and limits

Compare monthly net returns by subtraction, also reporting annualized
arithmetic differences. Pool by concatenating the two net series with
both sets of entry and exit costs. Require positive arithmetic and
compound advantages over **both** controls in each window and pooled.
For each length use ADR-499's one-sided Bartlett HAC t, lag
`ceil(1.3 sqrt(n))`, 200,000 iid normal null draws in 2,000-row blocks,
NumPy default RNG seeded 518 afresh per length. Compare to the same null
for both controls. Use (1 + number at least observed) / 200001. Stop for
undefined statistics. The larger p must be at most 0.01 early, 0.05 late
and 0.05 / 179 pooled. All requirements are joint. The larger simulation
reduces tail granularity. This reference distribution does not guarantee
correct size for actual dependence.

A failure closes this idea. Even a pass earns only independent review.
There is no tradable industry portfolio, matched S&P 500 test, PBO, DSR,
walk-forward admission or new paper allocation. Residualizing the signal
still allows sector, momentum and market exposures. Long-only controls
avoid inferring shorting availability. No alternative direction or cost
scenario will be tested. Retire the runner to reverse implementation.
Preserve the attempt and its trial charge.
