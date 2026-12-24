# Hilton Grand Vacations (HGV): 2026-12-23

**View: speculative; cheap if sales per visitor stop falling, but debt magnifies every change.** At $38.05 (last trade of 2026-12-23) the base case returns about 21 % a year for three years, against an assumed 8 % for the index. If sales
keep slipping, the result is between −29 % and +3 % a year, and in the bear case the shares are worth nothing.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

The company sells timeshares: the right to spend a set amount of time each year in its resorts. It lends many buyers the money, and it earns yearly fees from about 716,000 members. It pays Hilton for the use of its name.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 3,978 | 4,981 | 5,047 | 5,937 |
| Net income, $M | 313 | 47 | 81 | 417 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 241 | 220 | 166 | 407 |

- **The jump in profit is mostly timing.** A resort in Hawaii was finished last quarter, so $536M of earlier sales counted at once. That added $296M to profit before interest and tax.
- **A new method for estimating loan losses added $55M more.**
- **Sales are getting weaker.** Sales contracts fell 11 % last quarter to $807M. Slightly more people came to sales presentations, but sales per visitor fell 12.5 %.
- **It cut its forecast.** It now expects adjusted profit before interest, tax and depreciation of about $1.17B for 2026, without construction timing. It expected $1.25B before.
- **Fees are steady.** Managing resorts and the club earned $390M in nine months, almost the same as a year before.
- **It owes $4.9B itself.** Another $2.9B is owed by pools of buyers' loans, and lenders there can claim only those loans.
- **It buys back many shares.** The count fell from 97M to 76M in 21 months, and it spent $200M more in October. Its largest holder, Apollo, has been selling and now has 9.2 %.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −6 % | +2 % | +4 % |
| Final owner-earnings margin (12.5 % today) | 9 % | 13 % | 14.5 % |
| Exit multiple of owner earnings | 8 | 12.8 | 13.5 |
| Value per share | $0 | $67 | $100 |
| **Return a year from $38.05** | **−100 %** | **+20.9 %** | **+38.0 %** |
| Highest price today that earns 10 % a year | $0 | $51 | $75 |

**The trend most likely to break the base case** is sales per visitor. It keeps falling, loan losses rise a little, sales fall 2 % a year and the margin drops to 11 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Weaker sales, exit multiple 10 | −29.3 % | $10.10 |
| Weaker sales, exit multiple 12.8 | −4.7 % | $24.76 |
| Base business, exit multiple 10 | +2.7 % | $31.00 |

They are in `inputs-tours.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 44 % of companies with similar margins did as well as this base case over three years, and 36 % did as badly as the
stress case.

- **Starting revenue** of $4,893M leaves out money that owners repay for resort costs ($593M), the construction timing ($396M) and the loan loss change ($55M).
- **Starting margin** of 12.5 % is about $611M before interest on its own debt. It is the 2026 forecast less the loan loss change, stock pay, merger costs, capital spending, tax and the cash needed for new loans to buyers. The last item is my estimate.
- **Interest** on the buyers' loan pools is already taken out of that figure, so I did not count that debt again.
- **Base multiple** is the company's own today, after debt and $162M for minority partners.
- **Shares** are 72.7M: 75.8M in September, less about 5M from the October buyback, plus an allowance for staff awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** sales per visitor grow again for two quarters without higher loan losses, or the price falls to about $31. At that price the base business earns 10 % a year at a
multiple of 10.

**The base case is broken if** any of these happens:
- sales contracts fall more than 5 % in 2027;
- the charge for loan losses rises above 16 % of its own timeshare sales;
- net debt rises above 4.5 times adjusted profit;
- it borrows more to buy back shares while sales fall.

**Next review:** fourth-quarter results and the 2027 forecast in late February 2027.

## Limits

- One point of margin changes the value by about $10.60 a share, so the result depends heavily on small errors in the margin.
- A recession would hurt sales and loan repayments at the same time. The bear case shows the result.
- Growth, margins and multiples are my judgement. Yahoo had not yet published the daily close, so the price is its last trade of the day.

## Second check

I checked when the debt falls due on 2026-12-24. No input changed.

- **$400M of loans fall due in 2028 and $850M of notes in 2029.** Cash plus three years of today's earnings would repay about $1.23B, almost all of it ([FINDING-419](../../findings/FINDING-419-debt-due-inside-the-forecast.md)). That
  leaves nothing for buybacks.

## Sources

SEC EDGAR, CIK 1674168 (`facts.json` holds annual figures with accession numbers):
- 10-Q (debt, loans to buyers): 0001674168-26-000108
- Share buyback agreement: 0001140361-26-041230
- Results for the quarter to 2026-09-30, construction timing and forecast: 0001674168-26-000106
