# Spok (SPOK): 2026-12-23

**View: avoid at this price.** At $10.91 (close of 2026-12-21) the base case returns about 2.2 % a year for three years, dividends
included, against an assumed 8 % for the index. The dividend yield of 11 % looks generous, but the company pays out more than it
earns in a normal year. If software orders do not recover, the return is about −11.5 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Spok runs pager networks for hospitals and sells them communication software. It has no debt.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 139 | 138 | 140 | 135 |
| Owner earnings before normal tax, $M (operating cash − interest income − capital spending − stock pay) | 17.5 | 19.5 | 19.2 | 23.3 |
| Owner earnings before normal tax, % of revenue | 12.6 | 14.2 | 13.7 | 17.2 |

- **The dividend is larger than the earnings.** It costs about $26.5M a year. Cash earnings after stock pay were $19M to
  $20M in 2024 and 2025. This year is higher because customers paid bills sooner.
- **A one-off sale helped cash.** The company sold some radio licenses in the third quarter for about $7.5M. That is also most of the
  rise in third-quarter profit.
- **Pagers are shrinking steadily.** Units fell 7.3 % in a year to 634,000. Paging revenue fell 6 % in nine months, and pagers still bring
  in half of revenue.
- **Software is not replacing them.** Software revenue fell 3 % in nine months and new orders fell 28 %. The order backlog is down
  15 %. Services that Spok runs for hospitals grew 45 %, but they are only 7 % of revenue.
- **It pays almost no tax for now.** Old losses and credits are worth $31.5M and shrink by about $5M a year. They would last about six
  more years.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −6 % | −2.5 % | +1 % |
| Final owner-earnings margin after normal tax (11.3 % today) | 6 % | 10.5 % | 14 % |
| Exit multiple of owner earnings | 6 | 12.1 | 12 |
| Value per share in 2029, including all cash earned until then | $5.50 | $11.60 | $15.70 |
| **Return a year from $10.91** | **−20.5 %** | **+2.2 %** | **+13.0 %** |
| Highest price today that earns 10 % a year | $4 | $8.70 | $11.80 |

**The trend most likely to break the base case** is that software shrinks as fast as pagers. Revenue then falls 5 % a year and the margin
drops to 8.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Software shrinks, exit multiple 8 | −11.5 % | $5.70 |
| Software shrinks, exit multiple 12.1 | −4.7 % | $7.10 |
| Base revenue, margin stays at 11.3 % | +4.1 % | $9.20 |
| Base business, exit multiple 8 | −5.8 % | $6.90 |

They are in `inputs-software.json`, written before either file was run.

- **The 11.3 % starting margin** is operating profit without severance, taxed at 25 %, plus depreciation, less capital spending.
  It leaves out the early customer payments.
- **Cash** in the model is $48.6M. That is $30.1M in September, less the $6.5M dividend paid on 9 December, plus $25M for the tax
  savings, which arrive over several years. If none of them arrived, the 2029 value would be about $1.20 a share lower and the base
  return about −1.5 % a year.
- **Base multiple** is the company's own today, after cash. It is generous for a business whose revenue is falling.
- **Shares** are 21.4M: October's count plus my allowance for unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** software orders grow for two quarters in a row, the backlog stops falling, and
the dividend is covered by cash earnings without license sales. A price near $7 would also do it, since the weaker business
then earns 10 % if the multiple holds.

**The view is wrong if** any of these happens:
- software revenue grows more than 5 % for a full year;
- a buyer offers to take over the company;
- more license sales bring in significant cash.

**Next review:** late February 2027, with full-year results.

## Limits

- The company still owns other radio licenses. I found no value for them and add nothing.
- The tax savings depend on future profits.
- A dividend cut would not change these values, but it could move the price sharply.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1289945 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001289945-26-000058; 10-Q: 0001289945-26-000063
