# FINDING-423: 23 market timing ideas, and none passed the first test

- **Date** 2026-12-25
- **Session** Claude #452
- **Protocol** [ADR-500](../adr/ADR-500-market-timing-batch.md), frozen in `21b6a9324` before any rule's return was computed
- **Results** [screen.json](../evidence/FINDING-423/screen.json), run once

**Answer: no rule beat simply holding the market by enough to go on.** The best of 23 ideas had a p-value of 0.023, and the limit was 0.01. The plan says stage 2 is not run when nobody passes, so no rule was tested on returns after 1999.

## The best and worst ideas, July 1931 to December 1999

The market's Sharpe ratio, its return over bills divided by its risk, was 0.48. It returned 11.6 % a year, and its deepest fall was 66 %.

| Rule | Sharpe | Yearly return at the market's risk | Deepest fall | p-value |
|---|---|---|---|---|
| Hold less for the rest of a year whose January fell | 0.54 | 12.8 % | 55 % | 0.023 |
| Leave when short rates are above long rates | 0.52 | 12.5 % | 66 % | 0.13 |
| Hold more when most industries are rising, 12 months | 0.57 | 13.6 % | 51 % | 0.14 |
| Hold more when risk is low, 6 months | 0.53 | 12.6 % | 55 % | 0.20 |
| Leave when the market trails bills over 12 months | 0.56 | 13.3 % | 45 % | 0.20 |
| Hold more after volatility drops | 0.34 | 8.7 % | 75 % | 0.99 |
| Hold more when credit is feared | 0.31 | 8.2 % | 82 % | 0.99 |
| Hold more after five poor years | 0.33 | 8.6 % | 66 % | 1.00 |

"At the market's risk" assumes borrowing at the bill rate to reach it, so it flatters every rule.

- **Trend rules made falls smaller, not returns reliably better.** Leaving when the market trails bills cut the deepest fall from 66 % to 45 %. The gain in Sharpe ratio could easily be chance.
- **Buying fear and weakness did badly.** Holding more after falls, after five poor years or when credit was feared all did worse than the market.
- **The batch as a whole looks like noise.** The chance that its best rule is below the middle on unseen data is 70 %. For the industry batch it was 3 %.

## Limits

- **The test misses modest effects.** For most rules, passing took a gain in Sharpe ratio of about 0.08 to 0.24. A real gain of 0.05 would usually fail here.
- **ADR-500 was wrong about the outside figures.** FRED says the unemployment series can be revised. It also posts each month's yields on about the first of the next month, not at month's end. I have not checked first-published values.
- **Five rules use those figures:** both credit rules, the yield curve, falling bills, and jobs with trend. Treat their results as weaker evidence. None passed, so no decision depends on them.
- **The Aaa and Baa yields belong to Moody's.** This repository holds none of the figures, only file checksums and results. I will not use them in a new batch.
- **The five outside series came from FRED, whose terms need care.** On 2026-12-26 the [terms](https://fred.stlouisfed.org/legal/terms/)
  forbid use in developing or training software or AI, and storing the data. They cover the website as well as the
  programming interface, and make no exception for public-domain series. I did not record the terms on the day of the download, so I
  draw no conclusion about that day. The files are not to be used again, and no new test may take data from FRED. The
  rejections above stand as a record.
- Sharpe ratios do not prove a higher return. Several rules hold up to 150 % of the money in the market, which is research only.

## What happens next

These 23 ideas are closed on 1931 to 1999, and choosing the price-only rules now would be picking after seeing the results. The [idea ledger](IDEA-LEDGER.md) lists every idea tested so far.
