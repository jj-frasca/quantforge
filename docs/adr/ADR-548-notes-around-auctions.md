# ADR-548 — Ten-year notes owed before and held after each auction

- **Status** Accepted; frozen before the idea's result was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-543

## Context

The US Treasury sells ten-year notes once a month, on dates that everybody knows. Dealers must buy what others do not, so they sell older notes first and buy them back later. Lou, Yan and Zhang (2013) found that
yields rose in the days before auctions and fell after them, though nothing about the sale was news. A gain that comes from dealers' limits has little to do with shares, which makes it a fair second source of return.

## The idea

`notes_around_auctions` keeps 100 % of the money in US shares. On top it owes a ten-year note fund worth 100 % of the money for the five trading days up to and including an auction day, and holds it for the five trading days after. On all other days it has no position. It has one setting.

## Options considered

1. Five days on each side, ten-year notes. Chosen: the window is the usual one for this pattern, and ten-year notes are the best-known long auction.
2. Only the days after. Half the gain should lie before the auction, and holding alone would mostly test whether notes rose.
3. Other maturities. Three-year and thirty-year bonds are sold in the same week, so they are not separate tests. Two, five and seven-year notes are sold near the month's end, where ADR-543 already looked.
4. Start in 2009, after the paper's data. A later paper (Somogyi, Wallen and Xu) covers 1992 to 2010, so I start in 2011.

## The data

- **Auctions:** 192 dates of the Treasury's own auction records (fiscaldata.treasury.gov), November 2010 to October 2026, one in every month. New notes and reopenings count. Left out: one test sale in June 2019 that was announced on its own day. The dates are in `docs/evidence/ADR-548/auctions.csv`.
- **Notes:** daily closes of IEF with dividends, from Yahoo Finance. Its 10-year averages match the fund's filings: 2.91 % against 2.91 % to 2018, and 1.58 % against 1.56 % to 2023. The table stays outside the public repository. Its checksum is in `backend/scripts/auction_notes.py`.
- **Shares and bills:** the registered monthly French file.

**What I have seen already.** A search summary of the later paper says that yields rose before and fell after auctions "from 1992 to 2010", and that dealers have bought less at auctions since. That suggests a weaker pattern after 2010. I have not seen a figure for those years.
ADR-543 used this fund from 2019 on, for other days of the month.

**Known flaws.**

- The fund holds notes of seven to ten years, and moves a little less than the newest ten-year note.
- Auctions close at 1 p.m., so part of the rebound can fall on the auction day itself, when the idea still owes notes.
- Owing the fund costs a fee that the test covers only with its charge for borrowing.

## The test, run once from January 2011 to October 2026

- Costs: 0.02 % of each trade, four trades for each auction, and 0.5 % a year on the position besides the bill rate.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- **What to expect:** at the paper's strength the gain would be near 3 points a year after costs, and a pass likely. Given the later paper, I put the chance of a pass at about one in four.
- A supported idea is not a lead. It would need other countries' auctions and a test against the S&P 500 that counts every idea tried, now 184 with the gold ideas.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted the days with a position. It printed no return.

## Consequences

- I will not try other windows or maturities on these auctions.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and dates. The finding stays.
