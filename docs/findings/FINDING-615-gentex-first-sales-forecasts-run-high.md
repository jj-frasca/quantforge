# FINDING-615: Gentex's first sales forecasts have usually been too high

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** Gentex's results releases, 2015 to 2026 (SEC); no share price
- **Follows** the [Gentex page](../equity/GNTX-2026-12-23/README.md)

**Answer: sales ended below the middle of the first forecast in 9 of 11 years, by 6 % in the median year.** Gentex expects $2.8B to $2.9B for 2027. The usual miss would make that about $2,675M. The page's
base case has $2,756M, so it is about 3 % above what the record suggests.

## The record

The [rule](../evidence/FINDING-615/rule.md) was written before I read the older forecasts. For 2015 and 2016 the first forecast came in January of the year itself. Later ones came a year ahead.
Many were given as growth in percent, and I turned them into dollars.

| Year | First forecast, middle, $M | Sales, $M | Difference | Against the January forecast |
|---|---|---|---|---|
| 2015 | 1,505 | 1,544 | +2.6 % | +2.6 % |
| 2016 | 1,680 | 1,679 | −0.1 % | −0.1 % |
| 2017 | 1,814 | 1,795 | −1.1 % | −1.1 % |
| 2018 | 1,960 | 1,834 | −6.4 % | −5.0 % |
| 2019 | 2,075 | 1,859 | −10.4 % | −1.1 % |
| 2020 | 1,983 | 1,688 | −14.9 % | −13.6 % |
| 2021 | 2,063 | 1,731 | −16.1 % | −12.6 % |
| 2022 | 2,099 | 1,919 | −8.6 % | −1.3 % |
| 2023 | 2,285 | 2,299 | +0.6 % | +4.5 % |
| 2024 | 2,420 | 2,313 | −4.4 % | −7.5 % |
| 2025 | 2,700 | 2,534 | −6.2 % | +4.5 % |

- **2025 was worse than it looks.** Sales include $267M from VOXX, bought in April 2025. Without it they were 16 % below the first forecast and 6.5 % below the January one.
- **Without 2020 to 2022,** the pandemic and the chip shortage, the median miss is 2.7 %. That gives $2,772M for 2027, about what the page has.

## What it means for the page

- **The base case stays, but it is not a cautious one.** Its growth of 4 % needs a normal year without a shock. With sales 3 % lower throughout, the base return falls from about 14 % to 13 % a year.
- **The 2027 range has a better start than most.** The first one, in January 2026, was $2.75B to $2.85B, and Gentex has raised it since. The current range is also closer to the year than the first
  forecasts in the table.
- **A cut in January would be nothing unusual.** The January range was lower than the first forecast in 7 of the 9 years that had both, by 4 % in the median year. I looked at this afterwards; it was not in the rule.
- **The page's own mark stays:** a 2027 forecast below $2.7B breaks the base case. A cut of the usual size would end near $2.74B, just above it.

## Limits

- Eleven years of one company, and three of them belong to two shocks in a row.
- Forecasts rest on outside estimates of car production, so part of each miss is the car market and not Gentex.
- The figures compare the middle of each range. Sales can be inside a range and still below its middle.

Figures: [`forecasts.csv`](../evidence/FINDING-615/forecasts.csv). Script: [`forecasts.py`](../evidence/FINDING-615/forecasts.py).
