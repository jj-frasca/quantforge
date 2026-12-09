# ADR-452: Add long-only weighting to the cross-sectional graduating path

- **Status**: Accepted
- **Date:** 2026-12-09
- **Deciders:** Interactive session (Joe present), acting on FINDING-378's correction of
  FINDING-377
- **Acts on:** FINDING-378 (BINDING_HARD in all 12 cells), FINDING-377 (corrected), ADR-024
- **Relates to:** ADR-417 (`published_portfolio.py`), ADR-418/424 (`prospective_portfolio.py`) —
  long-only evaluators that exist but neither search nor graduate

## Context

FINDING-378 established, against the code rather than against intuition, that the cross-sectional
graduating path cannot pass its own benchmark comparison:

- `engine.portfolio_returns` takes its weights from `panel.long_short_weights`, which is
  **dollar-neutral** by construction: `+1` shared across the top quantile, `−1` across the bottom.
  Verified this session — it is the *only* weighting function in
  `app/research/cross_sectional/`, with exactly one call site (`engine.py:77`).
- `buy_and_hold_sharpe` is the **equal-weight long-only universe**, rf = 0.
- `GraduationGate` requires `holdout.sharpe > holdout.buy_and_hold_sharpe`.

So the gate asks a dollar-neutral book to out-Sharpe long-only equity. The right-hand side
collects the equity risk premium; the left-hand side has hedged it away. FINDING-378 measured
`P(beats_buy_and_hold)` at **0.352** in its primary cell and **BINDING_HARD in all 12** — at
realistic factor Sharpes this comparison is not merely hard, it is close to unpassable regardless
of signal quality.

**ADR-024's benchmark is not the defect and is not changed here.** Its stated rationale — "the
cross-sectional analog of *why not just hold it?*" (ADR-024 §3) — is exactly the right economic
question, and it is precisely the question Joe's objective poses: beat index funds, or don't
bother. A market-neutral sleeve that fails to out-Sharpe equity outright genuinely does not, on
its own, achieve that objective.

The defect is the **mismatch**: the benchmark asks a long-only question that the only available
construction structurally cannot answer. Long-only top-quantile evaluators do exist (ADR-417,
ADR-418/424) and FINDING-377's mapping fits them — but neither searches nor graduates, so the
construction that *can* answer the benchmark's question has no route to the gate.

## The sealing constraint (discovered by breaking it, then reverting)

The obvious implementation — add `long_only_weights` to `panel.py` and a `weighting` parameter to
`engine.portfolio_returns` — was written, tested green in isolation, and then **reverted**, because
the full gate surfaced 47 failures with the real cause:

```
ValueError: source policy hash mismatch: backend/app/research/cross_sectional/engine.py
```

ADR-442's sealed second prospective cohort pins a `policy-manifest.json` of 24 source-file hashes
(seal commit `9ccb8085`), and **both `engine.py` and `panel.py` are in it**. That seal is what
proves the cohort's evaluation code was frozen before any outcome was observed — it is the entire
basis of the prospective study's credibility. Editing either file silently invalidates that proof.

**That proof is worth more than the convenience of editing in place**, so this ADR takes the longer
route. This is also exactly the cross-agent collision the charters' handoff rules exist to catch,
and it was caught by the gate rather than by review, which is worth recording.

`search.py` is **not** sealed, and a new module adds no hash to an existing path, so the capability
can be delivered without touching a single sealed byte.

## Decision

**Add a new, unsealed `app/research/cross_sectional/long_only.py` and dispatch to it from the
unsealed `search.py`. Touch no sealed file, no benchmark, no threshold, and no default.**

1. `app/research/cross_sectional/long_only.py` (new file) provides
   `long_only_weights(signals, quantile=0.2)`:
   per date, drop NaN signals, rank the rest, and give the top `quantile` fraction a shared **+1**
   long leg (equal share per name). No short leg. Weights sum to 1.0 on any date with at least one
   valid name, and to 0.0 (flat) on a date with none. Tie handling, the per-date
   `k = max(1, int(quantile · n_valid))` floor, and determinism-under-fixed-column-order all match
   `long_short_weights` exactly, so the two are substitutable and differ in nothing but the legs.
2. The same module provides `long_only_portfolio_returns(signals, prices, *, quantile,
   cost_rate)`, which reproduces `engine.portfolio_returns`' causality and cost contract exactly —
   `weights.shift(1) * asset_returns`, `|Δweights|` turnover charged at `cost_rate`, the same
   finiteness refusals — differing only in the weighting it applies. It deliberately **reuses**
   `engine.asset_returns` rather than reimplementing return computation, so the one piece of maths
   that must not diverge cannot.
3. A long-only book carries roughly half the gross exposure of the dollar-neutral one, so its
   turnover and cost drag genuinely differ. That is a real economic difference the shared cost
   accounting already handles; nothing is special-cased.
4. **Duplication is accepted here as the lesser cost.** Two weighting implementations is worse
   engineering than one parameter, and would normally be wrong. It is correct here only because
   the alternative is invalidating a live sealed study. When the ADR-442 cohort completes and its
   seal is released, these should be consolidated back into `panel.py`/`engine.py` behind the
   single `weighting` parameter originally intended — recorded here so that consolidation is a
   known follow-up and not an archaeological discovery.

## What this is NOT

- **Not a threshold change, and not a weakening of anything.** `dsr_min`, `pbo_max`,
  `stability_min`, `holdout_sharpe_min`, the ADR-018 deflation bar and the MinTRL formula are all
  untouched. A long-only book faces the *same* gate. It simply faces a benchmark comparison that
  is now apples-to-apples instead of category-mismatched.
- **Not a claim that a long-only tilt will graduate.** FINDING-377's long-only figures (0.707 vs
  0.518 post-2000) are published third-party cells, gross of costs, and in-sample to the entire
  literature. They motivate building the capability; they establish nothing about this project's
  own pipeline. Long-only also *adds* market beta, so its holdout Sharpe inherits whatever the
  equity premium does over that window — in a bad decade it can fail for reasons unrelated to the
  signal.
- **Not a hypothesis, and not FINDING-376's step 2.** This ADR ships a construction and selects
  nothing. I have read FINDING-377's and FINDING-378's numbers and am therefore contaminated for
  specifying the hypothesis; writing one here would be the exact failure both findings warn about.
  Step 2 still belongs to a session that has not read those tables.
- **Not a new trial.** Nothing is searched, no pool is read, no cohort is touched, no generated
  `data/*.json` is written. Adding an unused code path adds no hypothesis to ADR-046/104's
  cumulative denominator — but the moment a search actually *runs* with
  `weighting="long_only"`, that run counts like any other, and the ADR that runs it must say so.

## Alternatives considered

- **Change `buy_and_hold_sharpe` to a market-neutral benchmark (rf = 0, i.e. test SR > 0).**
  Rejected. It is the defensible choice for evaluating a hedged sleeve *in isolation*, and it is
  what academic long-short factor work reports — but it answers a different question than the one
  Joe asked, and silently redefining the benchmark would make every existing cross-sectional
  artifact incomparable to its successors. If a future session wants that comparison it should be
  an **additional** reported row, never a replacement, and needs its own ADR.
- **Rely on the existing long-only evaluators (ADR-417/418/424).** Rejected as insufficient: they
  evaluate, which is valuable, but they do not run the search or reach `GraduationGate`, so
  nothing they measure can ever become a graduate. That is the specific gap this ADR closes.
- **Leave it alone and accept that cross-sectional cannot graduate.** Rejected. That would make
  ADR-024's whole graduating path dead code against its own benchmark, which is a worse state than
  either fixing the construction or honestly retiring the path.

## Consequences

- The cross-sectional path can, for the first time, express a strategy whose benchmark comparison
  is coherent. Whether one passes remains entirely open.
- Two constructions now exist, so any result must state which it used. The search fingerprint and
  the experiment record must carry it, or two incomparable runs will look identical on disk — the
  same failure mode ADR-065 hit on a different axis.
- Existing artifacts are unaffected: the default is `long_short`, and no stored record changes.

## How to reverse

Delete `long_only.py` and the dispatch in `search.py`. No sealed file was touched and no default
changed, so every existing caller, artifact and calibration behaves identically before and after;
reversal is a no-op for anything already recorded.

## Implementation record (autonomous session #381, 2026-12-09)

The Decision's `search.py` dispatch was not part of `08d1ecec3` (that commit shipped the module,
its tests and this ADR). It landed in two follow-up commits, both inside this ADR's scope, touching
no sealed path (`search.py` and `forward.py` appear in neither the ADR-442 `policy-manifest.json`
nor `prospective_portfolio.POLICY_PATHS`):

1. `200baf825`: `run_cross_sectional_search(..., weighting="long_short" | "long_only")`. Every per-config
   series, the walk-forward/purged matrix and the holdout score use the selected construction.
   Default `long_short`, so every existing caller is unchanged. `CrossSectionalExperiment.weighting`
   records it (legacy rows without the field read as `long_short`, the only construction that
   existed). An unknown value is refused. The construction adds no configs, so `lifetime_trials`
   is identical under either weighting.
2. (this commit) `CrossSectionalPosition.weighting` (same default and refusal);
   `freeze_cross_sectional_graduate` copies it from the experiment and `score_forward` rebuilds the
   graduated book with it, so a long-only graduate is never forward-scored as a dollar-neutral one.
   The forward benchmark is unchanged (equal-weight long-only universe).

Not done here: the API projection (`api/v1/cross_sectional.py`) and the dashboard do not yet show
`weighting`. No long-only run exists, so no served record can be mislabelled today; the first ADR
that runs a long-only search must add the projection before publishing a result.
