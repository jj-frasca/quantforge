# ADR-561 — US shares when fewer people than usual have the flu

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-558, ADR-560

## Context

McTier, Tse and Wald (2013) found that more flu in the US came with less trading and lower returns. They argue that ill people trade less and avoid risk. A report by their university says the study covered 13 years, and a draft is from 2011, so its data should end by 2011. I did not find the exact last month.

## The idea

`little_flu` holds US shares worth 150 % of the money when no more people than usual see a doctor for flu, and 50 % when more do.

- **The figure** is the share of visits to doctors for an illness like flu, for the whole country, each week.
- **Usual** is the average of the same week in the five years before. This is my own choice. It removes winter, which the ledger has already tested.
- **Trades:** a week ends on Saturday and its figure appears on the Friday after. The trade is at the close of the next Monday, or of the first trading day after it.

## Options considered

1. Against the same week of five years. Chosen: it separates flu from the season.
2. The plain level, as in the paper. It is high every winter, so it would mostly repeat `winter`.
3. New York only, where the paper found the strongest effect on trading. The public figure for that region is thinner and starts later.

## The data

- **Visits:** weekly figures of the US Centers for Disease Control and Prevention, in the public domain, read through the Delphi group's open service. January 2003 to October 2026, no week missing. Kept in `docs/evidence/ADR-561/flu.csv`.
- **Shares and bills:** Kenneth French's daily file, by its registered checksum.

**What I have seen already.** The paper's summary, and the general history of US shares since 2011. No result of the idea.

**Known flaws.**

- **These are the latest figures, not the first ones.** Late reports from doctors change a week's figure a little after it appears.
- More clinics have joined over the years, which can shift the level against the five years before.
- The figure also counted people with Covid in March 2020, during the crash. The paper's authors could not have known of that, but I do.
- A return to usual after an unusual year takes five years to leave the average.

## The test, run once from January 2011 to October 2026

- Costs: 0.02 % of each trade, and bills plus 0.5 % a year on borrowed money.
- Daily gains are added up by month. The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **ADR-560 is frozen on the same day and judged by itself.** Its cause and years differ. A reader who prefers to adjust for both should double each p-value.
- **What to expect:** I put the chance of a pass at about one in twenty.
- A supported idea is not a lead. It would need other countries and a test against the S&P 500 that counts every idea tried, now 205.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 3,980 days, 45 % of them at 150 %, and 77 changes. It printed no return.

## Consequences

- I will not try other windows, sizes or regions on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and table, together with ADR-560's. The finding stays.
