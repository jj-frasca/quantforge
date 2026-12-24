# Bath & Body Works (BBWI): 2026-12-23

**View: wait until sales stop falling.** At $13.92 (close of 2026-12-21) the base case returns about 14.6 % a year for three
years, against an assumed 8 % for the index. That case needs flat sales, and sales have fallen every year since fiscal 2021. Debt
makes up more than half of the company's value, so if sales keep falling at this year's pace the return is about −33 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

The company sells soap, lotion and candles from about 1,960 of its own stores in the United States and Canada. Fiscal years end
around the end of January of the following year.

| | FY2023 | FY2024 | FY2025 | FY2026, company forecast without one-off receipts |
|---|---|---|---|---|
| Sales, $M | 7,429 | 7,307 | 7,291 | about 7,090 |
| Owner earnings before interest, $M (operating cash + after-tax interest − capital spending − finance leases − stock pay) | 858 | 820 | 1,017 | about 610 |
| Owner earnings before interest, % of sales | 11.5 | 11.2 | 14.0 | 8.6 |

- **Two one-off receipts flatter this year.** The company received $88M from a card-fee settlement and $85M in refunded import
  tariffs. It forecasts $600M of free cash flow, including both. Without them, and the tax on them, it is about $470M.
- **Its "adjusted" profit still includes the tariff refund.** The company removes the settlement from adjusted profit but keeps the
  $80M refund that lowered its costs. Without both, operating profit for nine months was 9.3 % of sales, against 11.9 % a year earlier.
- **Store sales are shrinking.** They fell 4.7 % in nine months, with fewer purchases and less spent on each one. Stores bring in
  three quarters of sales.
- **There are early signs of improvement.** Third-quarter sales fell only 1.0 %. Online sales rose 2.6 %, the second quarter of growth.
  Overseas and wholesale sales, including Ulta and Amazon, rose 39 %.
- **The holiday quarter decides the year.** The company expects its sales to fall 2 % to 5.5 %, and profit per share to drop from $1.99
  to between $1.41 and $1.61.
- **Debt is large but not urgent.** It owes $3,382M at about 6.7 %. The company has repaid $534M this year. Next due are $444M
  in February 2028, $232M in 2029 and $844M in 2030.
- **Buybacks have cost holders.** In the first nine months of last year it paid an average of $29.64 for 11M shares, about twice today's
  price. This year it has mostly repaid debt instead.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −5 % | 0 % | +2.5 % |
| Final owner-earnings margin before interest (9 % today) | 5 % | 9 % | 11.5 % |
| Exit multiple of owner earnings | 6 | 9.2 | 10 |
| Value per share in 2029 | $0 | $21 | $38 |
| **Return a year from $13.92** | **−100 %** | **+14.6 %** | **+39.4 %** |
| Highest price today that earns 10 % a year | none | $15.70 | $28 |

In the bear case the business is worth less than its debt. That is a valuation, not a forecast of bankruptcy.

**The trend most likely to break the base case** is that sales keep falling. At −3 % a year the margin falls to 6.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Sales keep falling 3 %, exit multiple 7 | −32.9 % | $3 |
| Sales keep falling 3 %, exit multiple 9.2 | −14.2 % | $7 |
| Sales fall 1.5 %, margin 8 %, exit multiple 8 | −3.9 % | $9 |
| Base business, exit multiple 7 | +0.1 % | $10.50 |
| Base business at this year's 8.6 % cash margin (added after the first run) | +11.3 % | $14.40 |

The first four are in `inputs-decline.json`, written before either file was run. The last is in `inputs-cash-margin.json`.

- **Starting sales** are the middle of the company's forecast for the year.
- **The 9 % starting margin** is slightly above the 8.6 % cash figure because it leaves out this year's restructuring costs.
- **Base multiple** is the company's own today, after debt and cash.
- **Cash** is the October balance. That is the low point of the year, before holiday sales. The three years end at the same
  point, so the low balance is not counted against the company twice.
- **Shares** are 201.3M: November's count plus the company's own figure for unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the March report and the next quarter show total sales level or rising, store
sales falling less than 2 %, and operating profit of at least 12 % of sales without one-off receipts.

**The base case is broken if** any of these happens:
- fiscal 2027 sales are forecast to fall more than 2 %;
- operating profit without one-off receipts drops below 11 % of sales for a full year;
- the company spends its new $500M buyback program while sales fall, instead of repaying the 2028 notes.

**Next review:** March 2027, with holiday results.

## Limits

- Debt magnifies every error. One point of margin changes the 2029 value by about $4 a share.
- The figures without one-off receipts are mine, with an assumed 25 % tax rate. The company does not publish them.
- Sales growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

Added 2026-12-24. No input changed.

- **$321M of its supplier bills sit in a programme that lets a bank pay the supplier early,** up from $231M a year ago. If all of it counts as debt, the base case returns 11.6 % a year, not
  14.6 %. The debt was already the main risk here ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)).
- The 9 % starting margin holds up against profit. Operating profit after tax, without the one-off receipts, gives about 10 % of sales.
- **The page left out $131M of disputed tax,** the total of tax positions that the company says may not hold (annual report, January 2026). It may never have to pay. If it pays all of it, the base case returns 13.4 % a year, not 14.6 % ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)). With those supplier bills counted too, it returns 10.3 %.

## Sources

SEC EDGAR, CIK 701985 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-31: 0000701985-26-000031; 10-Q: 0000701985-26-000033
- 10-K for the year to 2026-01-31 (disputed tax): 0000701985-26-000008
