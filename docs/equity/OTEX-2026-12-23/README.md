# Open Text (OTEX): 2026-12-23

**View: watch closely; heavy debt makes the outcome wide.** At $21.23 (close of 2026-12-23) the base case returns about 9 % a year for three years, against an assumed 8 % for the index. If customers drop
support for old software faster, the result is between −25 % and −8 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Open Text sells software that stores and manages company documents and data. Much of the rest came with Micro Focus, an older software group it bought in 2023. Its financial year ends in June.

| Year to June | 2024 | 2025 | 2026 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 5,770 | 5,168 | 5,246 | 5,195 |
| Operating profit, $M | 887 | 893 | 1,083 | 1,064 |
| Owner earnings after interest, $M (operating cash − capital spending − stock pay) | 668 | 583 | 727 | 762 |

- **The core is growing slowly.** Core revenue rose 2.4 % last quarter and is 70 % of the total. Core cloud revenue rose 11 %.
- **The rest is shrinking.** Total revenue fell 4 %, partly because two businesses were sold. Support income, the largest item, fell 9 %.
- **It forecasts less cash this year.** It expects $625M to $725M of free cash flow in the year to June 2027, on revenue of about $5,160M. It is spending more on sales staff and has sold two profitable businesses.
- **Debt is heavy but falling.** It owed $5.8B in September and repaid $300M in October. It also replaced $1B of 6.9 % notes with new notes at 6.70 % and 7.15 %.
- **It is selling its small-business security arm for $800M.** That business had $128M of revenue last quarter, down 9 %. Only $400M is cash. The rest is a loan to the buyer that ranks behind its other debt
  and pays nothing for more than five years.
- **It pays shareholders well.** The dividend is $1.12 a year, a yield of 5.3 %. It spent $339M on buybacks in twelve months.
- **Canada keeps 15 % of the dividend from American holders.** This lowers the base case from +9.0 % to about +8.3 % a year ([FINDING-641](../../findings/FINDING-641-tax-kept-abroad-on-dividends.md)).

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −5 % | −1 % | +2 % |
| Final owner-earnings margin (16.1 % today) | 12.5 % | 16.5 % | 19 % |
| Exit multiple of owner earnings | 7 | 12.2 | 13 |
| Value per share | $1 | $27 | $44 |
| **Return a year from $21.23** | **−70.6 %** | **+9.0 %** | **+27.5 %** |
| Highest price today that earns 10 % a year | under $1 | $21 | $33 |

**The trend most likely to break the base case** is that customers stop paying for support on old software faster than cloud sales grow. Sales then fall 4 % a year and the margin drops to 14 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Support shrinks faster, exit multiple 9 | −25.0 % | $6.73 |
| Support shrinks faster, exit multiple 12.2 | −7.5 % | $12.61 |
| Base business, exit multiple 9 | −6.5 % | $13.06 |

They are in `inputs-support.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 52 % of companies with similar margins did as well as this base case over three years, and 32 % did as
badly as the stress case.

- **Starting margin** of 16.1 % is about $830M. It is the middle of the free cash forecast, plus interest after tax, less stock pay. The last twelve months were higher.
- **Cash and debt** are September's, after the October repayment and refinancing.
- **The pending sale is left out of all cases.** The filings I read give no profit for the business, so I cannot say whether $800M is a good price.
- **Claims** are the $99M pension shortfall.
- **Base multiple** is the company's own today, after debt.
- **Shares** are 245M: 241.5M in October plus an allowance for awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** core revenue grows 3 % or more for two quarters while total revenue stops falling, or the price falls to about $13. At that price the base
business earns 10 % a year at a multiple of 9.

**The base case is broken if** any of these happens:
- free cash flow for the year to June 2027 comes in below $625M;
- support income falls faster than 9 % a year;
- core cloud growth drops below 6 %;
- it makes another large purchase with debt.

**Next review:** the February 10, 2027 investor day, which should set new targets, and the second-quarter results.

## Limits

- One point of margin changes the value by about $2.90 a share.
- Canada's tax agency disputes past returns. The company puts its exposure for 2012 to 2016 at about $89M. I count nothing for it.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1002638 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001002638-26-000097; 10-Q (revenue by product, debt, tax dispute): 0001002638-26-000098
- 10-K for the year to June 2026: 0001002638-26-000068; sale of the security arm: 0001002638-26-000105
- Forecast for the year to June 2027: [Quartr summary of the November 5 results](https://quartr.com/events/open-text-corporation-otex-q1-2027_ojSJEQ58)
