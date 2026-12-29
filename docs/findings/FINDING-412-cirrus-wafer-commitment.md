# FINDING-412 — Cirrus Logic's wafer commitment and the cost of a shortfall

**The base case has only $5.54m of room above the assumed 8% index
return after trading costs.** That is 0.92% of the $600m purchase
reference. The [Cirrus dossier](../equity/CRUS-2026-12-23/README.md)
uses an extra $100m for unused wafers in its bear case. The public
agreement supports the risk, but the dollar loss cannot be inferred
from it. Even eliminating that loss leaves the bear at −17.05% net
per year. The deterioration in operating earnings and the lower exit
multiple matter much more.

## What Cirrus committed to buy

[Note 12 of the September 10-Q](https://www.sec.gov/Archives/edgar/data/772406/000077240626000054/crus-20260926.htm)
estimates purchases of at least approximately $600m across calendar
2027 and 2028. It reports no remaining wafer commitments under the
2021 agreement. The recent gross margin benefit from older wafer
purchases is temporary. The new reservation covers future supply.

The [June 30, 2026 agreement](https://www.sec.gov/Archives/edgar/data/772406/000077240626000037/cirruscraredacted.htm)
distinguishes four issues.

- **Volume.** Section 2.1 reserves quarterly capacity and measures the
  minimum purchase percentage across each calendar year. Volumes and
  percentages are redacted. Under §2.5, discussing weaker demand does
  not by itself change the obligation.
- **Orders.** Sections 4.1–4.1.2 charge for the gap to an undisclosed
  annual threshold using the contract's average sales price. Its formula
  uses deliveries and accepted orders due in that calendar year. The
  visible 70% test in §7.2.3 concerns termination after two consecutive
  quarters. It does not reveal the annual fee threshold.
- **Offsets.** A qualifying cancellation charge reduces the same year's
  order shortfall fee. A supplier shortfall on timely orders can instead
  produce a credit under §4.2. Neither adjustment can be sized here.
- **Inventory.** Buying wafers and then losing demand exposes Cirrus to
  excess inventory. Missing the order minimum has a different cash cost.
  Do not charge a lost wafer's full purchase price again as an unplaced
  order. Ordinary inputs consumed in sales already enter operating margins.

A loss estimate needs actual orders, product mix, recoveries, undisclosed
terms and the amount already in margins or inventory reserves. The ratio
to $600m indicates scale only. It gives no probability or expected
fee. This review uses the signed exhibit and subsequent quarterly filing.

## How much can go wrong?

Use the [existing assumptions](../equity/CRUS-2026-12-23/inputs.json)
at the December 21 close of $111.34. Keep the $48m tax claim in all cases.
Vary only a one-time after-tax cash loss beyond the margin assumptions.
Trading costs are 10 bp each on purchase and liquidation. Returns cover
three years and are annualized. Entry ceilings are quoted prices in USD.

| Operating case | Extra loss | Terminal value/share | Gross | Net | Entry for 10% net |
|---|---:|---:|---:|---:|---:|
| Original base | $0 | $140.64 | 8.100% | 8.028% | $105.46 |
| Base with loss | $100m | $138.70 | 7.600% | 7.528% | $104.00 |
| Bear without loss | $0 | $63.69 | −16.990% | −17.045% | $47.75 |
| Original bear | $100m | $61.74 | −17.842% | −17.897% | $46.30 |

For base terminal value V per share, hurdle h and one-way cost c, the
remaining loss budget in USD millions is

    51.5 × [V − 111.34 × (1 + h)^3 × (1 + c) / (1 − c)]

| Assumed hurdle | Gross budget | After costs |
|---|---:|---:|
| 8% | +$20.00m | +$5.54m |
| 10% | −$388.77m | −$404.05m |

Negative amounts are improvements needed in terminal equity value.
The $5.54m is a sensitivity at fixed inputs. Even rounding the modeled
share count or updating September cash and subsequent buybacks together
could affect this small difference. It is too narrow to support a claim
of outperformance.

## Decision and checks

One existing company selected for the explicit wafer allowance. Before
calculation, predict less than $6m net room at 8%, require disclosed
support for any contractual loss estimate, and require both base versions
to exceed 10% net. The prediction held. Neither acceptance criterion
passed. Keep the original view. At the next earnings release, check
inventory reserves, margin without the temporary benefit and updated
commitment disclosures. Calendar 2027 is the first new reservation year.

Two dependent changes to published cases, zero new strategy trials or
untouched observations. The ADR-489 and ADR-491 calculations reproduced
a $100m / 51.5m change per share in each pair. Moving the signed budget
by $1,000 each way straddled all four hurdles. No historical files changed.
