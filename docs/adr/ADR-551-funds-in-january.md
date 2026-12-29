# ADR-551 — Closed-end funds that lost most, held through January

- **Status** Accepted; frozen before any January result was computed here, and before ADR-549 was run
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-549

## Context

US investors can take losses off their taxes if they sell by the end of December. Closed-end funds belong mostly to private investors, so many are sold at once and few large buyers step in.
Starks, Yong and Zheng (2006) found that municipal bond funds of this kind earned 2.2 % on average in January, while the bonds inside them showed no such gain. Carrion and Zhang (2024) added 19 years and say that the effect became stronger.
The cause is a date in the tax law, and it is a different cause from ADR-549's lasting discounts.

## The idea

`funds_in_january` keeps 100 % of the money in US shares. At the last close of December it buys closed-end funds worth 50 % of the money on top, and it sells them at the last close of January. In the other months it does nothing.

- It holds, in equal parts, the fifth of all funds that lost most from January to November. December's own return is not used, because it is not known at the trade.
- It owes SPY, IEF, HYG and MUB to take out the moves of shares and bonds, by ADR-549's regression.
- A fund needs 36 months of values and typical trading of at least $250,000 a day in December. The idea has one setting.

## Options considered

1. The biggest losers among all funds. Chosen: the cause works through losses, and it should hold for any fund that private investors own.
2. Municipal funds only, as in both papers. That would mostly repeat years that the second paper has already seen.
3. Buying in the middle of December. Prices may be lowest then, but the best day is a setting that I would have to choose.
4. All funds in equal parts. The result shows this figure for comparison. It decides nothing.

## The data

The tables, repairs and checks are ADR-549's. A check on the real files counted 36 to 47 funds held out of 184 to 236, and no held fund lacks its January return. It printed no return.

**What I have seen already.**

- The papers' summaries, and a fund manager's statement that discounts narrowed in January in 16 of 20 years to 2021.
- One story of a fund whose discount jumped in December 2018 and came back in January 2019.
- No January return of these funds, alone or together.

**Known flaws.**

- **Not all the years are new.** The second paper probably ends around 2019, so only about seven Januaries follow it. The papers cover municipal funds, and this test covers all kinds.
- **Only 14 Januaries.** A few good ones could decide the result. The rule below asks for more than a good average.
- Only funds that still exist are included, as FINDING-541 warns. The harm is smaller here, because a fund is held for one month and the January result counts only for funds that lived through it. Funds that closed later are still missing.
- The last trade of the year may be at a seller's price, which makes January look better by part of the gap between buyers' and sellers' prices. The cost of 0.25 % for each trade should cover that.

## The test, run once from March 2012 to October 2026 (Januaries 2013 to 2026)

- **Costs:** 0.25 % to buy and to sell the funds, 0.02 % for each trade in an index fund, and 0.5 % a year on everything borrowed or owed, besides the bill rate.
- The idea is **supported** only if both are true:
  - it passes ADR-535's rule, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves;
  - at least 10 of the 14 Januaries gained.
- The most to hope for is small: a gain of 2 % in January on half the money is 1 point a year.
- I put the chance of a pass at about two in five.
- A supported idea is not a lead. It would need the funds that closed, real trading costs, and a test against the S&P 500 that counts every idea tried, now 189 with ADR-549 and ADR-550.
- I read the reviewer's notes in a separate step before the run.

## Consequences

- I will not try other groups, dates or sizes on these Januaries.
- If it passes, January 2027 is the first new year that can be checked, with a rule that is already fixed.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
