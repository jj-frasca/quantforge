# ADR-541 — Three ideas from the prices of options

- **Status** Accepted; frozen before any of these ideas' results was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-500, ADR-535

## Context

An option on the S&P 500 works like insurance against a fall. Its price shows how much investors will pay for protection. None of the ideas tried so far used option prices.
ADR-500 tried past price swings, which is a different thing: insurance can be dear when recent swings are small.

## The ideas

| Idea | Holds | Why it might work |
|---|---|---|
| `dear_insurance` | 150 % of the money in US shares after months when insurance was dear, 50 % otherwise | Dear insurance means fear, and shares then pay more (Bollerslev, Tauchen and Zhou 2009). |
| `puts_on_top` | 100 % in US shares, and on top sells monthly puts on the S&P 500 worth 100 % | Buyers pay too much for protection, so sellers earn more (Bondarenko 2014). |
| `puts_when_dear` | the same, but sells puts only after months when insurance was dear | The seller earns most when the price is high. |

**Insurance is dear** when the VIX index squared, less the past month's actual variance, is above its own median of the last 60 months. Each idea has one setting.

## Options considered

1. These three ideas. Chosen: one uses the price as a signal, one takes the pay itself, and one joins them.
2. Futures on the VIX. They start in 2004, and the known losses of February 2018 would decide the answer.
3. The price gap between puts and calls (the SKEW index). I know of no strong reason for a direction.
4. Several windows for the median. That would be more tries on 30 years of data.

## The data

- Daily closes of the VIX, the S&P 500 and Cboe's PutWrite index (PUT) from Yahoo Finance through `yfinance`, turned into month-end figures. The table stays outside the public repository.
  Its checksum is in `backend/scripts/option_prices.py`.
- **Past variance:** the mean squared daily move of the S&P 500 in the month, times 252.
- **Check:** the put index matches the 15 yearly returns from 2011 to 2025 in Cboe's fact sheet to within 0.12 points.
- The put index has no price on 31 January 1997, so that month ends a day early.
- **Shares and bills:** the registered monthly French file.

**What I have seen already.** The fact sheet says that the put index earned 7.0 % a year from 2007, less than the S&P 500, and prints those 15 yearly returns. So I expect the two put ideas to look weak in
the second half. I also know the history of the VIX in 2008 and 2020.

**Known flaws.**

- The put index was launched in June 2007. Its figures before that were worked out afterwards.
- Selling puts loses when shares fall, so it adds to the same risk. The test against risk has to catch this.
- Selling puts worth 100 % on top of shares is more than most accounts allow.
- The paper on dear insurance used data from 1990 to 2007, and later work found weaker results.

## The test, run once from September 1996 to October 2026

- Costs: 0.1 % of each change, and 0.5 % a year on the money in shares above 100 % and on the puts.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value adjusted for three ideas at or below 0.05, and a gain in both halves.
- A supported idea is not a lead. It would need another market's options and a test against the S&P 500 that counts every idea tried.
- I read the reviewer's notes in a separate step before the run.

A check on the real files compared the put index with its fact sheet and counted changes. It printed no return of any idea.

## Consequences

- These series will not be used for another try, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
