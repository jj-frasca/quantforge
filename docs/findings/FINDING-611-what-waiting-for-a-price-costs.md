# FINDING-611: what waiting for a lower price costs

- **Date** 2026-12-30
- **Session** Claude #465
- **Follows** [FINDING-606](FINDING-606-is-eight-percent-right-for-the-index.md), [FINDING-604](FINDING-604-a-treasury-note-is-hard-to-beat.md)

**Answer: waiting in Treasury bills costs about 2 to 3.5 points a year, so the money should wait in the index fund it would otherwise be in.** And a price
that reaches its target proves little: with ordinary swings, most targets are touched within three years even if nothing about the company changes.

This is arithmetic on our own published pages. No price history was read, nothing was tested, and the idea ledger does not change.

## The cost

A 3-month bill yielded 4.47 % on [29 December 2026](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2026).
FINDING-606 expects about 6 to 7 % a year from the index, and the pages assume 8 %.

| Money waiting, for one year | At 6.5 % for the index | At 8 % for the index |
|---|---|---|
| Given up by $10,000 in bills | about $200 | about $350 |

The index can fall while you wait, and bills cannot. The extra return is the pay for that risk, and in a single year it often does not come. Money you
need soon, or could not bear to see fall, belongs in bills anyway.

## Which pages this touches

Of 435 pages, 292 reach our bar of 10 % a year only at a lower price than on the page's date. The middle one needs a fall of about 11 %, and one in ten needs 28 % or more.

- **227 pages have a base case under 8 % a year.** By our own estimate those shares do no better than the index. There, waiting in the index costs nothing: it is the better holding today.
- **For the others among the 292**, the base case lies between 8 and 10 %. Waiting in the index gives up at most two points a year against buying now, if the base case is right. It avoids the
  risk of one company. [FINDING-601](FINDING-601-base-cases-without-bought-growth.md) shows that the base cases lean hopeful.

## A reached target is weak news

The table shows how often a price touches a level below today's by swings alone. The company is worth 6.5 % more each year and nothing else happens.

| Fall needed | Yearly swing 25 % | 35 % | 45 % | Average wait at 35 % |
|---|---|---|---|---|
| 10 % | 76 % | 86 % | 91 % | 0.7 years |
| 20 % | 54 % | 71 % | 81 % | 1.4 years |
| 30 % | 34 % | 55 % | 69 % | 1.9 years |
| 50 % | 8 % | 25 % | 42 % | 2.7 years |

*Chance of touching the price within three years. The wait ends when the price is touched, or after three years.*

At a swing of 35 %, the 292 targets would be touched in 81 % of cases, after nine tenths of a year on average.

- **If the business is unchanged,** the lower price is a real gain. The base case then pays 10 % a year.
- **If the price fell because the business got worse,** the old target is wrong. The table cannot tell the two apart. Only the company's new filings can.
- Earlier tests found no gain from buying industries merely because they had fallen (`deep drawdown` and `long reversal` in the [ledger](IDEA-LEDGER.md)).

## What changes

- The equity README says where money should wait and that a reached target means "read the filings again", not "buy".
- No estimate, target or view changes.

## Limits

- The swings are assumptions, not measurements of these companies. The formula knows no sudden jumps and treats prices as watched at every moment.
  With one look a day a simulation gives 68 % where the table says 71 %.
- Some targets were set on facts that will change long before three years are over.
- Taxes are left out. Selling an index fund at a gain to buy a company costs tax outside a retirement account.

Script: [`waiting.py`](../evidence/FINDING-611/waiting.py).
