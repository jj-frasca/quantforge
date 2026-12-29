# ADR-540 — Three ideas that hold credit funds on top of shares

- **Status** Accepted; frozen before any of these ideas' results was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-538, ADR-539

## Context

ADR-535 opened a new kind of idea: keep all the money in US shares and add a second source of return on top. Government notes were the first source and currencies the second.
Lending to companies and home owners is the third large one. This project has used credit only as a signal for shares, never as something to hold.

## The ideas

Each keeps 100 % of the money in US shares. On top it holds funds worth another 100 %, chosen at the month's end.

| Idea | Holds on top | Why it might work |
|---|---|---|
| `junk_in_trend` | a high-yield bond fund while it has beaten bills over 12 months | News about weak borrowers reaches bond prices over many months (Jostova, Nikolova, Philipov and Stahel 2013). |
| `mortgages_on_top` | a government-backed mortgage fund, always | Owners are paid for the risk that borrowers repay early (Gabaix, Krishnamurthy and Vigneron 2007). |
| `better_credit` | the one of the two that did better over 12 months, if it beat bills | Money follows the stronger kind of credit slowly (Antonacci 2012 tested a rule like this). |

Each has one setting.

## Options considered

1. Two old funds that people could buy. Chosen: their prices are real and include fees and defaults.
2. Bond indexes. They need a licence, and nobody trades them.
3. More funds, such as long company bonds or tax-free bonds. They would repeat ADR-535, because interest rates drive them.
4. Yield gaps as the signal. ADR-500 has already tried credit gaps for shares.

## The data

- **Funds:** Vanguard High-Yield Corporate (VWEHX) and Vanguard GNMA (VFIIX), month-end levels with dividends from Yahoo Finance through `yfinance`. The table stays outside the public
  repository. Its checksum is in `backend/scripts/credit_on_top.py`.
- **Payments that the vendor leaves out of the high-yield fund:** $0.118 a share from realized gains in the year to January 1987, which I assume was paid in December 1986, and four monthly
  dividends (November 2002, January and February 2003, April 2010). I fill each with the amount paid in the months beside it, about $0.04.
- **Check against the funds' SEC filings:** with these payments added, both funds match their filed returns for all 15 years to January 2001 to within 0.25 points. They also match the filed
  10-year averages to December 2010 and December 2020 to within 0.11 points a year.
- **Start:** February 1986 is the first month of the first filed year, so the first choice is made in January 1987. Prices from 1980 exist, but I cannot check them.
- **Shares and bills:** the registered monthly French file.

**Known flaws.**

- I know that high-yield bonds fell with shares in 2008 and 2020, and that yields fell for most of this span.
- **Fund prices are slow.** Bonds that rarely trade keep old prices, which makes a trend look steady. A buyer did get those prices, but the fund limits frequent trading.
- These two funds are from one good, cheap manager. I chose them because they are old, and I know that they lasted.
- Funds are hard to hold with borrowed money. Shares and funds together reach 200 % of the money.

## The test, run once from February 1987 to October 2026

- Costs: the bill rate plus 0.5 % a year for borrowing; 0.1 % for each change in the mortgage fund and 0.5 % in the high-yield fund, which later charged 1 % on early sales.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value adjusted for three ideas at or below 0.05, and a gain in both halves.
- A supported idea is not a lead. It would need other funds or real indexes, and a test against the S&P 500 that counts every idea tried.
- I read the reviewer's notes in a separate step before the run.

A check on the real files compared yearly returns with the filings and counted changes. It printed no return of any idea.

## Consequences

- These funds will not be used for another try on top of shares, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
