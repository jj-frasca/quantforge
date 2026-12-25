# Macy's (M): 2026-12-23

**View: watch closely, but the margin is thin.** At $17.95 (close of 2026-12-21) the base case returns about 12.1 % a year for three
years, against an assumed 8 % for the index. The company keeps only about 3 % of revenue as cash after investment, and its
credit-card income is larger than its whole operating profit. If that income falls, the return is about −18 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Macy's runs department stores under three names: Macy's, Bloomingdale's and Bluemercury. Fiscal years end around the end of January of
the following year.

| | FY2023 | FY2024 | FY2025 | Year to October 2026, without one-off receipts |
|---|---|---|---|---|
| Revenue, $M | 23,866 | 23,006 | 22,621 | 22,795 |
| Owner earnings before interest, $M (operating cash + after-tax interest − stores and equipment − software − stock pay) | 383 | 454 | 756 | about 730 |
| Owner earnings before interest, % of revenue | 1.6 | 2.0 | 3.3 | 3.2 |

- **Software spending is easy to miss.** The company spends about $365M a year on it, as much as on stores and equipment. The filing
  lists it on a separate line. A screen that skips it overstates last year's cash by about half.
- **Card income carries the profit.** The company earned $507M from its credit cards in nine months. Operating profit
  in the same period was $387M. Card income rose 9 %, because few customers failed to pay.
- **The main stores are flat.** Third-quarter sales at existing Macy's stores and online did not grow, and the 200 refreshed stores slipped
  0.3 %. Bloomingdale's grew 5.8 %.
- **Forecasts keep rising.** The company raised its sales outlook for the third time this year. It now expects growth of 1.2 % to 1.6 % at
  existing stores.
- **Third-quarter profit was weaker.** Without property sales and other items, the company lost $15M, against a $14M profit a year
  earlier. It spent more ahead of the holidays.
- **Debt is well spread.** It owes $2,433M and has $1,220M of cash. Nothing large is due until 2030.
- **Two one-off receipts lift this year's cash.** It received $117M of tariff refunds, and $328M in the first quarter from a lawsuit over
  card fees. I leave both out, the second after an assumed 25 % tax.
- **Correction, 2026-12-23:** the first version of this page missed the lawsuit money and showed $974M and 4.3 % for the last year. The
  base case started from 3.3 %, so its result does not change. The bull case's 4.3 % margin now has no recent year behind it.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | 0 % | +1.5 % |
| Final owner-earnings margin before interest (3.3 % today) | 1.2 % | 3.3 % | 4.3 % |
| Exit multiple of owner earnings | 5 | 8.1 | 9 |
| Value per share in 2029 | $3 | $25 | $39 |
| **Return a year from $17.95** | **−43.0 %** | **+12.1 %** | **+29.4 %** |
| Highest price today that earns 10 % a year | $2.50 | $19 | $29 |

**The trend most likely to break the base case** is that card income falls about a quarter while sales slip 2 % a year. The margin
then returns to its fiscal 2024 level of 2 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Card income falls, exit multiple 6 | −18.2 % | $7 |
| Card income falls, exit multiple 8.1 | −9.8 % | $10 |
| Flat sales at the average margin of the last three fiscal years, 2.3 % | −2.2 % | $13 |
| Base business, exit multiple 6 | +2.7 % | $15 |

They are in `inputs-card-income.json`, written before either file was run.

- **The 3.3 % starting margin** is fiscal 2025's, and close to the last twelve months without one-off receipts.
  It also matches this year's profit forecast without tariff refunds.
- **Starting revenue** is the middle of the company's sales forecast plus my estimate of card and advertising income.
- **Property sales are left out.** They brought in $107M last year and $128M so far this year. Each $100M a year would add about
  $1.10 a share by 2029.
- **Base multiple** is the company's own today, after debt and cash.
- **Shares** are 268M: November's count plus the company's own figure for unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the March report shows fiscal 2026 cash supporting a margin of at least 3.5 %
without one-off receipts, card income still growing, and sales at the Macy's stores rising. A price near $13 would also do it, since the shares
then earn 10 % even at the three-year average margin.

**The base case is broken if** any of these happens:
- card income falls for two quarters in a row;
- sales at existing stores fall for the full year;
- owner earnings before interest drop below 2.5 % of revenue for a full year.

**Next review:** March 2027, with holiday results.

## Limits

- The margin is so thin that one point changes the 2029 value by about $8.50 a share, almost half of today's price.
- I did not value the property. It may be worth more than these cases suggest, if the company sells it.
- Store leases are not counted as debt. The rent is already taken out of operating cash.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 794367 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-31: 0001628280-26-076604; 10-Q: 0001628280-26-076721
