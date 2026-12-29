# ADR-542 — Merger funds on top of shares, on the years after the paper

- **Status** Accepted; frozen before the idea's result was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-540

## Context

After a takeover is announced, the target's shares trade a little below the offer. Many holders sell at once and leave the last part of the gain to someone who will bear the
risk that the deal fails. Funds that buy such shares earn that part. This risk has little to do with the share market in most years, which makes it a candidate for a second source of return.
Mitchell and Pulvino (2001) measured about 4 points a year above fair pay, after costs, from 1963 to 1998. This project has never tested it.

## The idea

`deals_on_top` keeps 100 % of the money in US shares and holds two merger funds on top, in equal parts, worth another 100 %, all the time. It has one setting.

## Options considered

1. The two funds that existed by 1998: The Merger Fund (MERFX, from 1989) and Gabelli ABC (GABCX, from 1993). Chosen. Their prices include fees, trading costs and broken deals.
2. Build the trades from announced deals. That needs deal terms and prices of companies that no longer trade.
3. Add younger funds. They would make the span uneven, and I would be choosing by what lasted.
4. Hold the funds only at some times. The paper finds that they lose in sharp market falls, but a rule for that would be fitted to 2008 and 2020.

## The data

- Month-end levels with dividends from Yahoo Finance through `yfinance`. The table stays outside the public repository. Its checksum is in `backend/scripts/deals_on_top.py`.
- **Check:** both funds match the 10-year averages in their prospectuses (to 2009, 2018 and, for Gabelli, 2025) to within 0.01 points a year.
- **Shares and bills:** the registered monthly French file.

**What I have seen already.** Those filed averages: about 4.8 % a year to 2009, 3.2 % to 2018 and 3.6 % to 2025, before the cost of borrowing. I also know that a later paper (Jetley and Ji 2010) found that the
pay for this risk shrank after 2002. I have not seen how the funds moved with shares, or any result of the idea.

**Known flaws.**

- Both funds are survivors. Others that failed are not here, so the result leans towards a pass.
- Gabelli ABC also holds some shares without a deal.
- Shares and funds together reach 200 % of the money, and funds are hard to hold with borrowed money.

## The test, run once from January 1999 to October 2026

- Every month is after the paper's own data.
- Costs: the bill rate plus 0.5 % a year for borrowing. The funds' own costs are in their prices.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- A supported idea is not a lead. It would need other funds or real deals, and a test against the S&P 500 that counts every idea tried.
- I read the reviewer's notes in a separate step before the run.

A check on the real files compared the funds with their filings. It printed no result of the idea.

## Consequences

- These two funds will not be used for another try, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
