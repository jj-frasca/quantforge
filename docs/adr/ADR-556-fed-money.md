# ADR-556 — More US shares while the Federal Reserve adds money to banks

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-541, ADR-553

## Context

Many market writers follow "net liquidity": what the Federal Reserve owns, less the money parked in the Treasury's account there and in overnight repos. When it rises, banks hold more money, and some of it is said to end up in shares.
Charts of both lines look alike since 2009, but two rising lines always do. I found no formal test of whether a change in this money comes before a change in share prices.

## The idea

`money_added` holds US shares worth 150 % of the money when net liquidity rose over the last 13 weeks, and 50 % when it fell. It chooses at each month's end for the next month. It has one setting.

## Options considered

1. The sign of the change over 13 weeks. Chosen: writers mostly quote three months, and a sign needs no limit value.
2. The level against a trend line. That is how the charts are drawn, and it needs more settings.
3. The Treasury's account alone. Its changes are part of the same sum.
4. Bank reserves from the same release. They are close to net liquidity by construction.

## The data

- **Figures:** the Federal Reserve Board's weekly release H.4.1, Wednesday levels, December 2002 to October 2026, taken from federalreserve.gov (public domain, not from FRED). They are in `docs/evidence/ADR-556/fed.csv`:
  total assets (`RESPPMA_N.WW`), the Treasury's general account (`RESPPLLDT_N.WW`) and reverse repos with others (`RESPPLLRD_N.WW`). No week is missing.
- **Timing:** the release comes out on Thursday afternoon. Here it counts three days after the Wednesday.
- **Shares and bills:** the registered monthly French file.

**What I have seen already.** One commentary that tested a broader index of its own: a link of 0.30 with the next year's returns since 2008, and none before. I know the history of the Federal Reserve's purchases and of share prices, including the large rises of both in 2009, 2013, 2020, and the falls of both in 2022.
So this is not a blind test.

**Known flaws.**

- Fewer than 18 years, with four or five large waves of purchases. A pass could come from a few events.
- The Federal Reserve adds money when markets fall. That alone makes shares rise afterwards, whatever the cause.
- The index was invented after most of these years.

## The test, run once from January 2009 to October 2026

- It starts in 2009 because the Federal Reserve ran its policy in another way before the end of 2008.
- Costs: 0.1 % of each trade, and 0.5 % a year besides the bill rate on borrowed money.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- **What to expect:** I put the chance of a pass at about one in six.
- A supported idea is not a lead. It would need other countries' central banks and a test against the S&P 500 that counts every idea tried, now 197 with ADR-555.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted 56 % of the months at 150 % and 53 changes. It printed no return.

## Consequences

- I will not try other windows, parts or sizes with these figures on US shares.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and figures. The finding stays.
