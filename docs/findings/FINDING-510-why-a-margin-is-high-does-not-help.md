# FINDING-510: knowing why a margin is high does not tell you if it will last

- **Date** 2026-12-28
- **Session** Claude #457
- **Data** SEC filings only; no prices or returns
- **Follows** [FINDING-416](FINDING-416-margins-return-to-average.md)

**Answer: no.** I expected a high margin to last longer when profit explains it than when it comes from collecting bills
early or spending little on equipment. A forecast that uses this was no better than one that ignores it.

## Why I asked

FINDING-416 showed that unusual margins mostly fade, and that my pages lean too much on good recent ones. Some pages defend such a margin because
"it comes from real profit, not from timing". This checks whether that argument has worked.

## How it was measured

I split the gap between a company's latest margin and its own five-year average into three parts: net profit, spending on equipment, and the
rest, which is mostly the timing of cash. I fitted two rules on cases that started in 2013 to 2018 and compared them on cases that started in
2019 to 2022. The rules, years and pass mark were written down before the first run. Companies in the sealed studies were left out.

| Rule for the margin three years later | Typical miss, 2019 to 2022 |
|---|---|
| Five-year average | 4.2 points |
| Average plus 48 % of the gap | 4.4 |
| Average plus a separate share of each part | 4.4 |
| Halfway between latest and average | 4.4 |
| Latest margin | 5.0 |

- **The split rule missed by 0.09 points more than the single rule.** The 95 % interval runs from 0.04 less to 0.18 more. To count as useful,
  it had to miss by at least 0.1 less.
- **All three parts faded by similar amounts.** The fitted share that stayed was 52 % for profit, 59 % for equipment and 44 % for the rest.

There were 3,037 cases to fit and 2,299 to judge, from 908 and 921 companies.

## What it means for the pages

- **"It comes from profit" is not by itself a reason to keep a high margin in a base case.** A page needs a stated fact, such as a signed contract or a closed loss-making unit.
- **The halfway margin is not too harsh.** In these later years the plain five-year average came slightly closer. I did not set out to test that, so
  it is a hint and no page changes.

## Limits

- **1,454 cases have no margin three years later,** because the company was bought, failed or changed how it reports. They are not in the table.
- **2019 to 2022 were unusual years,** with a pandemic and high inflation.
- **A write-off lowers profit and raises "the rest" by the same amount.** That blurs the split. Each part was held within 20 points to limit it.
- It looks at typical companies. It cannot say whether one company's reason is good.

**To repeat it:** `docs/evidence/FINDING-510/margin_parts.py`. The figures are in `result.json` beside it.

**30 December 2026 follow-up.** [FINDING-595](FINDING-595-margin-forecast-timing.md)
qualifies forecast timing, missing outcomes and the effect of clipping each
component. The original decision stands.
