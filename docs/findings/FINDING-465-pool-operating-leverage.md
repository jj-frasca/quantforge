# FINDING-465 — Pool's expenses grew faster than sales in both quarters

Pool Corporation needed two quarters with at least 2% sales volume
growth and operating expenses growing no faster than sales for the
[dossier's operating review](../equity/POOL-2026-12-23/README.md).
**Neither quarter met the expense condition.** The filings reviewed
do not establish consolidated unit growth. The expense result alone
settles the historical comparison.

| Year-over-year change | Q2 2026 | Q3 2026 |
|---|---:|---:|
| Net sales | +2.15% | +3.71% |
| Selling and administrative expenses | +4.04% | +5.15% |
| Expenses above a constant share of sales | $4.942m | $3.609m |
| Extra gross profit | $5.601m | $7.134m |
| Extra operating expenses | $10.592m | $12.926m |
| **Change in operating income** | **−$4.991m** | **−$5.792m** |

The two dollar comparisons answer different questions. Holding the
prior expense ratio constant measures how far costs exceeded the
growth condition. Subtracting actual incremental expenses from
incremental gross profit explains the decline in operating income.

## Reproduction

Use the three-month columns of the [June 10-Q](https://www.sec.gov/Archives/edgar/data/945841/000119312526322532/pool-20260630.htm)
and [September 10-Q](https://www.sec.gov/Archives/edgar/data/945841/000119312526435644/pool-20260930.htm)
in $m. The operating expense line is selling and administrative
expense between gross profit and operating income.

| Period | Sales | Gross profit | Expenses | Operating income |
|---|---:|---:|---:|---:|
| Q2 2025 | 1,784.530 | 535.161 | 262.491 | 272.670 |
| Q2 2026 | 1,822.938 | 540.762 | 273.083 | 267.679 |
| Q3 2025 | 1,451.131 | 429.183 | 251.196 | 177.987 |
| Q3 2026 | 1,504.957 | 436.317 | 264.122 | 172.195 |

For each quarter compare current expense times prior sales with
prior expense times current sales. Equality passes. Use filed
thousands before rounding. Retain the standalone quarter figures.
Subtracting the June six-month expenses from September nine-month
expenses gives $784.464m − $520.343m = $264.121m in 2026 and
$748.518m − $497.323m = $251.195m in 2025. Each difference falls
$0.001m below the respective Q3 figure.

The [June release](https://www.sec.gov/Archives/edgar/data/945841/000119312526313430/pool-ex99_1.htm)
and [September release](https://www.sec.gov/Archives/edgar/data/945841/000119312526428428/pool-ex99_1.htm)
describe a 15-month exclusion for acquired, new-market and closed
sales centers and rules for consolidations. Neither gives a separate
base-business income statement. Selling-day effects, exchange rates,
mix and rounded estimates of pricing prevent treating the residual
of reported sales growth less pricing as a verified unit count.

Independent review preceded arithmetic. One selected issuer after
FINDING-420. Nine-month growth was known. Both fixed quarters had
to clear both conditions. No later observations, valuation update,
market inputs, trading costs, holdout, strategy trial or alpha claim.
The original prospective review remains unchanged.
