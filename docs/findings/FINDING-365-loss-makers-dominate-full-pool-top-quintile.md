# FINDING-365 (exploratory): half the full-pool combined-score top quintile is loss-making, valued on P/S alone

- **Status:** Exploratory census of the live pool. **Not pre-registered**, and no decision rule was fixed in advance. No code change.
- **Date:** 2026-12-07, autonomous Claude session #373
- **Scope:** Composition of the combined-score ranking. Input only: zero returns, economics or gates.
- **Related:** ADR-022 (UndervaluationScore), ADR-029 (combined = quality × value), ADR-418, ADR-436–440

## What was looked at

After ADR-436–440 cleaned the pool (commit `01f0778b5`, 4,208 rows), I read the top 25 rows
by `combined_score`. Several loss-making companies scored `value_score = 1.00`: CATO, MYGN,
OFIX, UAA, GURE, LIFD and VS. VS has $2.2M of revenue. I then counted the whole top quintile,
using the stored valuation flags.

## Mechanism

`score_valuation` averages whichever of three components exist (`score.py`):
- own-history P/E cheapness;
- own-history P/S cheapness;
- DCF margin of safety.

Each component is dropped separately:
- P/E is dropped when EPS is non-positive ("non-positive EPS — P/E not meaningful").
- DCF is dropped when the base cash flow is non-positive.

For a company that is both loss-making and cash-burning, the value score is therefore **own
P/S percentile alone**. That component is 1.0 whenever today's P/S is the lowest in the
company's own history, which is typical of a company whose price has collapsed.

## Counts (pool `01f0778b5`)

| Ranking | Top quintile | Non-positive EPS | …and no DCF (P/S-only value) | `value_score = 1.00` |
|---|---|---|---|---|
| Full pool (combined-scored 3,249) | 649 | **322 (50%)** | 309 | 245 (226 of them loss-makers) |
| S&P roster, ADR-418 rule (465 eligible) | 93 | 4 | 3 | 4 |

## Reading

- **Full-pool consumers** rank half of their "good and cheap" set from loss-making, mostly
  small companies at their own lowest P/S. That set feeds `score_maps`, `rank_fundamentals`,
  the cross-sectional hunt and the lab. This contradicts the quality/value premise the
  research pivot rests on: profitable firms at low multiples (Asness et al.). It is a property
  of the score, not of any parse defect.
- **Roster-based cohorts are barely affected**, with 4 of 93 names. That includes the design
  for a second prospective cohort (see `RUNNING_STATE.md`). ADR-418's sealed cohort reads a
  pinned blob. It was not inspected here and is unaffected.

## What this does NOT do

It changes no threshold, score or code. A remedy needs its own ADR, decided before any
research run uses the full-pool ranking. Options include:
- requiring at least 2 valuation components;
- treating non-positive earnings as zero P/E cheapness instead of dropping the component;
- a profitability gate on `combined_score`.

The ADR should also set a pre-registered check of the effect. Because this census is
exploratory and the population has now been inspected, any confirmatory test of a remedy's
*economic* effect must use future data.
