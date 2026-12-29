# ADR-545 — Three ideas that hold gold on top of shares

- **Status** Accepted; frozen before any result of the ideas was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-538, FINDING-538

## Context

Since ADR-535 this project has looked for a second source of return to hold on top of US shares: notes, currencies, credit, option prices and mergers.
Gold is the largest such market still untested. It pays no interest, so theory promises little, but it has moved almost on its own for fifty years. A source like that can pay for itself even with a small gain.

## The ideas

Each keeps 100 % of the money in US shares and holds gold worth 25 % of the money on top. The choice is made at a month's end for the next month.

| Idea | Holds gold | Why it might work |
|---|---|---|
| `gold_on_top` | always | Gold moves on its own, so a little of it steadies shares and still pays. |
| `gold_in_trend` | after 12 months in which it beat bills | Buyers of gold follow each other for months (Moskowitz, Ooi and Pedersen 2012). |
| `gold_when_bills_lose` | when bills yield less than the last 12 months of inflation | Savers buy gold when bills pay less than inflation. |

Each has one setting.

## Options considered

1. A quarter of the money. Chosen: gold swings a little more than shares do, and a full 100 % on top would mostly add risk. I did not compute other sizes.
2. Use the World Bank's gold price. It is a monthly average, which makes any trend look better than it was. I used it only as a check.
3. Gold mining shares. They are mostly shares, so they belong to another test.
4. Silver and other metals. They depend on industry, and free month-end prices are short.

## The data

- **Gold to 1998:** the daily fixing in Frankfurt in marks a kilogram, from the Bundesbank (`BBEX3.D.XAU.DEM.EA.AC.C01`), last day of each month, changed to dollars at ADR-538's rates.
- **Gold from November 2004:** the bullion fund GLD, last close of each month, from Yahoo Finance. Its price already pays its yearly charge of 0.4 %. The same 0.4 % is charged for storing gold bought at the fixing.
- **Why not futures:** an earlier draft used the first futures contract. FINDING-538 showed that such a series mixes contracts, so a change of contract can look like a gain. A fund that owns bullion has no such step.
- **The gap:** I found no free daily price that I may use for 1999 to 2004 without that flaw. The two sources are never joined. A trend needs a year of prices, so the test leaves out January 1999 to November 2005 for all three ideas. Gold rose in most of those years, so the gap works against the ideas.
- **Inflation:** the consumer price index of the Bureau of Labor Statistics, `CUUR0000SA0`. One month's index counts only from the end of the next month. October 2025 was never published, so September's stands in.
- **Shares and bills:** the registered monthly French file.
- **Checks:** the fixing lies on average within 0.6 % of the World Bank's averages of the two months around it, in every decade. The fund fell behind the futures price by 0.42 % a year, which is its charge.
- The gold table stays outside the public repository. The checksums are in `backend/scripts/gold_on_top.py`.

**What I have seen already.** I know gold's history: large rises in the 1970s, the 2000s and since 2023, and a long fall between 1980 and 2000. That lifts the chance that holding it always will pass, so a pass would prove less than usual.
I have not computed any idea's return or its link to shares.

**Known flaws.**

- Frankfurt prices are for one-kilogram bars, which cost a little more than large bars in London. The extra changes over time.
- The rate charged for borrowing is a guess. A real account may pay more.
- Fifty years hold only three or four long moves in gold, so the ideas rest on few separate events.

## The test, run once on January 1975 to December 1998 and December 2005 to October 2026

- Costs: 0.1 % of each trade, and the bill rate plus 0.5 % a year for the gold held.
- The rule is ADR-535's, with the same code: each idea must earn more than the market and more for each unit of risk. It takes the larger p-value, adjusted for three ideas, which must be at or below
  0.05, and it must beat the market in both halves.
- A supported idea is not a lead. It would need a test against the S&P 500 that counts every idea tried, now 183.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted the months with gold (100 %, 49 % and 43 %) and the changes (0, 63 and 41). It printed no return.

## Consequences

- These gold prices will not be used for another try, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
