# Deluxe (DLX): 2026-12-23

**View: wait for proof that the cash lasts.** At $21.28 (close of 2026-12-21) the base case returns about 20.8 % a year for three
years, against an assumed 8 % for the index. It is the highest base return in this set, but debt causes much of it. The company
owes twice what its shares are worth. If check printing shrinks twice as fast as planned, the return is about −18 % a year. If
cash only matches 2025, it is about 2.4 %.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Deluxe prints checks and business forms. It uses that cash to build card processing, bank marketing and business payment services.
In July 2026 it bought Celero, a card processor, for about $625M, all borrowed.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 2,192 | 2,122 | 2,133 | 2,126 |
| Owner earnings before interest, $M (operating cash + after-tax interest − capital spending − finance leases − stock pay) | 160 | 166 | 231 | 267 |
| Owner earnings before interest, % of revenue | 7.3 | 7.8 | 10.8 | 12.6 |

- **Cash has improved fast, but part of it is tax.** A 2025 tax law cut the company's tax payments by $28M in the first nine months of
  2026. That is more than one point of margin.
- **Print still pays the bills.** It is 43 % of revenue and earned 51 % of divisional profit in the third quarter. Without
  the business it sold in March, print revenue fell 4.7 % in nine months. The company expects declines of 3 % to 5 % a year.
- **The rest is growing.** Bank marketing revenue rose 15 % in the third quarter, its eighth quarter in a row at that pace or
  better. But its profit margin fell from 32.6 % to 26.8 %. Card processing grew about 4 % without Celero.
- **Debt is the main risk.** It is 3.8 times adjusted profit. The lenders' limit is 4.75 today and drops to 4.0 in March 2028. About
  $925M of notes at 8 % or more fall due in 2029.
- **The company has a clear plan.** For 2027 it forecasts free cash flow of $200M to $210M. It plans growth of 2 % to 3 % a year
  to 2030 and debt below 3 times profit by the end of 2028.
- **It is leaving promotional products,** a business with about $130M of revenue and low margins. The price is not in the filing.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −2 % | +1.5 % | +3 % |
| Final owner-earnings margin before interest (12.5 % today) | 10.5 % | 13 % | 14.5 % |
| Exit multiple of owner earnings | 8 | 11.4 | 12 |
| Value per share in 2029 | $0 | $38 | $55 |
| **Return a year from $21.28** | **−100 %** | **+20.8 %** | **+37.6 %** |
| Highest price today that earns 10 % a year | none | $28 | $42 |

In the bear case the business is worth less than its debt. That is a valuation, not a forecast of bankruptcy.

**The trend most likely to break the base case** is that print shrinks 8 % a year, not 4 %. Revenue then falls 0.5 % a year and the
margin drops to 11.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Print falls faster, exit multiple 9 | −18.3 % | $9 |
| Print falls faster, exit multiple 11.4 | +3.9 % | $18 |
| Base business, exit multiple 9 | +2.4 % | $17 |
| Base growth, margin stays at 12.5 % | +17.3 % | $26 |
| Base growth at the 2025 margin of 10.8 % (added after the first run) | +2.4 % | $17 |

The first four are in `inputs-print.json`, written before either file was run. The last is in `inputs-2025-margin.json`.

- **Starting revenue** of $2,110M is the company's own 2026 figure with a full year of Celero and without the businesses it is leaving.
- **Base growth** is below the company's plan. It assumes print shrinks 4 % a year and the rest grows about 5 %.
- **Base multiple** is the company's own today, after debt and cash. It is high for a business with so much shrinking revenue,
  because the debt is counted in full.
- **Debt** of $2,101M includes $75M of finance leases. After-tax interest of $108M is for a full year of the new borrowing.
- **Shares** are 46.8M: the September count plus my allowance for unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the February report shows about $200M of free cash flow for 2026, print revenue
falling 5 % or less without the businesses it sold, and debt at or below 3.7 times profit. A price near $17 would also do it,
since the shares then earn 10 % even at the 2025 margin.

**The base case is broken if** any of these happens:
- print revenue falls more than 6 % in a year without counting sold businesses;
- 2027 free cash flow is heading below $180M;
- debt is still above 3.6 times profit at the end of 2027, close to the limit of 4.0 that follows;
- the company borrows for another large purchase.

**Next review:** February 2027, with full-year results.

## Limits

- Debt magnifies every error. One point of margin changes the 2029 value by about $6 a share.
- Two months of Celero are in the results. Its full-year profit is the company's estimate, not a reported figure.
- I found no price for the promotional business, so its sale adds nothing here.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 27996 (`facts.json` holds annual figures with accession numbers):
- Investor day, 2026-12-02: 0000027996-26-000141
- Promotional products sale, 2026-12-01: 0001104659-26-133331
- Results for the quarter to 2026-09-30: 0000027996-26-000132; 10-Q: 0000027996-26-000135
- Celero purchase, 2026-07-31: 0001104659-26-089269
