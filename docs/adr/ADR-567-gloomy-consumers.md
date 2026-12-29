# ADR-567 — Shares of countries with gloomy consumers

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-534, ADR-535, ADR-546, ADR-566

## Context

When people in a country expect the worst, many of them have already sold their shares. Prices are then low, and recover with the mood. Schmeling (2009) found for 18 countries that shares returned less after consumers had been confident, and more after they had been gloomy. He looked at each country over time. This test compares countries with each other.

I have read a summary of the paper. A later survey of such papers says its data ran from 1985 to 2004. I could not confirm that.

## The idea

`gloomy_consumers` keeps all the money in US shares. On top it holds the shares of the third of countries where confidence is furthest below its average of the five years before, and owes those of the third where it is furthest above. All positions together are worth 50 % of the money. The choice is made again each month.

**Trades** use figures four months old. Surveys appear in the same month, but the OECD smooths its figures, so the newest ones can still change.

## Options considered

1. Against each country's own five years. Chosen: people in some countries always answer more gloomily than in others.
2. The change over a year. That mostly follows recent share prices.
3. Time US shares with the US survey. ADR-534 has tested one US survey of that kind, and it is one series.

## The data

- **Confidence:** the OECD's monthly consumer confidence, adjusted so that countries can be compared, from its open data service. 17 countries; most start between 1972 and 1982, and Sweden in 1995. Norway, Hong Kong and Singapore are not covered. The table stays outside the public repository, by checksum.
- **Returns:** Kenneth French's country files, as in ADR-546, and his monthly US file, by their registered checksums.

**What I have seen already.** ADR-509's, ADR-546's and ADR-554's results for many of these countries. The paper's summary. No result of this idea.

**Known flaws.**

- **The OECD scales each country with its whole history,** later years included. The comparison with five earlier years removes the level but not the scale.
- Some countries asked only once a quarter, and the months between were filled in.
- The first half contains the paper's own years.
- Futures did not exist for some of these countries in the first years.
- All are countries that stayed rich and open.

## The test, run once from January 1988 to December 2025

It starts when at least nine countries have five years of figures and a share return.

- Costs: 0.1 % of each trade, and 0.2 % a year of the positions for rolling futures.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **ADR-564 to ADR-566 are frozen on the same day and judged by themselves.** Their causes differ. A reader who prefers to adjust for all four should multiply each p-value by four.
- **What to expect:** I put the chance of a pass at about one in fifteen.
- A supported idea is not a lead. It would need prices of real funds or futures, and a test against the S&P 500 that counts every idea tried, then 212.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 456 months with 11 to 17 countries ranked, and trades of 1.0 times the money a year. It printed no return.

## Consequences

- These figures will not be used for another try on countries, in either direction.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests, together with ADR-566's. The finding stays.
