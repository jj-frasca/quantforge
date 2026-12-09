# FINDING-378: the cross-sectional gate compares a dollar-neutral spread to a long-only universe, so FINDING-377's pass probabilities do not apply to it

- **Date:** 2026-12-09
- **Status:** Pre-registered. The protocol `docs/evidence/FINDING-378/contract.md` was frozen in
  `f8c193f69` before any statistic was computed. **Verdict: BINDING_HARD** (primary
  `p_beats_buy_and_hold` 0.352 < 0.50), and BINDING_HARD in **all 12** reported cells.
- **Evidence:** `docs/evidence/FINDING-378/result.json` (runner SHA-256 `89262b9e…81f1`, the frozen
  file). Ken French Data Library, 202610 CRSP vintage: `25_Portfolios_ME_OP_5x5_CSV.zip`
  `28ee7737…b0a7`, `25_Portfolios_5x5_CSV.zip` `2620276e…1e81`.
- **Adds no trial.** Published third-party portfolio returns only. No `run_search`, no pool read,
  no cohort touched, nothing written to `data/`.
- **Discovered by:** autonomous session #379. The author had read FINDING-377's numbers, so this
  is not FINDING-376's step 2, and it selects no hypothesis.
- **Related:** FINDING-377 (corrected here), FINDING-376, FINDING-374, ADR-024, ADR-025, ADR-417,
  ADR-418

## What the code does

FINDING-377 read the gate as a **long-only** test. It used 0.707 (the long-only top cell) for
`holdout_sharpe > 0`, and the top-minus-universe spread for `beats_buy_and_hold`. The unmodified
cross-sectional path does not do that:

- `search._score_holdout` scores `engine.portfolio_returns`. Its weights come from
  `panel.long_short_weights`, which is **dollar-neutral**: +1 shared by the top quantile, −1 by
  the bottom.
- `buy_and_hold_sharpe` is the **equal-weight long-only universe**, with rf = 0. This is ADR-024's
  own choice (ADR-024 line 61).
- `GraduationGate` requires `holdout.sharpe > holdout.buy_and_hold_sharpe`.
  `forward.score_forward` (ADR-025) applies the same comparison.

So a quality rule run "through the unmodified gate" has to show **SR(top − bottom, market-neutral)
> SR(long-only equity universe)**. The right side contains the equity premium; the left side does
not. Long-only top-quintile **evaluators** do exist: `published_portfolio.py` (ADR-417) and
`prospective_portfolio.py` (ADR-418/424). FINDING-377's mapping fits those, but neither one
searches or graduates.

## Result (71-month holdout, plug-in probabilities)

LS = BIG Hi − BIG Lo. BH = the BIG row weighted by firm count (VW: count × average cap). All
Sharpes are annualized with rf = 0.

| Sort / wt / span | SR(LS) | SR(BH) | ρ | P(SR̂ LS > 0) | **P(beats B&H)** | windows passing |
|---|---|---|---|---|---|---|
| **OP / EW / POST2000** (primary) | 0.310 | 0.575 | −0.43 | 0.774 | **0.352** | 0.349 |
| OP / EW / FULL | 0.088 | 0.716 | −0.23 | 0.585 | 0.166 | 0.196 |
| OP / EW / RECENT | 0.030 | 0.871 | −0.22 | 0.529 | 0.097 | 0.098 |
| OP / VW / POST2000 | 0.338 | 0.603 | −0.40 | 0.794 | 0.350 | 0.401 |
| OP / VW / FULL | 0.191 | 0.758 | −0.22 | 0.679 | 0.189 | 0.225 |
| OP / VW / RECENT | 0.117 | 1.009 | −0.23 | 0.612 | 0.085 | 0.197 |
| BM / EW / POST2000 | 0.243 | 0.572 | 0.13 | 0.722 | 0.273 | 0.167 |
| BM / EW / FULL | 0.243 | 0.715 | −0.05 | 0.723 | 0.215 | 0.167 |
| BM / EW / RECENT | 0.221 | 0.873 | 0.26 | 0.704 | 0.098 | 0.053 |
| BM / VW / POST2000 | 0.138 | 0.606 | 0.17 | 0.631 | 0.190 | 0.163 |
| BM / VW / FULL | 0.138 | 0.759 | −0.01 | 0.632 | 0.146 | 0.154 |
| BM / VW / RECENT | 0.053 | 1.014 | 0.20 | 0.552 | 0.034 | 0.000 |

Primary raw values: monthly SR difference −0.076, Memmel SE 0.201 at 71 months. The joint
window fraction (SR(LS) > 0 and > BH) equals the beat fraction in 10 of 12 cells (OP/EW/FULL and BM/VW/FULL differ by ≤ 0.006).

**Cross-check.** The OP / VW / POST2000 cell reproduces FINDING-377 exactly: long-only top 0.707,
and 0.518 for the cell-mean benchmark (`sharpe_buy_and_hold_cell_mean`). The two findings read the
same data and disagree only about which comparison the gate makes.

## What this means

1. **FINDING-377's 95.5% / 76.1% describe a long-only gate this project does not have.** Under the
   gate as coded, even the best case in the table (post-2000 large-cap profitability, gross of
   cost) passes `beats_buy_and_hold` about one time in three. The post-2010 cells pass about one
   time in ten or less.
2. **The reason is structural, not a weak premium.** A market-neutral spread's Sharpe (0.03–0.34
   here) rarely beats a long-only equity Sharpe (0.57–1.01), because the benchmark earns the
   equity premium and the strategy hedges it away. The negative correlation with the market helps
   OP a little, but not enough.
3. **Step 2 (FINDING-376) now has to choose explicitly**, in its own ADR and before any outcome:
   - (a) Run the dollar-neutral construction through the unmodified gate, and state up front that
     a FAIL is weakly informative: P(pass) ≈ 0.35 at best even if the historical premium
     persists.
   - (b) First add a long-only cross-sectional construction to the search/gate path through a
     separate ADR. That is a new portfolio construction, not a threshold change. FINDING-377's
     mapping would then apply.
   - Either way, the ADR must justify the choice on methodology: is a dollar-neutral book's
     benchmark properly the long-only universe? It must not justify the choice by these numbers.
     Option (b) chosen *because* (a) looks hard is exactly the result-informed choice FINDING-376
     warns about. Whoever writes it should say so and argue from benchmark comparability alone.
4. **Not a threshold argument.** Nothing here licenses relaxing `require_beat_buy_and_hold` or
   swapping the benchmark. If the beta mismatch between a dollar-neutral book and a long-only
   benchmark is a miscalibration, it needs its own methodology ADR (charter §4). This finding only
   measures how much it bites.

## Not measured

- **Gross of costs.** A dollar-neutral book trades both legs, plus short-borrow costs, so it costs
  more than FINDING-377's long-only tilt. Every number above is an upper bound on a net result.
- French cells use NYSE-wide breakpoints and a June annual rebalance. The engine ranks within the
  supplied universe on every bar.
- The probabilities are plug-in: the span's SR and ρ are taken as true. Results are monthly, not
  daily. The 71-month holdout comes from FINDING-377 and was not recomputed from today's split.
- Operating profitability and BE/ME only. ADR-029's composite `combined_score` was not tested.
