# ADR-543 — Ten-year notes in the last five days of each month

- **Status** Accepted; frozen before the idea's result was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-533, ADR-535

## Context

Bond indexes add new, longer bonds on the last day of each month. Funds and insurers that follow them must then buy longer bonds, whatever the price.
Hartley and Schwarz (2019) found that ten-year Treasury notes earned almost all of their extra return in the last few days of the month, from 1990 to 2018.
The cause is clear and does not depend on a forecast, so it could last after people know about it. This project has not tested it.

## The idea

`month_end_notes` keeps 100 % of the money in US shares. On top it holds a ten-year note fund worth another 100 % for the last five trading days of each month, and nothing on the other days. It has one setting.

## Options considered

1. Five days and ten-year notes, from the paper's own tables. Chosen. The fund is the iShares 7-10 Year Treasury fund (IEF).
2. Longer bonds. I have read claims about the 20-year fund up to 2026, so that would not be a blind test.
3. The whole span since the fund began in 2002. Most of it is inside the paper's data and would only repeat it.
4. Two or three days. The paper's return per unit of risk is much the same, but the gain has to pay for two trades each month, and five days earn more.

## The data

- Daily closes of IEF with dividends, from Yahoo Finance through `yfinance`, November 2018 to October 2026. The table stays outside the public repository. Its checksum is in `backend/scripts/month_end_notes.py`.
- No day is missing, and no dividend falls inside the last five days of any month.
- **Shares and bills:** the registered monthly French file.

**What I have seen already.** The paper's results to 2018, including that they were smaller from 2015 to 2018. Search results also gave figures for a similar rule on the 20-year fund to 2026:
3.4 % to 4.5 % a year after costs since 2002, with one source that found nothing. None gave figures for the years after 2018 alone, or for this fund.

**Known flaws.**

- **The span is short:** 94 months. If the effect is as strong as in the paper, the chance of a pass is only about 60 %. A no would not prove that it is gone.
- The fund's last price of the day may be a little off the value of its notes.
- Shares and notes together reach 200 % of the money for about a week in each month.

## The test, run once from January 2019 to October 2026

- Every month is after the paper's own data.
- Costs: 0.02 % for each trade, twice a month. The fund trades about one cent apart on a price near $95. For the days held, the bill rate plus 0.5 % a year.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- Two more figures are saved and decide nothing: what the fund earned over bills on all other days, and the gain if each trade cost 0.1 %.
- A supported idea is not a lead. It would need other countries' notes and a test against the S&P 500 that counts every idea tried.
- I read the reviewer's notes in a separate step before the run.

## Consequences

- I will not try other windows or funds on these years, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
