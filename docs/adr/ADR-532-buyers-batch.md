# ADR-532 — Two ideas from who buys an industry's goods

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-510, ADR-530

## Context

Some industries sell mostly to governments, such as arms and aircraft makers. Others sell much of what they make
abroad, such as makers of computers and machines.

- Belo, Gala and Li (2013, *Journal of Financial Economics*) found that industries which sell much to governments earned
  more than others under Democratic presidents, and less under Republican ones, in data to 2009.
- A fall in the dollar makes exports cheaper abroad. Contracts and hedges delay the gain for a year or more.

ADR-510 used the same official tables but left out sales to governments and exports. The project has tested neither idea.

## The ideas

| Idea | Holds | Why it might work |
|---|---|---|
| `state_customers` | under a Democratic president, the industries with the largest share of sales to governments; under a Republican one, those with the smallest | Investors expect too little of public spending under one party and too much under the other. |
| `weak_dollar` | after the dollar fell over 12 months, the industries with the largest share of exports; after it rose, those with the smallest | A cheaper dollar helps exporters for a long time, and investors notice slowly. |

Each has one setting.

## Options considered

1. Test both once on the whole span, and require both halves to agree. Chosen, as in ADR-528 to ADR-531.
2. Count what an industry sells to governments through other industries, as the paper did. It needs another
   table and more choices. Direct sales pick out mostly the same industries.
3. Use the bureau's modern yearly tables. They would let 1980 know today's figures. The printed ones do not.
4. Test only the years after 2009. That is 17 years and four changes of party, too few to show anything.

## The data

- **Sales:** the Bureau of Economic Analysis use tables for 1967 to 1992, each used from the end of the December of the
  year it was printed, as in ADR-510. `linked_table.py --final` builds `docs/evidence/ADR-532/buyers.csv.gz`.
  Changes in stocks and imports are left out of total sales. The 1967 table prints exports only after taking off
  imports, so `weak_dollar` starts with the 1972 table.
- **Dollar:** two monthly indices of the Federal Reserve Board, in the public domain and straight from
  federalreserve.gov: major currencies to December 2018, and advanced foreign economies after that. A
  12-month change never mixes the two. They are in `dollar.csv`.
- **Party:** the president in office at the end of each month.
- **Returns:** the same French industry and market files as ADR-499.

**Known flaws.**

- The last sales table describes 1992. It was printed in 1997 and stays in use to 2026.
- Twelve industries share a score with another, as in ADR-510. The order of French's file decides between them.
- The party has changed eight times in the span. That is few separate bets, and a pass would be weak evidence.
- I know the paper's result, and its years cover the first two thirds of the span.
- The French returns are today's revised history.

## The rule and the test

Each month, hold the 10 industries that rank highest, in equal parts. Trading costs 0.1 % of
each amount bought or sold, and the portfolio pays it out of its own money. The run stops if a
held industry has no return, or if fewer than 30 industries can be ranked. One run ends in October 2026.
`state_customers` starts in January 1975, and `weak_dollar` in January 1980.

An idea is **supported** only if all of these hold:

1. its p-value against the whole US market, by ADR-499's test, is at or below 0.05 after Holm's
   adjustment for two ideas;
2. its gap to the market is positive in both halves of its span;
3. it also beats the 47 paired industries held in equal parts.

The return weighted by market value is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would first compare it with the S&P 500 total
  return, look at the years after the paper alone, and apply every gate, including the
  count of all ideas tried. Forward evidence would come after that.
- **Failure ends the ideas.** I will not try other shares, spans or indices.
- **Power:** a true ratio of 0.3 passes less than half the time.

## Consequences

- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tables and tests. The finding stays.
