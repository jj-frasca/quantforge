# ADR-568 — Closed-end funds after an outside investor reports a large stake

- **Status** Accepted; frozen before any return after a report was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-549, ADR-551

## Context

Many closed-end funds trade below the value of what they own. An investor with a large stake can press the managers to close the fund, or to buy back shares near full value. Anyone who owns more than 5 % and wants to influence a fund must say so in a public report to the SEC (Schedule 13D).

A study by the funds' own trade body says that discounts narrowed between such a report and the buyback, from 2015 to 2023, and widened again afterwards. I have read only a summary of it.

ADR-549 tested the discount itself and failed. ADR-549 ruled out other cut-offs, windows and hedges on discounts. This idea does not look at discounts. It follows a public act by somebody else.

## The idea

`activists_arrive` keeps all the money in US shares. On top it holds closed-end funds for 12 months after an outside investor's first report, worth up to 50 % of the money.

- **Which reports:** first reports only, not later changes. Reports by banks and insurers are left out, because they mostly buy a fund's preferred shares. So are reports by a fund's own manager and its family. That leaves 153 reports since June 2010, half of them by one investor, Saba.
- **How much:** each fund gets an equal part, and a tenth of the money on top at most. With fewer than ten funds, the rest is not used.
- **Trades** are at a month's last close. A report from the last weekday of a month counts for the next month.
- It owes SPY, IEF, HYG and MUB to take out the moves of shares and bonds, by ADR-549's regression.
- A fund needs 36 months of values and typical trading of at least $250,000 a day.

## Options considered

1. Twelve months. Chosen: campaigns are usually fought around a yearly meeting.
2. Sell when the investor reports a sale. That needs a reading of 1,400 later reports, and many rules.
3. Only investors known as activists. I would be choosing by what I know today.

## The data

- **Reports:** the SEC's public records for the 268 funds of ADR-549, 265 first reports. The table with date, fund, filer and group is in `docs/evidence/ADR-568/filings.csv`. I sorted the filers into groups by what they are, before any return after a report was computed.
- **Funds and hedges:** the tables of ADR-549, by their registered checksums. They stay outside the public repository.
- **US shares and bills:** Kenneth French's monthly file, by its registered checksum.

**What I have seen already.** ADR-549's and ADR-551's results: these funds as a group trailed after the hedge and its costs. The summary of the trade body's study. No return after any report.

**Known flaws.**

- **All 268 funds still exist.** The greatest successes of such investors are missing, because those funds closed or merged at full value. Failures that closed for other reasons are missing too. FINDING-541 explains why their last quote would not repair this.
- **There were few reports in most years.** About three funds are held in a typical early year and 25 in 2024. On average only half of the money on top is used, so 2023 and 2024 weigh heavily.
- The reports often come in groups on one day, so there are fewer separate bets than reports.
- A report may appear up to ten days after the stake was reached, and the price has often moved by then.

## The test, run once from March 2012 to October 2026

- **Costs:** 0.25 % of each trade in a fund, 0.02 % in an index fund, and 0.5 % a year on everything borrowed or owed, besides the bill rate. The funds' own charges are in their prices.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- I also report the idea against all allowed funds, with the same money and hedge. It decides nothing.
- **What to expect:** I put the chance of a pass at about one in ten.
- **Limit on any result: it holds only for funds that still exist.** A supported idea is not a lead. It would need the funds that closed, and a test against the S&P 500 that counts every idea tried, then 213.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 176 months with 0 to 32 funds held, and no held fund without a return. It printed no return.

## Consequences

- I will not try other holding times, filers or sizes on these reports.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and table. The finding stays.
