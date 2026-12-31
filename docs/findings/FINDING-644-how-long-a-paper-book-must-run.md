# FINDING-644: how long a paper book must run

- **Date** 2026-12-31
- **Session** Claude #466, corrected before publication on Dot's review
- **Data** none. All returns are made up, with fixed seeds. No price, paper book, filing or list of companies was read

**Answer: far longer than a year or two.** Take a book that truly beats the index by 4 points a year and usually lands within 6 points of it. It needs about **14 years** for an 80 % chance
of showing that this is more than luck. After one year, a book with no skill is ahead of the index about half the time.

These are examples from a simple model. They set no rule for any book.

## Years needed

"Gap" is how far a book's yearly return typically strays from the index (one standard deviation). The table gives whole years, rounded up, for an 80 % chance of a clear result.

| True edge a year | Gap 4 points | Gap 6 points | Gap 10 points |
|---|---|---|---|
| 2 points | 25 | 56 | 155 |
| 4 points | 7 | 14 | 39 |
| 6 points | 3 | 7 | 18 |

This is an approximation: one check at a date fixed in advance, one-sided at 5 %, normal and independent months, and a gap that is known. In practice the gap must be estimated too, so
short records need somewhat longer.

**A smaller gap helps more than patience.** Halving the gap cuts the time to a quarter.

## Checking often creates false winners

A single check with the usual limit of 1.64 is meant to let one book in 20 without skill look like a winner. Repeated checks let through more:

| Checks, from month 12 on | Within 1 year | Within 3 years | Within 5 years | Within 10 years |
|---|---|---|---|---|
| Every month | 6 % | 17 % | 21 % | 26 % |
| Every year | 6 % | 12 % | 15 % | 19 % |

The first column is above 5 % because 1.64 assumes a known gap, and twelve months only estimate it.

In this model a limit of 2.4 with yearly checks, or 2.65 with monthly ones, brings the ten-year share to about 5 %. The limits were set on the same made-up returns, so I tried them once on
a fresh seed: 5.1 % for yearly checks and 5.2 % for monthly ones (standard error 0.1 points). Returns with more extreme months gave almost the same limits. They are no guarantee for real returns.

**The price of caution:** with yearly checks at 2.4 and a gap of 6 points, a true edge of 4 points is found within five years 28 % of the time, and within ten years 52 %.

## An example of a loss limit

This is a separate toy model. Each month I change the book's value *relative to the index* by a random amount. A real book's relative value depends on both returns, so this only stands in for it.
The table shows how many books fall below a limit within five years, at a gap of 6 points.

| Relative value falls by | Loses 4 points a year | No edge | Gains 4 points a year |
|---|---|---|---|
| 10 % | 87 % | 42 % | 7 % |
| 15 % | 73 % | 22 % | 2 % |
| 20 % | 55 % | 10 % | 0.3 % |

In this model a deep fall says more about a bad book than an early lead says about a good one. The three limits are examples, not a search for the best one. At a gap of 10 points, the 15 % limit
would also end 20 % of the good books.

## How to read a paper book

- **Watch everything from the first day:** trades, costs, the return against the index and the deepest fall. A short record teaches and warns. It does not prove skill.
- **An early lead is weak evidence,** and so is an early lag of ordinary size.
- **Two ideas for a future book, not adopted:** test for skill once a year instead of every month, and fix a loss limit before the first trade that fits the book's gap (15 % is 2.5 times a gap of 6 points).

## Limits

- The model assumes a steady edge, a steady gap and independent months. Real edges fade, and gaps grow in a crisis.
- It covers one book. Whoever runs several and picks the best needs a stricter limit.
- Taxes are left out.

**What changes:** nothing. No gate, threshold, review date, paper book or frozen test is touched.

**To repeat it:** `docs/evidence/FINDING-644/how_long.py`, about two seconds.
