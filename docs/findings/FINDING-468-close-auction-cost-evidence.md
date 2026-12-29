# FINDING-468 — Rule 605 reports cannot verify closing auction costs

**Keep the 10 basis points per side in [ADR-442](../adr/ADR-442-seal-second-prospective-quality-value-portfolio.md)
labeled as an assumption.** The portfolio uses closing marks. One possible
way to target those marks is to request the closing price. Mandatory Rule 605
reports cannot establish what that implementation would cost
for either the stocks or a traded benchmark.

## What changes for execution

On December 18, 2026 the SEC [adopted amendments](https://www.sec.gov/rules-regulations/2026/12/s7-2026-20)
rescinding Rule 611's trade-through rule and the locked and crossed
quotation provision, and changing the NBBO definition. Effectiveness
comes 180 days after Federal Register publication. The adoption date
does not split the execution sample into two regimes.

Continuous trading could see different routing and available liquidity.
The [final release, page 36](https://www.sec.gov/files/rules/final/2026/34-107265_0.pdf#page=36)
lists single-priced closing transactions among **existing exceptions**
to Rule 611. Removing that rule does not directly remove protection
from those auctions. Any indirect effect through the continuous market
or auction participation remains unmeasured.

## Two missing links

1. **Order coverage.** [Rule 600(b)(27), pages 573–574](https://www.sec.gov/files/rules/final/2024/34-99679.pdf#page=573)
   excludes customer instructions to execute at the market closing price
   as special handling. An ordinary order that happens to execute near
   the close is a different case.
2. **Matching.** [Rule 605(a)(1), pages 592–594](https://www.sec.gov/files/rules/final/2024/34-99679.pdf#page=592)
   groups covered orders by month, security, order type and size.
   Even a direction-sensitive spread statistic cannot identify the
   particular buy or sale, auction timestamp, requested quantity,
   partial fills and net fees for that leg. The [SEC staff FAQ](https://www.sec.gov/rules-regulations/staff-guidance/trading-markets-frequently-asked-questions/frequently-asked-questions-rule-605-regulation-nms)
   describes the amended reporting regime applicable from August 2026.

Hold all covered orders fixed. Give an excluded round trip two synthetic
closing marks of 100 and vary only the investor's charges. With one
unit of cash, the existing [funded_hold](../../backend/app/research/cross_sectional/published_portfolio.py)
buys 1/(1+c) of exposure and ends with (1−c)/(1+c). The gross case
returns zero. Charging 0.001 per side returns **−19.98 bp** after
funding the entry fee. The required reports can be identical in both
cases. This is a demonstration of missing information, not a cost
estimate or a bound on excess returns.

## What would resolve it

For a separate future evaluation, first qualify an authorized source
of order and fill records paired with official auction marks. Match
security and share class, session, submission time, auction instruction,
side and requested size. Retain unfilled quantities and reconcile
commissions, fees and rebates to net cash. Require the same coverage
for the benchmark vehicle. An index level alone has no fills.

The weekly structure review selected one mandatory reporting schema.
Only rule text and a synthetic account were used. No execution reports,
broker records, prices from a study, strategy trials or untouched
windows were accessed. No frozen assumptions change. The evidence
for after-cost outperformance has not improved.
