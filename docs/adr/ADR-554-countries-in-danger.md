# ADR-554 — Countries in the news for danger, held on top of US shares

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-546, ADR-553

## Context

ADR-553 asks whether US shares pay more after much news of danger. The same authors also count such articles for each country. If investors shun a country because it is in the news for war or threats, its shares should pay more afterwards than those of quiet countries.
Comparing countries with each other also takes out the ups and downs of the whole world's shares.

## The idea

`countries_in_danger` keeps 100 % of the money in US shares. On top it holds the third of 16 countries where news of danger rose most, and owes the third where it rose least. All these positions together are worth 50 % of the money, as in ADR-546.

- **The rise** is a country's average count over the last 12 months, divided by its average over the 60 months before that. Large countries are always in the news more, so only the change counts.
- A choice at a month's end uses counts to the month before. The idea has one setting.

## Options considered

1. A year of news against the five years before. Chosen, because a small country has only a few articles in some months.
2. The size of the count itself. That would nearly always hold the UK, France and Germany.
3. Policy doubt by country. Those indexes start between 1985 and 2003, which leaves too few countries for a long test.

## The data

- **Counts:** the share of articles in ten US, UK and Canadian papers that name a country and danger, January 1985 to October 2026, in `docs/evidence/ADR-554/danger.csv`. Source: Dario Caldara and Matteo Iacoviello, matteoiacoviello.com/gpr.htm (Creative Commons BY), columns `GPRC_`.
  I changed only the layout and rounded to five decimals.
- **Countries:** the 16 of ADR-546 for which counts exist. Austria, Ireland, New Zealand and Singapore have none.
- **Returns:** Ken French's country files, as in ADR-546, and his monthly US file. Both stay outside the public repository.

**What I have seen already.** ADR-546's results for these countries: strong countries gained before 2000 and not after. ADR-546 ruled out another try on its three causes; this is a different one. I have not compared the counts with any return.

**Known flaws.**

- The index was built around 2018 to 2022, looking back.
- The papers are in English, so they see some countries better than others.
- All 16 are rich countries that stayed open to investors. The countries where danger hit hardest are missing.
- Many small markets cost more to trade than the test charges.

## The test, run once from March 1991 to December 2025

- Costs: 0.1 % of each trade and 0.2 % a year on the positions, as in ADR-546.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- **What to expect:** I put the chance of a pass at about one in eight.
- A supported idea is not a lead. It would need other countries and a test against the S&P 500 that counts every idea tried, now 195 with ADR-549 to ADR-553.
- I read the reviewer's notes in a separate step before the run.

A check on the real files found five countries held in the first month, no missing return, and trades worth 1.4 times the money a year. It printed no return.

## Consequences

- I will not try other windows or groups with these counts and countries.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and counts. The finding stays.
