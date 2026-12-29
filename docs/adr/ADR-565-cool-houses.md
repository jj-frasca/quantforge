# ADR-565 — Countries without a boom in house prices

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-509, ADR-535, ADR-546, ADR-564

## Context

A boom in house prices is mostly paid with debt. When it ends, banks lose money and families spend less. Investors may enjoy the boom and overlook what comes after. Davis and Taylor (2019) found that fast lending in 14 countries was followed by poor returns on shares. I found no paper that ranks countries by house prices in this way.

ADR-509 tested lending itself (`little_credit`) and building, year by year, and neither passed. House prices are a new kind of data here, but the story is close to that one.

## The idea

`cool_houses` keeps all the money in US shares. On top it holds the shares of the third of countries whose house prices rose least over three years, after inflation, and owes those of the third where they rose most. All positions together are worth 50 % of the money. The choice is looked at each month and can change once a quarter.

**Trades** use a quarter's prices six months after it ends. Most countries publish within four months.

## Options considered

1. Three years. Chosen: long enough for a boom, and short enough that a country can leave the list.
2. House prices against rents or incomes. The level differs between countries for reasons that never change.
3. Time US shares with US house prices. That is one series and few booms.

## The data

- **House prices:** real house prices by quarter from the OECD's open data service, 18 countries, 1970 to 2026. Austria starts in 2000. Hong Kong and Singapore are not covered. Some figures belong to national offices, so the table stays outside the public repository, by checksum.
- **Returns:** Kenneth French's country files, as in ADR-546, and his monthly US file, by their registered checksums.

**What I have seen already.** ADR-509's, ADR-546's and ADR-554's results for these countries. I also know that Ireland and Spain fell hard after their booms, and that Australia and Canada did not. No result of this idea.

**Known flaws.**

- **These are today's figures.** Old quarters were filled in and corrected later, and some countries published nothing like them in the 1970s.
- A boom ends once in a decade or two, so there are few separate bets.
- Futures did not exist for many of these countries before about 1990.
- All are countries that stayed rich and open.

## The test, run once from February 1976 to December 2025

- Costs: 0.1 % of each trade, and 0.2 % a year of the positions for rolling futures.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **ADR-564 is frozen on the same day and judged by itself.** Its cause differs. A reader who prefers to adjust for both should double each p-value.
- **What to expect:** I put the chance of a pass at about one in twenty-five.
- A supported idea is not a lead. It would need prices of real funds or futures, and a test against the S&P 500 that counts every idea tried, then 210.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 599 months with 12 to 18 countries ranked, and trades of 0.4 times the money a year. It printed no return.

## Consequences

- House prices will not be used for another try on countries, in either direction.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
