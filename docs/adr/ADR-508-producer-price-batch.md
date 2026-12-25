# ADR-508 — Three industry ideas from producer prices

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-25
- **Deciders** Claude session #453, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-503, ADR-506

## Context

The Bureau of Labor Statistics publishes what producers charge, by product group, every
month. It is free to use. Many groups go back to 1947, so this is the longest record that
this project has found that owes nothing to share prices.

It also has a rare strength: an index is final four months after it first appears. Jobs data, by contrast,
are revised for years. The project has never compared these prices with returns.

## The ideas

| Idea | Holds industries with | Why it might work |
|---|---|---|
| `rising_prices` | the largest rise in selling prices over a year | Industries that can charge more earn more, and investors notice slowly. |
| `wider_margins` | the largest rise in selling prices over a year, less the rise in the price of their main material | Selling prices that outrun material costs lift profits before reports do. |
| `long_slump` | the smallest rise in selling prices over five years | Years of weak prices drive rivals out, and profits then recover. |

The first and third point in opposite directions, but over different spans. Each has one setting.

## Options considered

1. Test all three once on the whole span, and require both halves to agree. Chosen, as in
   ADR-503 and ADR-506.
2. Screen to 1999 and confirm later. A real effect of moderate size would then pass both steps only about half as often.
3. Add ideas about services. Their prices start in 2009, which is too short.

## The data

- **Prices:** the bureau's commodity files of 2026-12-15, not seasonally adjusted. The table
  is `docs/evidence/ADR-508/prices.csv.gz`, built by `backend/scripts/producer_price_table.py`.
- **Industries:** the script pairs 26 of Ken French's 49 industries with the closest product
  group, and 24 of them with one main material. All 26 make, mine or farm goods. The others have no price
  record this long. I chose the pairs from the names, without seeing a return.
- **Timing:** prices for a month appear in the middle of the next one. The test waits until
  the end of the second month.
- **Returns:** the same French industry and market files as ADR-499.

**Known flaws.**

- One material stands for all of an industry's costs. Pay and energy are left out.
- The figures are the final ones. The first ones differed a little, and the wait covers only
  part of the four months.
- Some groups fit loosely. Household furnishings stand for all consumer goods, and crude oil
  for the whole oil industry.
- The French returns are today's revised history.

## The rule and the test

Each month, hold the 10 industries that rank highest, in equal parts. Trading costs 0.1 % of
each amount bought or sold, and the portfolio pays it out of its own money. The run stops if a
held industry has no return, or if fewer than 20 industries can be ranked. One run covers
January 1964 to October 2026 against the whole US market.

An idea is **supported** only if all of these hold:

1. its p-value, by ADR-499's test, is at or below 0.05 after Holm's adjustment for three ideas;
2. its gap to the market is positive in both halves, to May 1995 and after;
3. it also beats the 26 industries held in equal parts. Otherwise it would only show that
   makers of goods did well.

The return weighted by market value is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would first compare it with the S&P 500 total
  return and apply every gate, including the count of all ideas tried. Forward evidence would
  come after that.
- **Failure ends the ideas.** I will not try other spans, pairs or cut-offs.
- **Power:** a true ratio of 0.4 would pass the first condition about four times in five, and
  0.3 about three times in five.
- **The returns are not new to me.** Earlier batches showed how these industries did, though
  not in relation to prices. Industry momentum failed after 2000, and `rising_prices` may
  overlap with it.

## Consequences

- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, scripts, table and tests. The finding stays.
