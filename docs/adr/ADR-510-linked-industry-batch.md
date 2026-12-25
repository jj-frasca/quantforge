# ADR-510 — Three ideas about news from customers and suppliers

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-25
- **Deciders** Claude session #453, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-508

## Context

When car sales fall, steel makers suffer next. Investors who follow only steel may notice
late. Menzly and Ozbas (2010, *Journal of Finance*) reported this pattern in US industries,
in data that ended in 2005.

The Bureau of Economic Analysis prints tables of what each industry sells to every other
one. They are free to use. The project has never used them.

## The ideas

| Idea | Holds industries whose | Why it might work |
|---|---|---|
| `customers_month` | customers rose most last month | Good news for an industry's customers reaches its own price a month late. |
| `suppliers_month` | suppliers rose most last month | The same, from the other side. |
| `partners_year` | customers and suppliers rose most over a year | The news spreads over many months, and is cheaper to follow slowly. |

Each has one setting.

## Options considered

1. Test all three once on the whole span, and require a gain both before and after the
   published study's data ended. Chosen.
2. Use only the years after 2005. That is the cleanest test, but 20 years would miss most
   real effects of moderate size.
3. Use one modern table for all years. It would let 1975 know the links of today.

## The data

- **Links:** the tables for 1967, 1972, 1977, 1982, 1987 and 1992, at their two-digit level.
  They were printed in 1974, 1979, 1984, 1991, 1994 and 1997. Each is used from the end of
  December of the year it was printed. The last one stays in use, because later tables sort
  industries in a new way.
- **Pairs:** `backend/scripts/linked_table.py` pairs 47 of Ken French's 49 industries with the
  bureau's by name. Gold and "other" have no match. Twelve industries share a pair with another, such
  as food, soda and beer, and those get one score. I chose the pairs without seeing a return.
- **Weights:** a customer counts by its share of the industry's sales to other industries. A
  supplier counts by its share of what the industry buys from others.
- **Returns:** the same French industry and market files as ADR-499.

**Known flaws.**

- Sales to households, governments and exports are left out. For tobacco and arms makers,
  almost nothing remains, so their customers' score means little.
- Links after 1997 are out of date, most of all for software and electronics.
- The files on the bureau's site may hold small corrections made after printing.
- The French returns are today's revised history.

## The rule and the test

Each month, hold the 10 industries that rank highest, in equal parts. Trading costs 0.1 % of
each amount bought or sold, and the portfolio pays it out of its own money. The run stops if a
held industry has no return, or if fewer than 30 industries can be ranked. One run covers
January 1975 to October 2026 against the whole US market.

An idea is **supported** only if all of these hold:

1. its p-value, by ADR-499's test, is at or below 0.05 after Holm's adjustment for three ideas;
2. its gap to the market is positive to December 2005, and also after it;
3. it also beats the 47 industries held in equal parts.

The return weighted by market value is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would first compare it with the S&P 500 total
  return and apply every gate, including the count of all ideas tried. Forward evidence would
  come after that.
- **Failure ends the ideas.** I will not try other spans, pairs or cut-offs.
- **Power, by simulation:** a true ratio of 0.4 passes the first two conditions about 74 times
  in 100, and 0.3 about 47 times. If monthly gaps repeat a tenth of the one before, these
  fall to 62 and 40.
- **The monthly ideas trade a lot.** Replacing the whole portfolio every month would cost
  about 2.4 % a year.
- **The returns are not new to me.** Industry momentum failed after 2000, and
  `partners_year` may overlap with it. The study's years are known to have worked, so the
  years after 2005 carry the most news.

## Consequences

- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, scripts, table and tests. The finding stays.
