# ADR-550 — Futures on expected swings, owed while markets are calm

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-541, FINDING-530

## Context

The VIX measures how much the S&P 500 is expected to swing over the next month. Futures on it rise when shares fall, so many investors hold them as insurance. When markets are calm, the futures cost more than the VIX itself and usually lose
that extra as they run out.
Simon and Campasano (2014) owed the futures in calm times, held them in stormy times, and took out the moves of shares with a second position. On 2006 to 2011 they found large gains after costs.
FINDING-530 showed that selling insurance against falls mostly adds the risk of shares. This idea differs because that risk is taken out.

## The idea

`volatility_basis` keeps 100 % of the money in US shares. On top it takes a position worth 10 % of the money in VIXY, a fund that holds the two nearest VIX futures:

- **Calm:** when the VIX is below the same measure for three months (VIX3M), it owes the fund.
- **Stormy:** otherwise it holds the fund.
- **Hedge:** a position in SPY takes out the fund's usual moves with shares, measured over the 60 days before.

The signal and the hedge use closes from a day before the trade. Both positions go back to their size at every close. The idea has one setting.

## Options considered

1. A tenth of the money, with a hedge. Chosen: the fund moves about 4 % on a normal day and has risen 43 % in one day, so a larger position could lose too much at once. I did not compute other sizes.
2. No hedge. FINDING-530 already answered that kind of question. The result will show this figure, but it decides nothing.
3. The paper's own signal, the futures price against the VIX for each day left. It needs daily futures prices, and VIX against VIX3M says nearly the same.
4. Learned signals from later papers. They have many settings.

## The data

- Daily closes of VIXY and SPY with dividends, and of the VIX and VIX3M, from Yahoo Finance, January 2011 to October 2026. VIXY's six share merges are adjusted for. No trading day is missing.
- **Check:** a rival fund on the same futures, VXX, moved with VIXY day by day from 2018 on (correlation 0.98). The gaps on single days have not been explained one by one.
- **Shares and bills:** the registered monthly French file. The table stays outside the public repository. Its checksum is in `backend/scripts/volatility_basis.py`.

**What I have seen already.** This is not a blind test.

- I know that VIXY has lost nearly all its value since 2011, and that funds which owed these futures gained a lot to 2017 and collapsed on 5 February 2018.
- A web search showed one figure for another rule on the same two measures: a return per unit of risk of 0.73 against 0.58 for SPY, from 2016 to 2026.
- I printed VIXY's eight largest daily moves, and how often each year was calm (79 to 100 % of days).
- I have not computed the idea's return, or the fund's return after the hedge.

**Known flaws.**

- The VIX closes 15 minutes after the funds. The one-day delay covers that.
- A fund can become impossible to borrow in a storm, which is when the position matters.
- A hedge from 60 calm days is too small when a storm starts.
- Monthly results hide the worst days, so the result also names the worst day.

## The test, run once from January 2012 to October 2026

- Every month is after the paper's data.
- **Costs:** 0.1 % of each trade in the fund and 0.02 % in SPY, 3 % a year for borrowing the fund (a public tracker showed 1.1 to 1.4 % in 2026), and 0.5 % a year on both positions besides the bill rate.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- **What to expect:** I put the chance of a pass at about two in five.
- A supported idea is not a lead. It would need real futures prices, a plan for a day like 5 February 2018, and a test against the S&P 500 that counts every idea tried, now 188 with ADR-549.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted days: the fund is owed on 93 % of them, with 176 changes of side. The hedge is usually 39 % of the money, owed. It printed no return.

## Consequences

- I will not try other sizes, signals or hedges on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
