# ADR-555 — Fuels held when their stocks are low and owed when they are high

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-552

## Context

Oil, gasoline and natural gas are kept in tanks and caverns. When stocks are low, a cold week or a broken pipe can move the price a lot, so those who hold the fuel ask more pay for that risk. When stocks are high, near contracts cost less than later ones, and a fund that renews its contracts every month loses the difference.
Gorton, Hayashi and Rouwenhorst (2013) found that 31 commodities earned more after their stocks had been low, on data from 1971 to 2010. The cause has nothing to do with shares.

## The idea

`scarce_fuels` keeps 100 % of the money in US shares. On top it takes a position in three funds, each worth a sixth of the money: USO (oil), UGA (gasoline) and UNG (natural gas). For the next month it holds a fund if stocks of its fuel are below usual, and owes it if they are above.

- **Usual** is the average stock in the same week of the five years before. The US energy agency publishes the same comparison every week. The idea has one setting.

## Options considered

1. Three fuels, a sixth of the money each. Chosen: these are the fuels with weekly public stocks and a fund on near contracts.
2. Add grains and metals. Their stocks are quarterly, or belong to exchanges that do not allow free use.
3. Hold only, never owe. Half of the cause is about high stocks, so that would test less of it.
4. Weights by the size of the gap. That adds a setting.

## The data

- **Stocks:** weekly stocks of crude oil (without the government's reserve), gasoline and working natural gas, and monthly natural gas, from the US Energy Information Administration. They are in the public domain and are kept in `docs/evidence/ADR-555/stocks.csv`.
- **Gas:** weekly figures start in 2010 and need five years before them, so monthly figures are used to the end of 2014.
- **Timing:** a week's figure counts seven days after the week ends (it is published after five or six). A month's figure counts three months later.
- **Funds:** monthly returns from Yahoo Finance. In 2021, USO made 64.7 % in my table and 63.8 % by its annual report, and UNG 35.8 % and 34.7 %. The reports use the value of the fund's assets, not its market price. I did not check UGA against its report. The table stays outside the public repository.
- **Shares and bills:** the registered monthly French file.

**What I have seen already.** The paper's summary, and the three funds' returns for 2015, 2019 and 2021. I know that UNG has lost nearly all its value since 2007. No result of the idea.

**Known flaws.**

- Three fuels are few, and oil and gasoline move together.
- **USO changed its rules in April 2020** and has held later contracts at times since. That weakens its link to stocks.
- The agency may have corrected old figures. Corrections to weekly stocks are rare.
- Owing UNG has paid in most years for its own reasons. If gas stocks were often high, the idea gets part of that.

## The test, run once from January 2011 to October 2026

- Every month is after the paper's data.
- Costs: 0.2 % of each trade, 3 % a year for borrowing a fund that is owed, and 0.5 % a year on every position besides the bill rate.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- **What to expect:** I put the chance of a pass at about one in five.
- A supported idea is not a lead. It would need other commodities, real futures prices, and a test against the S&P 500 that counts every idea tried, now 196.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted the months held (39 %, 39 % and 41 %) and the changes of side (22, 31 and 18). It printed no return.

## Consequences

- I will not try other windows, sizes or fuels with these funds on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and stocks. The finding stays.
