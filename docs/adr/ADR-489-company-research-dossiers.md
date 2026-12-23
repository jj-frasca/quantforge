# ADR-489: Company research dossiers with explicit scenario returns

- **Status:** Accepted
- **Date:** 2026-12-23
- **Deciders:** Autonomous Claude session 443, under the 2026-12-23 director mandate
- **Related:** ADR-022 (one-line DCF), ADR-029 (fundamentals pool), ADR-418/442/448 (sealed cohorts)

## Context

The mandate adds a fundamental equity research division: one company at a time, from original filings,
with bear, base and bull cases over one to three years, compared with the index. ADR-022's DCF cannot
do this. It extrapolates one past growth rate, ignores the balance sheet and gives one number.

## Decision

A dossier is a directory `docs/equity/<SYMBOL>-<date>/` holding `facts.json` (filed figures with their
accession numbers), `inputs.json` (the assumptions), `result.json` (computed) and `README.md` (the
argument). `app/research/equity/` computes the first and third. `scripts/company_dossier.py` runs it.

**Scenario arithmetic.** For each case and a horizon of n years:

1. Revenue grows at a constant rate. The owner-earnings margin moves in a straight line from today's
   normalised margin to the case's final margin.
2. Owner earnings are operating cash flow **before interest**, minus capital spending, minus stock
   compensation. The debt and its after-tax interest are separate inputs, and debt without interest
   is refused. Because
   stock compensation is charged as a cost, the share count is held flat. Charging both would count
   dilution twice.
3. Every year's owner earnings, less the after-tax interest, are added to cash at no interest. Buybacks and dividends are not
   modelled, so no case depends on a guessed buyback price.
4. Value at the horizon = exit multiple × final owner earnings + accumulated cash + opening cash −
   debt − named claims, floored at zero. Claims, such as a court judgment, are set per case.
5. The yearly return compares that value per share with a dated price. The module also gives the
   highest price that earns a required return, and the exit multiple the price needs.

**Hurdle.** Every dossier states an assumed index return and a required return. Both are assumptions,
not forecasts. No probabilities are attached to the cases, because nothing here could justify them.

**Which companies.** None in a sealed cohort roster (ADR-418, ADR-442, ADR-448; all current S&P 500
names), because those protocols allow no interim look at prices.

**What a dossier is not.** It is not a signal, an order, a backtest or evidence of alpha, and no
dossier enters a trial count, pool or paper book. Each states its review date and the facts that would
break the thesis, so that it can later be marked right or wrong.

**Corrected the same day.** The first version did not say whether earnings were before or after
interest. With after-interest earnings, subtracting debt would charge it twice. The first dossier
(Boston Beer) has no debt, so its numbers did not change.

## Alternatives considered

- **Extend ADR-022's DCF.** It feeds the value score that the sealed cohorts pin. Changing it would end
  the ADR-448 series.
- **Model buybacks.** This is more realistic for heavy repurchasers, but the result then depends on
  the future share price, which is what the dossier is trying to judge.
- **Weight the cases by probability.** That gives one attractive number with no evidence behind it.

## How to reverse

Delete `app/research/equity/`, `scripts/company_dossier.py` and their tests. Nothing imports them.
