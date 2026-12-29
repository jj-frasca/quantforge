# FINDING-469 — Gentex added $834m since 2019 while adjusted operating profit fell $22m

Gentex reported **$15.3m of amortization in 2025**. The missing tag
in [FINDING-420](FINDING-420-do-the-survivors-earn-on-new-money.md)
left a zero in the calculation. Restoring the expense moves the
estimated return on capital added since 2019 from **−3.39% to −1.95%**.
The business added about $834m over that span while annual operating
profit before amortization and write-downs fell about $22m.

## One input changes both sides

The [2025 annual report](https://www.sec.gov/Archives/edgar/data/355811/000035581126000010/gntx-20251231.htm)
gives annual expense on patents and other intangible assets immediately
below the intangible asset tables. Its $17.9m comparative for 2024
matches the [published capital rows](../evidence/FINDING-420/capital-years.json).
The $15.3m is already expensed in operating profit. Add it back once
to ending profit and once to cumulative capital invested. The 2025
row had zero in both amortization and write-downs.

The $88.8m depreciation disclosure plus $15.3m is consistent with
$104.042m combined on the cash flow statement given rounding of each
component to $0.1m. Using combined expense would also add back
depreciation. Neither the change in accumulated amortization nor
the estimate for next year measures this year's expense.

| Start at December end | Change in annual profit ($m) | Capital added ($m) | Return on added capital | Change (percentage points) |
|---|---:|---:|---:|---:|
| 2018 | −56.7 → −41.4 | 865.4 → 880.7 | −4.91% → −3.53% | +1.39 |
| 2019 | −37.0 → −21.7 | 818.9 → 834.2 | −3.39% → −1.95% | +1.44 |
| 2022 | 82.2 → 97.5 | 488.4 → 503.7 | 12.62% → 14.52% | +1.89 |

Both columns of dollar inputs use the published rounded amounts before
and after correction. Multiply the profit change by 75% and divide by
capital added. All denominators exceed 5% of absolute opening capital
under [the existing method](../../backend/app/research/equity/capital_returns.py).
Changes use ratios before display rounding. Even allowing $0.05m each
way on both the published 2019 profit change and the restored expense,
the most favorable sum is −$21.6m.

## Decision

Independent review fixed the three original starts and a strictly
positive 2019 result for reversal before looking up the expense.
**No reversal.** The stronger result since 2022 starts from lower
earnings and overlaps both longer comparisons. The three rows are
not independent observations. This single historical repair under
[ADR-522](../adr/ADR-522-capital-amortization-lineage.md) leaves
the original record and ranking intact. No strategy trial, untouched
period, trading costs or evidence of after-cost outperformance.
