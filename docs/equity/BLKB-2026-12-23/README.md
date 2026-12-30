# Blackbaud (BLKB): 2026-12-23

**View: watch closely, and wait for the February report.** At $47.08 (close of 2026-12-21) the base case returns about
16.8 % a year for three years, against an assumed 8 % for the index. That is the highest base case here, but debt supplies
much of it. If price rises stop working, the return is about −5.6 % a year. The company starts 2027 with fewer shares, much
more debt and a retention rate that has slipped to 90 %.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Blackbaud sells fundraising, accounting and payment software to charities and schools, mostly on three-year contracts.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,107 | 1,155 | 1,128 | 1,160 |
| Owner earnings before interest, $M (operating cash + after-tax interest − capital spending − software costs − stock pay) | 36 | 163 | 160 | 239 |
| Owner earnings before interest, % of revenue | 3.3 | 14.1 | 14.2 | 20.6 |

- **It just bought back 18 % of itself with borrowed money.** On 1 December it bought 8 million shares from its largest
  holder, Clearlake, at $51.77, and borrowed the whole $414M. Screens that use the September filing show the old share count
  and the old debt. The shares are now about 9 % below that price.
- **Debt is now about $1.46B**, against a market value of about $1.77B. Management expects net debt of 3.1 times its adjusted
  profit at year-end, against a limit of 3.75. Only $67M of the credit line is left. The main loans fall due in April 2029,
  inside this forecast.
- **Growth comes from prices and payments.** Third-quarter revenue grew 4.1 %. Contract revenue grew only 2.3 %, and payment
  revenue grew 7.5 %. The filings credit price rises for much of the growth.
- **Customers are leaving a little faster.** Retention by value was about 90 % in the year to September, against 92 % in 2025.
  Management blames timing: 40 % of contracts came up for renewal in 2026. It expects recovery by the end of 2027.
- **Taxes are unusually low.** Cash taxes fell from $61M in 2024 to $28M in 2025, helped by the 2025 tax law and by past losses.
- **2025 looks worse than it was.** It includes $28M paid once to leave an office lease, and about $5M for an old data breach.
  Without them, the margin was about 17 %.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −2 % | +3.5 % | +5.5 % |
| Final owner-earnings margin before interest (18 % today, normalised) | 16 % | 19 % | 21 % |
| Exit multiple of owner earnings | 10 | 15 | 17 |
| Value per share in 2029 | $19 | $75 | $109 |
| **Return a year from $47.08** | **−25.7 %** | **+16.8 %** | **+32.5 %** |
| Highest price today that earns 10 % a year | $15 | $56 | $82 |

**The trend most likely to break the base case** is customers refusing higher prices. Growth is then 1 % and the margin 17 %.
The other rows change one thing at a time:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Price rises stop, exit multiple 12 | −5.6 % | $30 |
| Price rises stop, exit multiple 15 | +6.0 % | $42 |
| Base growth, but the margin slips to 2025's 17 % | +10.3 % | $47 |
| Base business, exit multiple 12 | +5.4 % | $41 |

They are in `inputs-stall.json`, written before either file was run.

- **Starting revenue** is $1,176M, the middle of management's 2026 forecast.
- **Normalised margin.** Management's forecast of adjusted profit, less stock pay, capital spending and tax at the full 24.5 %,
  gives about 18 %. The last year's cash gives 20.6 %, but with low taxes. I used 18 %.
- **Base multiple** is the company's own today, after debt and cash.
- **Shares** are 37.5M: the October count, less the 8 million, plus my allowance for unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the February report shows contract revenue still growing at least 2 %, retention no lower than
90 %, and a 2027 forecast that covers full interest and leaves net debt on course to fall below 2.5 times adjusted profit. A
price near $42 would also do it, since the weaker business then earns 10 % if the multiple holds.

**The base case is broken if** any of these happens:
- retention falls below 89 %, or has not improved by the end of 2027;
- contract revenue grows less than 1 % on the year in any quarter;
- net debt stays above 3 times adjusted profit at the end of 2027;
- it borrows for another large purchase or buyback before then.

**Next review:** February 2027, with fourth-quarter results and the first 2027 forecast.

**Before using the new forecast:** Blackbaud's free cash flow ended a median 5.6 % below the middle of its February forecast in the six years since 2019 that have one, and below the range in three of them ([FINDING-627](../../findings/FINDING-627-which-february-forecasts-to-trust.md)). Take about 6 % off the middle first.

## Limits

- Past cash does not prove an 18 % margin. Only the last twelve months have been above it. That column uses 2025's interest,
  the latest full-year figure.
- The December debt and share count are my sums from the September balance sheet and the December filing. The new loan's
  interest rate is an estimate of 5.6 %, the average in September.
- The model counts the cash earned but not the interest saved if that cash repays debt. That understates value by roughly $1 a
  share. It also ignores the cost of refinancing in 2029.
- The seller knew the company well and accepted a 1 % discount. I cannot tell why it sold.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I read the latest quarterly and annual reports again on 2026-12-24. No input changed.

- **Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 40 % of companies with similar margins did as well as this base case over three years, and 46 % did
  as badly as the weakest stress case.
- **It bought $14M of software on credit** in January 2026, to be paid over five years. The cash flow statement leaves that out until it is paid. Counted
  as debt, it takes 0.2 points off the base return.
- **Debt makes the margin matter more.** One point less at the start and the end cuts the base return from 16.8 % to 13.4 %.

## Sources

SEC EDGAR, CIK 1280058 (`facts.json` holds annual figures with accession numbers):
- Share purchase and loan, 2026-12-01: 0001280058-26-000035
- 10-Q for the quarter to 2026-09-30: 0001280058-26-000032; results: 0001280058-26-000029
- 10-K for 2025: 0001280058-26-000006
