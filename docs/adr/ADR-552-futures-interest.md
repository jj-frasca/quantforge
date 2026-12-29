# ADR-552 — Three ideas from the weekly reports on who holds futures

- **Status** Accepted; frozen before any result of the ideas was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-545

## Context

Every week the US futures regulator (CFTC) publishes how many futures contracts are open in each market, and how many of them large speculators hold on each side. The reports are free, in the public domain, and new to this project.
Hong and Yogo (2012) found that growth in open commodity contracts foretold higher commodity prices and lower bond prices. Their reason: firms hedge more when they expect more business, and prices are slow to show it. I believe their data ends in 2008.

## The ideas

Each keeps 100 % of the money in US shares and holds a fund on top for the next month, or nothing.

| Idea | Holds on top | When | Why it might work |
|---|---|---|---|
| `commodities_when_interest_grows` | commodity fund DBC, 50 % of the money | open contracts grew more over 12 months than usual | Demand shows in contracts before it shows in prices. |
| `notes_when_interest_fades` | Treasury note fund IEF, 100 % | open contracts grew less than usual | Fewer contracts point to a weaker economy, which helps notes. |
| `notes_when_speculators_are_short` | IEF, 100 % | speculators' net position in ten-year note futures is lower than usual | Speculators who are all short must buy back when they are wrong. |

- **Growth** is the average change over 12 months in the number of open contracts across 21 commodities.
- **"Than usual"** means against the middle value of the last 60 months. Each idea has one setting.

## Options considered

1. These three. Chosen: the first two follow the paper, and the third asks the best-known question about these reports.
2. Speculators in share futures. Several studies, one of them to 2012, found that they foretell nothing.
3. Contracts counted in dollars, as I think the paper does. The size of each contract and its price would be needed, and a price rise alone would then count as interest.
4. Funds for single commodities. That gives many ideas and little data for each.

## The data

- **Reports:** the CFTC's yearly files of futures positions, 1986 to December 2026, for 21 commodities and ten-year notes. No market has a gap of more than 11 days since 2003.
- **When a report is known:** a report shows Tuesday's positions and comes out on Friday. Here it counts seven days after its date. Reports were late in four spans, three when the government was shut (2013, 2018 to 2019, 2025) and one after a clearing firm was attacked (2023). Reports from those spans count only after the span.
- **Funds:** monthly returns with dividends of DBC and IEF from Yahoo Finance. ADR-548 checked IEF against its filings. DBC's returns for single years should lie near its published ones; I check that together with the result.
- **Shares and bills:** the registered monthly French file. The tables stay outside the public repository. Their checksums are in `backend/scripts/futures_interest.py`.

**What I have seen already.** The paper's summary. DBC's returns for six single years (2016 and 2019 to 2023), and that 2014 was its worst year. The broad history of notes since 2009. No result of any signal.

**Known flaws.**

- I could not open the paper, so its exact definitions may differ.
- The first two ideas use the same signal in opposite ways, so they are not separate tests.
- DBC is one fund with its own rules for choosing contracts.
- This project has used note returns of these years for other causes (ADR-535, ADR-543, ADR-548).

## The test, run once from January 2009 to October 2026

- Costs: 0.1 % of each trade, and the bill rate plus 0.5 % a year for the fund held.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value adjusted for three ideas at or below 0.05, and a gain in both halves.
- **What to expect:** probably nothing. I put the chance that any idea passes at about one in eight.
- A supported idea is not a lead. It would need other markets and a test against the S&P 500 that counts every idea tried, now 192 with ADR-549 to ADR-551.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted the months held (46 %, 54 % and 65 %) and the changes (about 30 to 34). It printed no return.

## Consequences

- I will not try other windows, markets or sizes with these reports on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
