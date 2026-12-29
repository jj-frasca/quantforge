# ADR-566 — Shares of countries whose currency has become cheap

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-538, ADR-546, ADR-564

## Context

A currency that has fallen a long way after inflation makes a country's goods cheap abroad, so its exporters earn more. Such currencies also tend to rise again over the years, which adds to the return of anyone who holds the shares in dollars.

Koijen and Yogo (2020) report that a high real exchange rate came before low returns on shares in dollars. Asness, Moskowitz and Pedersen (2013) report gains from holding cheap currencies themselves. I have read only summaries of both.

## The idea

`cheap_currencies` keeps all the money in US shares. On top it holds the shares of the third of countries whose real exchange rate fell most over five years, and owes those of the third where it rose most. All positions together are worth 50 % of the money. The choice is made again each month.

**Trades** use rates four months old. A rate needs consumer prices, and Australia and New Zealand publish those only once a quarter.

## Options considered

1. The change over five years. Chosen: it is the length used in the 2013 paper.
2. The level of the rate. It depends on the base year and says little across countries.
3. The currencies alone. ADR-538 closed its own rates to another try on currencies. This test uses another source and holds shares, but part of the return is the currency's.

## The data

- **Real exchange rates:** monthly, against many trading partners and adjusted for consumer prices, from the OECD's open data service. 18 countries, from 1970; Australia and the UK from 1972. The table stays outside the public repository, by checksum.
- **Returns:** Kenneth French's country files, as in ADR-546, and his monthly US file, by their registered checksums.

**What I have seen already.** ADR-509's, ADR-538's, ADR-546's and ADR-554's results for many of these countries. The papers' summaries. No result of this idea.

**Known flaws.**

- **The papers' authors have used most of these years.** Only the months after 2020 are new to both.
- These are today's figures. The weights of trading partners were worked out later for the early years.
- Since 1999 the countries of the euro share one currency, so they differ only by their inflation. There are fewer separate bets than countries.
- Futures did not exist for many of these countries before about 1990.
- All are countries that stayed rich and open.

## The test, run once from June 1977 to December 2025

- Costs: 0.1 % of each trade, and 0.2 % a year of the positions for rolling futures.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **ADR-564, ADR-565 and ADR-567 are frozen on the same day and judged by themselves.** Their causes differ. A reader who prefers to adjust for all four should multiply each p-value by four.
- **What to expect:** I put the chance of a pass at about one in twelve, because others have reported it.
- A supported idea is not a lead. It would need prices of real funds or futures, and a test against the S&P 500 that counts every idea tried, then 211.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 583 months with at least 13 countries ranked. It printed no return.

## Consequences

- These rates will not be used for another try on countries or currencies, in either direction.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests, together with ADR-567's. The finding stays.
