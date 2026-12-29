# ADR-529 — Three ideas on slow answers to commodity prices

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-508, ADR-528

## Context

A change in the price of oil, metal or grain raises profits in some industries and lowers them in
others. It takes months to reach company accounts. Driesprong, Jacobsen and Maat (2008, *Journal of
Financial Economics*) found that share markets answered oil prices late, in data to 2003.

The World Bank publishes monthly price indices from 1960, free to use. The project has never used them.

## The ideas

| Idea | Price index | Why it might work |
|---|---|---|
| `energy_lag` | energy | Energy prices change profits for months, and investors work out slowly for whom. |
| `metals_lag` | metals and minerals | The same. |
| `farm_lag` | agriculture | The same. |

All three use one rule, and each has one setting. For every industry, fit its monthly gap to the US market,
over the last 120 months, on the index's three-month change that ended two months before that month.
Multiply this slope by the newest published three-month change. The highest results are held.
If that change is zero, use the last one that was not, because zero would rank nothing.

## Options considered

1. Test all three once on the whole span, and require both halves to agree. Chosen, as in ADR-528.
2. Use the price change that ends with the month of the decision. The bank publishes that figure
   a few days later, so nobody could trade on it. The skipped month may hide a fast effect.
3. Use a one-month change. It would change direction more often and cost more to trade.
4. Move the whole portfolio in and out of shares. Twenty-three such ideas failed in ADR-500.
5. Choose the exposed industries by hand. I know which ones did well, so that would not be a fair test.

## The data

- **Prices:** the bank's file `CMO-Historical-Data-Monthly.xlsx`, updated on 2 December 2026, sheet
  "Monthly Indices", under [CC BY 4.0](https://datacatalog.worldbank.org/public-licenses).
  The checksum is in `backend/scripts/commodity_batch.py`. The file itself is not committed.
- **Timing:** a decision at the end of a month uses prices up to the month before.
- **Returns:** the same French industry and market files as ADR-499.

**Known flaws.**

- The bank weights its indices by recent trade and revises old prices. An investor of 1980 had other figures.
- The energy index is rounded to one decimal. Oil prices hardly moved before the early 1970s, so the
  energy idea starts later.
- An industry's answer to a price can change, and 120 months react to that slowly.
- The French returns are today's revised history, and are familiar from earlier batches.

## The rule and the test

Each month, hold the 10 industries that rank highest, in equal parts. Trading costs 0.1 % of
each amount bought or sold, and the portfolio pays it out of its own money. The run stops if a
held industry has no return, or if fewer than 30 industries can be ranked. One run ends in October 2026.
Metals and farm goods start in January 1972, and energy in January 1984.

An idea is **supported** only if all of these hold against the whole US market:

1. its p-value, by ADR-499's test, is at or below 0.05 after Holm's adjustment for three ideas;
2. its gap to the market is positive in both halves of its span;
3. it also beats all industries held in equal parts.

The return weighted by market value is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would first compare it with the S&P 500 total
  return and with each industry's own 12-month trend, and apply every gate, including the
  count of all ideas tried. Forward evidence would come after that.
- **Failure ends the ideas.** I will not try other indices, spans or delays.
- **Power:** the spans are shorter than in ADR-528, so a true ratio of 0.3 passes less than half the time.

## Consequences

- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
