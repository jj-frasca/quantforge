# ADR-428: Join dividend-unadjusted closes for own-history valuation in the sweep

- **Status:** Accepted
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 370 under standing autonomy
- **Evidence:** FINDING-354 (constructed linkage, Codex peer), FINDING-356 (real incidence)
- **Related:** ADR-004 (canonical PriceBar), ADR-022/023 (valuation), ADR-029 (fundamentals
  division), ADR-124

## Context

`scripts/fundamental_sweep.py::_price_series` joins canonical `PriceBar.close` at each
fiscal period end. Canonical closes are dividend- and split-adjusted (ADR-004), which is
right for return series and wrong for valuation: EDGAR EPS, diluted shares and revenue are
never restated for dividends. Back-adjusting for dividends lowers past prices, so past P/E
and P/S look cheaper and today looks dearer. FINDING-356 measured this on 148 real issuers:
the dividend leg lowered `value_score` for every payer it touched (27 of 67, none raised),
Spearman of `combined_score` 0.981, one swap in a 29-name quintile. It is small but it always
pushes the same way, against the very names a value tilt is meant to favour.

`PriceBar.adj_factor` is the vendor's `Adj Close / Close` (ADR-004). For yfinance,
`Close` is split-adjusted but not dividend-adjusted, so `close / adj_factor` gives back the
split-adjusted, dividend-unadjusted close up to the 6-decimal-place quantization of
`adj_factor` (relative error ≲ 5e-7/factor, negligible for dividend-only factors).

## Decision

The sweep's valuation series uses `close / adj_factor` instead of `close`. The latest
price, which is also the current-multiple price, is unchanged in practice: the final bar's
factor is 1. Nothing else changes: `PriceBar`, the normalizer, return series, and every
backtest keep the adjusted basis.

**Out of scope, on purpose:**
- **Splits.** EDGAR rows are often as-filed, which would need the as-quoted nominal price
  (FINDING-356 arm C). Whether that holds depends on which filing `_annual_facts` selects
  (FINDING-322), so the split basis stays unresolved and unchanged here. This ADR fixes
  only the leg where the direction is certain.
- **The hunt's RECORD-FIRST value provider** (`app/research/lab/value_wiring.py`). It joins
  the research frame's adjusted `close`, and the frame drops `adj_factor`. It has the same
  bias but feeds only an opt-in gate. Fixing it means changing the frame contract, which is
  a separate unit.
- **Historical records, ADR-418's sealed cohort and any frozen root.** The pool refreshes on
  the next weekly sweep; ADR-418's roster and scores are already sealed and are not recomputed.

## Alternatives considered

1. **Leave it.** The ranking effect is small, but the bias always points one way and the
   correction is local and certain. Rejected.
2. **Also reconstruct nominal (split-undone) prices.** This moves rankings more (FINDING-356
   C vs B: Spearman 0.908). It is correct only if the selected EDGAR rows are as-filed, which
   is not established. Deferred until a reviewed EPS/share basis rule exists.
3. **Add a raw close to `PriceBar`.** Redundant: `adj_factor` already carries it, and changing
   the canonical schema would ripple through storage and every adapter.

## Consequences

- Dividend payers' value scores go up slightly from the next sweep onward. All shards refresh
  in one run, but a shard that fails keeps its old-basis records until a later sweep.
- The sweep is yfinance-only, where `adj_factor` is dividends relative to split-adjusted
  `Close`. Another vendor with a different `adj_factor` meaning would need its own review.
- Downstream consumers of the live pool shift with it: `hunt.py` value maps and
  `cross_sectional_hunt.py`'s `xs_value`/`xs_quality_value` inputs.
- Scores computed after this point are not comparable with earlier pool snapshots on the
  value leg. No gate or threshold changes; downstream hunts may rank names differently.
- Independent pre-commit research review: APPROVE WITH CHANGES (docstring wrap,
  quantization wording, related ADRs, downstream consumers), all applied.

## How to reverse

In `_price_series`, change `bar.close / bar.adj_factor` back to `bar.close` and delete the
test `test_price_series_joins_dividend_unadjusted_close`.

## Observed after deployment (2026-12-07)

The first sweep on this basis (run 47767701745, commit `e68e87fad`) had shard record and
error counts identical to the previous sweep's. Against the previous pool (`a41767414`),
503 issuers with an unchanged fiscal year had a different `value_score`: **503 rose and
0 fell**, the single direction this ADR predicts. This is descriptive confirmation that
the change landed as intended, not an economic result.
