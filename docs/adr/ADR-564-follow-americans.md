# ADR-564 — Countries whose shares Americans buy

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-546, ADR-554

## Context

Curcuru, Thomas, Warnock and Wongswan (2011), a paper of the Federal Reserve Board, found that Americans raised the weight of a country in their holdings just before its shares did well. From 1990 to 2008 their foreign shares beat a world index by about 1.6 points a year. That suggests that someone who follows their choices, once published, could gain too.

**The paper used holdings, and this test uses trades.** It warns that the two agree only weakly, because money also flows in when Americans simply have more to invest. Holdings by month are public only from 2011.

An older view says the opposite: buyers of foreign shares chase what has already risen. I test the first view only. I have read most of the paper through a reading tool, not its tables.

## The idea

`follow_americans` keeps all the money in US shares. On top it holds the shares of the third of 20 countries that Americans buy most, and owes those of the third they sell most. All positions together are worth 50 % of the money, as in ADR-546 and ADR-554. The choice is made again each month.

- **The score** is what Americans paid for a country's shares in 12 months, less what they got for them, divided by the sum of both.
- **Trades** use figures two months old. The Treasury publishes a month in the middle of the second month after it.
- A country with less than 50 million dollars of trades in the year is not ranked, because the figures are rounded to a million. At least nine countries must be ranked.

## Options considered

1. Net buying over all trades. Chosen: it works for large and small countries, and needs nothing but this survey.
2. Net buying over what Americans own there. The Treasury's monthly figures on that start only in 2011, too late for a long test.
3. Add the newer survey from February 2023. It gives no separate buying and selling, so the score would change its meaning near the end.

## The data

- **Trades:** the US Treasury's survey of trades in long-term securities with foreigners, in the public domain, January 1977 to January 2023, when the survey ended. No month is missing for 18 countries. Ireland starts in 1988, and New Zealand in 2001. Belgium includes Luxembourg until 2000. Kept in `docs/evidence/ADR-564/flows.csv`.
- **Returns:** Kenneth French's country files, as in ADR-546, and his monthly US file, by their registered checksums.

**What I have seen already.** ADR-546's and ADR-554's results for these countries. No result of this idea, and no comparison of these trades with any return.

**Known flaws.**

- **The survey records where the other side of a trade sits, not where the company is.** Trades through London and Hong Kong count there. This blurs both, and the paper names it as a fault of these figures.
- These are the corrected figures, not the first ones.
- The paper's authors used the years 1990 to 2008, so the middle of this test is not new to them.
- Futures did not exist for many of these countries before about 1990.
- All 20 are countries that stayed rich and open.

## The test, run once from January 1981 to April 2023

- Costs: 0.1 % of each trade, and 0.2 % a year of the positions for rolling futures.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **What to expect:** I put the chance of a pass at about one in twenty-five.
- A supported idea is not a lead. It would need prices of real funds or futures, and a test against the S&P 500 that counts every idea tried, then 209.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 508 months with 10 to 20 countries ranked, and trades of 1.6 times the money a year. It printed no return.

## Consequences

- These trades will not be used for another try on countries, in either direction.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and table. The finding stays.
