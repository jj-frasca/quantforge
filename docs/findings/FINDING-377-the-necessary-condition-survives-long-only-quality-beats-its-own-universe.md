# FINDING-377: the necessary condition survives — long-only large-cap quality beats holding its own universe, and the long-only/spread distinction was being conflated

- **Status:** Open — feasibility condition measured and passed; **not** a graduate, **not** a backtest
- **Corrected by FINDING-378 (2026-12-09):** the unmodified cross-sectional gate scores a
  dollar-neutral top-minus-bottom book against the long-only equal-weight universe, not the
  long-only mapping below. The 95.5% / 76.1% pass probabilities apply to a long-only construction
  only; under the gate as coded, P(beats buy-and-hold) is 0.35 at best (BINDING_HARD).
- **Date:** 2026-12-09
- **Discovered by:** Interactive session, executing step 1 of FINDING-376's proposed path
- **Adds no trial to the pool.** Published third-party portfolio returns only; no `run_search`
  invocation, no pool read, no cohort touched, nothing written to `data/`.
- **Relates to:** FINDING-376 (the N=1 argument), FINDING-375/374 (the premium's size), ADR-029
  (the fundamentals division this would eventually be specified against)

## Why this measurement existed

FINDING-376 named `beats_buy_and_hold` as "the binding constraint most likely to fail and it is
unanalyzed here", and required it be measured as a **necessary condition before** anything is
pre-registered. This is that measurement. It was run on published Ken French portfolio data — the
same source and vintage family FINDING-374 used — deliberately **not** on this project's own pool,
so it adds no trial and cannot contaminate the N=1 argument it is testing.

Source: `25_Portfolios_ME_OP_5x5_CSV.zip`, value-weighted monthly returns, 202610 CRSP vintage,
760 months 1963-07 to 2026-10. "Quality" = the `BIG HiOP` cell (largest size quintile, top
operating profitability). "Benchmark" = the equal average of the five `BIG` row cells, i.e. holding
the same large-cap universe the tilt selects from.

## Result

| POST2000 (322 months) | Ann. return | Ann. vol | Sharpe |
|---|---|---|---|
| Long-only quality (`BIG HiOP`) | 10.23% | 14.47% | **0.707** |
| Benchmark (`BIG` row average) | 8.43% | 16.29% | **0.518** |
| Spread (quality − benchmark) | +1.79% | 6.13% | **0.292** |

Full 1963–2026: quality 0.813 vs benchmark 0.716, spread +0.097.

**The necessary condition passes in both windows.** A long-only quality tilt beat holding its own
universe on Sharpe, and did so by *widening* post-2000 (+0.189) rather than decaying — it earned
more return (10.23% vs 8.43%) at lower volatility (14.47% vs 16.29%).

## The conflation this corrects — and it changes the earlier framing materially

FINDING-375 and FINDING-376 both reasoned from a Sharpe of **0.284**. That number is the
**long-short spread's** Sharpe, and it is confirmed here almost exactly: this independent
construction gives **0.292** on a different vintage and a different benchmark definition. Two
separate measurements agreeing to within 0.008 is real cross-validation of the premium's size.

But the gate does **not** test the spread. It tests the *strategy's own* holdout Sharpe
(`holdout_sharpe > config.holdout_sharpe_min`, default 0.0) and then compares it to buy-and-hold
(`holdout.sharpe > holdout.buy_and_hold_sharpe`). For a long-only tilt those are two different
quantities:

- `holdout_sharpe > 0` is tested against the **long-only** Sharpe: **0.707**, not 0.284.
- `beats_buy_and_hold` is effectively the **spread** test: 0.707 vs 0.518, i.e. the 0.292 spread.

Carrying 0.284 into both tests, as I did in FINDING-376, understated the first condition by a
factor of ~2.5. Recomputed at a 5.9-year holdout (today's, post-ADR-063) with Lo (2002)'s SE, for a
genuinely pre-registered N=1 hypothesis:

| Gate condition | Relevant Sharpe | P(pass) |
|---|---|---|
| `holdout_sharpe > 0` | 0.707 (long-only) | **95.5%** |
| `beats_buy_and_hold` | 0.292 (spread) | **76.1%** |

`beats_buy_and_hold` remains the binding constraint, exactly as FINDING-376 predicted — but it is
not a wall, and the other condition is close to a formality rather than the coin-flip the earlier
framing implied.

## What this does NOT establish

- **Not a graduate, and not even a backtest.** These are third-party published portfolio returns,
  not output from this project's engine, gate, or data pipeline. Nothing here has passed PBO,
  DSR, purged CV, or MinTRL. The claim is strictly that the necessary condition is not violated.
- **Gross of all costs.** French returns include no commissions, spread, or market impact. Annual
  June rebalancing implies low turnover, but the spread is only +1.79%/y post-2000, so costs are a
  material fraction of it and are **unmeasured here**. A cost-aware version could plausibly halve
  the spread.
- **In-sample to the entire literature.** These are the canonical published cells; every
  researcher alive has seen them. That is exactly why the only legitimate use is a **forward**
  pre-registered test. Projecting these historical figures as expected future alpha would be the
  precise error this project exists to avoid — and would additionally be a hidden-N problem, since
  the field's collective search is not counted in any N here.
- **Operating profitability only.** Not this project's composite `quality_score` (Piotroski
  F-score + Novy-Marx gross profitability + financial-safety proxy, ADR-029). Whether the
  composite behaves like `BIG HiOP` is untested.
- **Survivorship and construction differences** between French's universe and this project's
  `sp500.txt` are unexamined.

## Next step, unchanged in structure from FINDING-376

The necessary condition is satisfied, so step 2 is now unblocked: **a session that has not
inspected these outcomes** should pre-register exactly one rule in its own ADR, specified from the
cited literature, with sizing, cadence, costs and the gate reading frozen before any evaluation,
and justify explicitly why its hypothesis is N=1 against ADR-046/104's cumulative denominator.

I am deliberately **not** writing that pre-registration, for the same reason given in FINDING-376
and now more strongly: having measured these specific cells, I can no longer specify a hypothesis
over them without my choice being informed by the answer. That is precisely the contamination
pre-registration exists to prevent, and the person best placed to notice me doing it is me.
