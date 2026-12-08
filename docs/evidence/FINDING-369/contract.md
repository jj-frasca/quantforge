# FINDING-369 pre-registered sample: is contract-with-customer revenue a narrow subset of `Revenues`?

This protocol was frozen and committed before any company-facts fetch for this study, in
autonomous Claude session #374 on 2026-12-08. The runner is `runner.py` beside this file.

## Question

`_REVENUE_TAGS` lists `RevenueFromContractWithCustomerExcludingAssessedTax` (RFCWC) before
`Revenues`. ADR-438 keeps that order whenever both tags reach the same latest fiscal year.
FINDING-361 found, in an exploratory read, that for REITs, lessors, utilities and financials
RFCWC is only the ASC 606 component. Lease, interest and regulated revenue sit outside it. For
ELS and PRAA the selected revenue was about 1/60 of `Revenues`. FINDING-368 found that SIC 6
makes up 114 of the 163 rows with NI/revenue > 0.5, and 45 of those rows are in the top quintile.

How often, among rows whose stored revenue is an RFCWC tag, does the same filing year carry a
materially larger `Revenues` total? And would putting `Revenues` first be safe, meaning it
almost never selects a *smaller* figure?

## Population and sample

The population is every row of `data/fundamentals_pool.json` at `git show bd932a921:` that meets
all of the following:
- `combined_score` is non-null;
- the latest stored revenue fact (`flow_fact_history[-1].facts.revenue`) has the tag
  `RevenueFromContractWithCustomerExcludingAssessedTax`. The Including tag already ranks after
  `Revenues`, so a reorder cannot touch those rows;
- that fact's `row.val` is > 0.

S&P roster names and their CIKs are excluded, as in FINDING-368. Before the run-time ticker-map
CIK exclusion, the population is **1,963 rows**. Rows are ordered by `sha256(symbol)`. The
**first 500 remaining after the ticker-map CIK exclusion** form the sample. The list and its SHA-256 are recorded.

Prior inspection: FINDING-361 saw `Revenues`/RFCWC boundary ratios for 10 names: KNF, VASO,
VTOL, CHE, ELS, PRAA, MGRC, SWX, VSTM and TXMD. Those were cross-year ratios, not same-year
ones. FINDING-367 and FINDING-368 saw NI and OI for other names, but no `Revenues` value. No
same-year `Revenues`/RFCWC ratio has been computed for this population. None of FINDING-361's
10 names is in the population; the pre-run review checked this.

## Measurement

For each issuer, the runner fetches CompanyFacts by the pool CIK. It passes `Revenues` (USD)
through the production ADR-437 per-tag selector `_tag_annual_rows`, unchanged, and takes the
admitted row whose `fy` equals the pool row's `fiscal_year`. Let R = `Revenues` value ÷ stored
revenue value.

Each issuer is put in exactly one class, checked in this order:
- `NO_REVENUES_ROW`: no admitted `Revenues` row at that fy.
- `VINTAGE_DRIFT`: today's admitted RFCWC row at that fy is missing, or its value differs from
  the pool's stored value.
- `REORDER_INAPPLICABLE`: in today's data, the latest admitted fy of `Revenues` differs from that
  of RFCWC. Under ADR-438 the tag with the later fy wins regardless of order, so a reorder could
  not change the selection.
- `PERIOD_MISMATCH`: the `Revenues` row's `end` differs from the stored revenue row's `end`.
- `NARROW`: R > 1.25. The stored figure is materially narrower than the filer's total.
- `WIDER_MINOR`: 1.02 < R ≤ 1.25.
- `EQUIVALENT`: 0.98 ≤ R ≤ 1.02.
- `SMALLER`: R < 0.98. Putting `Revenues` first would select a smaller figure.

Let B be the number of same-period issuers with both tags: `NARROW` + `WIDER_MINOR` +
`EQUIVALENT` + `SMALLER`.

## Decision rule

- **INCONCLUSIVE** if B < 50, or fetch failures plus parse errors exceed 5% of the sample.
- **REORDER_WARRANTED** if all three hold:
  - `NARROW` ≥ 20;
  - `NARROW` ≥ 10% of B;
  - the 95% Clopper–Pearson upper bound on `SMALLER` / B is ≤ 5%.

  A later ADR may then propose preferring `Revenues` when it reaches the same latest fiscal year,
  using the whole series from that one tag (FINDING-361's no-splice rule). Tests come first, it
  gets a review, and it applies only to cohorts sealed afterwards.
- **NOT_WARRANTED** otherwise. Any narrower remedy, for example one scoped to SIC 6, would need
  its own pre-registration. It may not be picked from this result's splits.

Descriptive extras, which decide nothing:
- class counts split by SIC 6 versus non-SIC-6, and for the full-pool top quintile;
- the median R over `NARROW`;
- how many `NARROW` issuers also have a `Revenues` row for fy − 1, a precondition for
  whole-series use;
- the latest admitted `Revenues` and RFCWC fy for each issuer;
- the minimum R among `SMALLER`, and the median R among `WIDER_MINOR`.

## What a reorder would touch (the follow-on ADR must address each one)

- `revenue_growth_yoy`, net margin and gross margin.
- Gross profit. A direct `GrossProfit` may be scoped to contract revenue. A derived
  `Revenues − COGS` mixes scopes, because `CostOfRevenue` is often contract-scoped, which
  inflates gross profit.
- Piotroski asset turnover, and the gross-margin and asset-turnover deltas (`quality.py`).
- The ADR-446 guard's NI/revenue > 0.5 test. A reorder would un-withhold rows and change the
  populations of FINDING-367 and FINDING-368.
- Whole-series use of one tag drops fy − 1 wherever `Revenues` lacks it. That silently loses
  growth and F-Score points. `narrow_with_prior_fy` is recorded for this reason.
- `WIDER_MINOR` can be gross of excise tax, so `Revenues` is not automatically the better
  figure. The safety test checks only the direction of the difference.

**Pre-run review** (research-expert, session 374): **APPROVE WITH CHANGES**, all applied:
1. the current-data classes `VINTAGE_DRIFT` and `REORDER_INAPPLICABLE`, kept out of B;
2. the population restricted to the Excluding tag;
3. the sample-timing wording;
4. the `SMALLER` gate on the Clopper–Pearson upper bound, plus the extra ratio summaries;
5. the list of what a reorder would touch.

## Limits

- Whether R > 1.25 reflects scope (rents, interest) or a tagging error is not separated. Both
  mean the stored revenue is not the filer's total.
- Rows whose stored tag is already `Revenues` are not sampled; a reorder would not change them.
- Fetch failures and parser data errors (`KeyError`, `TypeError`, `ValueError`) are reported
  separately and not counted. Any other exception aborts the run. There is no retry.
- There are zero economic trials, returns or gates.
