# FINDING-624: Robert Half's base case is a little above what past recoveries gave

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** yearly sales and profit, 2001 to 2025, from the company's yearly reports (SEC); no new share price
- **Follows** the [Robert Half page](../equity/RHI-2026-12-23/README.md)

**Answer: at the 5 % sales growth the page assumes, past recoveries point to a margin of 4.2 % to 4.7 %, not 5 %.** The base case then returns about 10 % to 14 % a year instead of 15.7 %.
Which end is right depends mostly on the tax rate.

## What it kept in earlier recoveries

When sales recover, only part of each added dollar becomes profit, because staff must be paid.

| Recovery | Sales growth a year | Kept of each added dollar, before tax |
|---|---|---|
| 2002 to 2005 | 20.6 % | 27 cents |
| 2009 to 2012 | 10.6 % | 26 cents |
| 2020 to 2022 | 19.0 % | 22 cents |
| **Needed by the base case, 27 % tax** | **5.0 %** | **29 cents** |
| **Needed by the base case, 35 % tax** | **5.0 %** | **35 cents** |

## What that does to the value

These use 26 cents and the page's multiple of 14.

| | Margin after three years | Return a year from $33.58 | Price that earns 10 % |
|---|---|---|---|
| Tax stays near this year's 35 % | 4.2 % | +9.8 % | $33 |
| Tax falls to 27 %, as in 2022 | 4.7 % | +13.6 % | $37 |
| The page's base case | 5.0 % | +15.7 % | $39 |

- **Tax matters because it falls when profit recovers.** The company paid 26 % to 27 % of profit in 2021 and 2022, and 32 % in 2025.
- **A 5 % margin needs sales growth of about 6 % a year at the lower tax rate,** and 7.5 % at the higher one.
- **All three past recoveries were at least twice as fast as the page's 5 %.** Today's is slower: sales grew 0.4 % last quarter, and the company's forecast points to about 3 % this quarter.

## Limits

- I set no rule before looking. I chose the three recoveries because sales had fallen sharply before each one, and I already knew roughly how the years after 2009 went.
- **My first draft used 35 % tax only** and said the base case asked for more than the company had ever kept. That was too strong. After tax, 2018 to 2021 kept 25 cents, and the page needs 23.
- **Last quarter points the other way.** Profit rose from $0.43 to $0.49 a share while sales grew only 0.4 %, so lower costs did most of the work. If that goes on, the margin can rise faster than my table shows.
- Three recoveries are few. The consulting business was small in the first and is now about 36 % of sales.
- The figures before 2008 come from the 2005 and 2008 yearly reports, and the later ones from the SEC's data on yearly reports. Calculation: [recoveries.py](../evidence/FINDING-624/recoveries.py).

**What changes:** the page shows this range next to its base case. The frozen inputs and the view, "watch", stay as they are.
