# FINDING-410 — Can dealer spending offset CarGurus' marketing costs?

**Keep CarGurus on watch.** At the December 21 price of $33.64, the
[existing marketing scenario](../equity/CARG-2026-12-23/inputs-marketing.json)
needs 8.36% annual revenue growth for three years to return 10% a year
after trading costs. US subscription activity grew faster in Q3. Fourth
quarter guidance spans that threshold. Neither tells us that the business
can sustain that pace through 2029.

## What has to grow

Hold the [December 23 dossier](../equity/CARG-2026-12-23/README.md) fixed
except for group revenue growth. Charge 10 bp on the funded purchase and
10 bp on the sale. Read the assumed 8% index and 10% required returns as
annual net hurdles. All three cases start at a 20.5% owner earnings margin.

| End margin and exit multiple | Net annual return at 6% growth | Growth needed for 8% net | Growth needed for 10% net |
|---|---:|---:|---:|
| 20.5%, 13.8× | 12.14% | 1.68% | 3.77% |
| 18%, 13.8× | 7.83% | 6.18% | 8.36% |
| 18%, 10× | −0.61% | 16.44% | 18.85% |

The marketing scenario assumes that higher sales and marketing costs
consume 2.5 percentage points of margin after tax over three years.
At the same multiple, that raises the growth requirement for 10% net by
4.59 percentage points. If buyers pay only 10× at exit, even the latest
quarter's 11.53% group growth would fall well short if sustained.

## Dealers spent more, and dealer numbers rose

The [September 10-Q, operating metrics and geographic revenue](https://www.sec.gov/Archives/edgar/data/1494259/000119312526449875/carg-20260930.htm)
reports 26,402 US paying dealer accounts against 25,743 a year earlier
(+2.56%). Quarterly average revenue per subscribing dealer rose from
$7,742 to $8,308 (+7.31%). Multiplying the two growth factors gives
**10.06%** growth. The prediction that this proxy would miss 8.36% was
wrong. Assuming nearest-dollar rounding, even the low end is 10.04%.

The quarter-end count measures active paid subscriptions at one date.
The company's revenue metric uses the average of opening and closing
counts. Adding [June counts](https://www.sec.gov/Archives/edgar/data/1494259/000119312526338067/carg-20260630.htm)
of 26,151 and 25,478 gives averages of 26,276.5 and 25,610.5 respectively.
Multiplying by reported spend gives about $218.31m versus $198.28m
(+10.10%). That numerator comes primarily from subscriptions. Total US
revenue grew 10.48% ($232.490m versus $210.441m). Group revenue including
international rose to $258.366m from $231.653m. These measures cover
different products or geographies. None isolates price increases from
product mix, upselling or changes in which dealers subscribe.

## Guidance is too close to call

[2025 continuing revenue](https://www.sec.gov/Archives/edgar/data/1494259/000119312526059435/carg-20251231.htm)
of $906.980m less $665.886m through September leaves $241.094m for Q4.
Subtract $752.892m through September 2026 from the
[November 5 full-year guidance](https://www.sec.gov/Archives/edgar/data/1494259/000119312526449825/carg-ex99_1.htm)
of $1,011.5m–$1,016.5m. Compare both presentations in the same release.

| Q4 2026 group revenue | Low | Midpoint | High | YoY growth, low / mid / high |
|---|---:|---:|---:|---:|
| Implied by full year | $258.608m | $261.108m | $263.608m | 7.26% / 8.30% / 9.34% |
| Direct quarterly guide | $258.5m | $261.0m | $263.5m | 7.22% / 8.26% / 9.29% |

The $108,000 difference at each point is consistent with rounded guidance.
The primary midpoint misses by just six basis points of growth. That gap
has little economic weight. Both ranges straddle the requirement.

## Decision and reproducibility

Before calculation, require both the end-count proxy and the full-year
implied Q4 midpoint to exceed the unrounded 13.8× marketing case growth
requirement for 10% net to warrant another review. Only the proxy clears.
At the February 2027 review, check actual group growth and the original
two-quarter sales and marketing discipline and US visits conditions.
Keep the dossier's separate price and thesis-break rules intact.

For a growth factor x and exit multiple M, compute each year's earnings
E(t) = 1,014 × x^t × [0.205 + (end margin − 0.205) × t/3] in USD millions.
Solve for x on (0, 2) by bisection, then subtract one for growth.

    164.9 + E(1) + E(2) + (1 + M) × E(3)
        = 90.1 × 33.64 × (1.001 / 0.999) × (1 + annual hurdle)^3

All coefficients on positive powers are positive. Each target is bracketed
and has a unique positive root. All six roots reproduced their targets in
the ADR-489 evaluator to within 1e-13 annual return, with opposite sides
at ±1e-7 growth. At 6% the cost-adjusted saved values also agree.

One issuer chosen for sensitivity to marketing costs, three dependent
cases from commit 6fccf664f, two assumed hurdles, zero new strategy
trials or untouched observations. This is an inverse valuation check.
There is no new return sample, benchmark performance or evidence of alpha.
