# ADR-560 — US shares when taxes held back from pay grow faster

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-556, ADR-558, ADR-561

## Context

Employers hold back income and payroll taxes and pay them to the Treasury within days. The Treasury publishes the amount every business day and does not wait for a survey. So the figure shows what workers earn weeks before the official reports, and it is hardly ever revised.

The ledger holds ideas on jobs, wages and hours. They use official figures that arrive late and were corrected later. I found comments that praise this tax figure, but no paper that tests it on share prices.

## The idea

`growing_pay` holds US shares worth 150 % of the money when pay taxes grow faster than a quarter ago, and 50 % when they grow more slowly.

- **Growth** is the sum of 13 weeks up to a Friday against the same 13 weeks a year (52 weeks) before.
- **Faster** means that this growth is higher than it was 13 weeks earlier.
- **Trades:** Friday's figure is published on Monday at about the market's close, so the trade is at Tuesday's close.

## Options considered

1. The change in yearly growth, over 13 weeks. Chosen: 13 weeks is ADR-556's window, and comparing the same weeks of two years removes most effects of the season.
2. The level of growth. Prices already reflect a boom that has lasted a year.
3. All tax receipts. Taxes on last year's gains and on companies arrive in lumps.

## The data

- **Taxes:** "withheld income and employment taxes" from the Daily Treasury Statement, October 2005 to October 2026, in the public domain. In February 2023 the Treasury split the table. From then on I add the deposits and the transfers between agencies, which the older line held together. Kept in `docs/evidence/ADR-560/withheld.csv`.
- **Shares and bills:** Kenneth French's daily file, by its registered checksum.

**What I have seen already.** The yearly totals of these taxes, and the general history of US shares since 2007. No result of the idea.

**Known flaws.**

- **Changes in tax law look like changes in pay.** The payroll tax cut of 2011, its end in 2013, the tax cut of 2018 and the delayed payments of 2020 each bend the growth figure for a year.
- Bonuses move between weeks around New Year.
- Nineteen years hold few turns of the economy.
- I chose the rule knowing how shares moved in 2008, 2020 and 2022.

## The test, run once from May 2007 to October 2026

- Costs: 0.02 % of each trade, and bills plus 0.5 % a year on borrowed money.
- Daily gains are added up by month. The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **ADR-561 is frozen on the same day and judged by itself.** Its cause and years differ. A reader who prefers to adjust for both should double each p-value.
- **What to expect:** I put the chance of a pass at about one in fifteen.
- A supported idea is not a lead. It would need another country and a test against the S&P 500 that counts every idea tried, now 204.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 4,907 days, 46 % of them at 150 %, and 224 changes. It printed no return.

## Consequences

- I will not try other windows, sizes or taxes on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and table, together with ADR-561's. The finding stays.
