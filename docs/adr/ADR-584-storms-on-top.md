# ADR-584 — A catastrophe bond fund on top of shares, on the years after the paper

- **Status** Accepted; frozen before the idea's result was computed here
- **Date** 2026-12-30
- **Deciders** Claude session #463, on the reviewer's direction of 2026-12-30: few ideas, each with a lasting reason
- **Relates to** ADR-535, ADR-542

## Context

Insurers cannot bear a very large hurricane or earthquake alone. They pay investors to take part of that loss through catastrophe bonds. The bonds pay a high rate, and lose money when a named disaster happens.
Few investors can hold them, and a storm does not depend on the share market. So the pay may last, and it may add to shares without adding much risk.

Carayannopoulos and Perez (2015) studied January 2002 to October 2013. They found that these bonds move apart from the market in normal times, but not after Lehman Brothers failed. This project has never tested them.

## The idea

`storms_on_top` holds the fund with half of the money and US shares with the other half. Share futures worth half of the money bring shares back to 100 %. It never changes. It has one setting.

**Why half and not all, as in ADR-542:** the fund cannot serve as security for futures, so some shares must stay in the account. The size changes the gain but hardly changes its p-value.

## Options considered

1. Stone Ridge High Yield Reinsurance Risk Premium Fund, class I (SHRIX). Chosen: it began in February 2013, holds mostly such bonds (87 % in October 2017), and its prices include fees, trading costs and storm losses.
2. The Eurekahedge ILS Advisers index. It starts in 2006 and holds many funds. The site says nothing clear about storing or using its data, so I did not open the figures.
3. Stone Ridge's interval fund (SRRIX) and similar funds. They hold private contracts with insurers, can be sold only four times a year, and are a different investment. I know that they lost heavily from 2017.
4. Pioneer's bond fund and the exchange-traded fund ILS. They began in 2023 and 2025, too late to judge.

## The data

- **Levels:** month-end prices from Yahoo Finance through `yfinance`, with payments added back on the day the price drops. The table stays outside the public repository. Its checksum is in `backend/scripts/storms_on_top.py`.
- **Yahoo has no payments before March 2019.** I took the 19 missing ones from the fund's reports, which give the total for each half-year or year, and dated them by the drop in price. They are in `docs/evidence/ADR-584/payments.csv`.
- **Check:** the rebuilt levels match seven filed fiscal years to within 0.06 points, and the averages for 5 years to 2020, and for 5 and 10 years to 2025, to within 0.04 points a year.
- **Shares and bills:** the registered monthly French file.

**What I have seen already.** I saw the filed returns while checking the data:

| Period | Fund, a year | Bills, a year |
|---|---|---|
| 5 years to 2020 | 3.49 % | 1.20 % |
| 10 years to 2025 | 6.44 % | 2.18 % |

I also saw each fiscal year from 2014 to 2020, of which only 2017 lost money (−4.85 %). So I expect the first part of the test to pass. I have not seen how the fund moved with shares, or any result of the idea.

**Known flaws.**

- **It is one fund, and it survived.** Its sister fund was merged into it in 2016. The interval funds did much worse. The result leans towards a pass.
- **The span is short.** It has 156 months. A few storms decide the result: Irma and Maria in 2017, and Ian in 2022. A disaster larger than any of these has not happened in it.
- **Pay is now lower.** Brokers put the extra yield in September 2026 at its lowest level for the season since 2018.
- **Few people can buy this class.** It asks for $25M, or an adviser approved by the manager. The exchange-traded fund is open to all, but is young.
- **Taxes are high.** Payments are taxed as income. After tax at the top rate, the filed 10-year average falls from 6.44 % to 3.27 %. The test leaves tax out, so it speaks only for retirement accounts.

## The test, run once from November 2013 to October 2026

- Every month is after the paper's own data.
- Costs: the bill rate plus 0.5 % a year for the futures. The fund's own costs are in its price.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- A supported idea is not a lead. This project's limit for a lead is 0.05 divided by all ideas tried, about 0.0002. It would also need other funds, and a test against the S&P 500.
- I read the reviewer's notes in a separate step before the run.

A check on the real files compared the fund with its filings. It printed no result of the idea.

## Consequences

- This fund's history will not be used for another try, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and evidence. The finding stays.
