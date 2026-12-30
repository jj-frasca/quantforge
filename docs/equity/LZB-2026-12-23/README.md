# La-Z-Boy (LZB): 2026-12-23

**View: watch closely; the case depends on margins recovering.** At $22.26 (close of 2026-12-21) the base case returns about
11.8 % a year for three years, against an assumed 8 % for the index. Without a recovery in margins it returns 7.8 %. If
margins slip further it returns about nothing.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

La-Z-Boy makes furniture, mostly in North America, and sells it through about 380 branded stores, of which it owns 237.
Fiscal years end in April.

| | FY2024 | FY2025 | FY2026 | Year to October 2026 |
|---|---|---|---|---|
| Sales, $M | 2,047 | 2,109 | 2,127 | 2,114 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 90 | 96 | 112 | 68 |
| Owner earnings, % of sales | 4.4 | 4.5 | 5.3 | 3.2 |
| Operating income, % of sales | 7.4 | 6.4 | 6.1 | 4.3 |
| Spent buying businesses, mainly independent stores, $M | 39 | 30 | 86 | 106 |

- **Growth is bought.** Company-store sales rose 14 % last quarter, mostly from acquired and new stores. Orders at existing
  stores fell 1 %. Over the last year, buying stores cost more than the business earned for its owners.
- **Profit is falling.** Operating income fell 40 % last quarter. Management blames plant closures, a new delivery network
  and a benefit that helped last year. It forecasts a 4.0 % to 5.5 % adjusted margin for this quarter.
- **Tariff refunds are helping.** Refunds and price rises, net of tariffs, added 1.6 points to gross margin last quarter.
  The filing does not say how much was refunds, so I cannot remove them.
- **Joybird is shrinking.** Sales of the online brand fell 29 %.
- **The balance sheet is strong.** It has $247M of cash and no borrowings. It also owes $539M in future rent. Rent is
  already deducted from owner earnings, so I do not count it again.
- **Spending stays high.** Capital spending is forecast at $90M to $110M this year, about twice depreciation.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −4 % | +1 % | +4 % |
| Final owner-earnings margin (3.2 % today, normalised) | 1.5 % | 3.7 % | 5 % |
| Exit multiple of owner earnings | 7 | 9.8 | 12 |
| Value per share in 2029 | $14 | $31 | $49 |
| **Return a year from $22.26** | **−14.8 %** | **+11.8 %** | **+29.8 %** |
| Highest price today that earns 10 % a year | $10 | $23 | $37 |

**The trend most likely to break the base case** is margins that do not recover:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Base case, margin stays at 3.2 % | +7.8 % | $21 |
| Sales fall 1 % a year, margin slips to 2.5 % | +0.4 % | $17 |
| The same, multiple falls to 7 | −5.2 % | $14 |

These cases are in `inputs-margin.json`, written before either file was run.

- **Starting sales** are $2,080M, below last year because a furniture division was sold in May.
- **Normalised margin** is a 5 % operating margin, less tax and half a point for spending above depreciation.
- **Base multiple** is the company's own today, after cash and the minority interest, which is the $11.5M claim.

## What would change the view

**It becomes attractive if** adjusted operating margin returns above 6 % for two quarters while orders at existing stores
grow, or the price falls to about $17, where even the weaker case earns 10 % if the multiple holds.

**The base case is broken if** any of these happens:
- orders at existing stores fall for three quarters in a row;
- the adjusted operating margin for fiscal 2027 is below 4.5 %;
- the company borrows to buy stores.

**Next review:** the third-quarter report, expected in February 2027.

## Limits

- The base case has 1 % growth and no spending on store purchases. If growth needs purchases, the return is lower.
- Cash is assumed to build up on the balance sheet. The company actually pays a dividend of $1.08 a year, about 4.9 %
  of the price, and buys back shares. The model leaves both out.
- Growth, margins and multiples are my judgement. The company was chosen because it scored well in the fundamentals
  pool outside the sealed cohorts and had fallen. The price is a Yahoo close.

## Second check

I checked the cash flow statement and balance sheet against the October report on 2026-12-24. No input changed.

- **Cash is weaker than a year ago.** In six months, operations brought in $58M, down from $86M, and capital spending took $55M. Buybacks and dividends of
  $67M were paid from savings.
- The assumed margin of 3.7 % is close to the five-year average of 3.8 %. Halfway between today's margin and that average, the base case
  returns 10.3 % a year ([FINDING-416](../../findings/FINDING-416-margins-return-to-average.md)).

**Added 2026-12-30: a stricter mark.** The mark of 4.5 % for fiscal 2027 is too easy: with this quarter in the middle of its range, the last quarter would need only 4.3 %, and it earned at least 9.4 % in each of the last
five years ([FINDING-618](../../findings/FINDING-618-la-z-boy-margins-beat-its-ranges.md)). So an adjusted margin below 5 % for the year now also breaks the base case, which is built on 5 %. Margins reached or beat the company's range in 16 of 19 quarters. No input changed.

## Sources

SEC EDGAR, CIK 57131 (`facts.json` holds annual figures with accession numbers):
- 10-Q for the quarter to 2026-10-24: 0000057131-26-000043; results and outlook: 0000057131-26-000042
- First-quarter results, 2026-08-18: 0000057131-26-000034
- 10-K for fiscal 2026: 0000057131-26-000019
