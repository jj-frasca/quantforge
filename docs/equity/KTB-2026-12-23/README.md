# Kontoor Brands (KTB): 2026-12-23

**View: worth watching; a fair price if the savings arrive as planned.** At $71.52 (last trade of 2026-12-23) the base case returns about 13 % a year for three years, against an assumed 8 % for the index. If shoppers
and large stores buy fewer jeans, the result is between −12 % a year and about zero.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Kontoor owns Wrangler jeans and Helly Hansen, a Norwegian maker of outdoor and work clothing that it bought in May 2025. On November 2, 2026 it sold Lee, its other jeans brand, for $698M after adjustments. All figures below leave Lee out.

| | 2025 without Lee | 12 months to September 2026 without Lee |
|---|---|---|
| Revenue, $M | 2,402 | 2,703 |
| Operating profit, $M | 227 | 359 |

- **Growth is steady but slow.** Wrangler and Helly Hansen each grew 3 % last quarter. The larger rise in the table comes from owning Helly Hansen for a full year.
- **Part of this year's profit will not repeat.** Refunds of 2025 tariffs added about $49M to profit in the first quarter. Without such items the company expects about $400M of operating profit in 2026.
- **The gross margin has improved.** It rose 2.3 points last quarter to 48.1 %, from savings, prices and a better mix of products.
- **Most of the money from Lee is going to holders and lenders.** It is buying back $450M of shares and repaying $280M of loans this quarter. It could also receive up to $250M more over five years if Lee does well.
- **Lee leaves costs behind.** The buyer pays fees for shared services, first for up to 12 months. After that, Kontoor must cut those costs or carry them.
- **It forecasts strong 2027 earnings.** It expects at least $6.60 a share, more than 20 % above 2026, and at least $325M of cash from operations. Much of the gain comes from having fewer shares.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +3 % | +5 % |
| Final owner-earnings margin (11.5 % today) | 7.5 % | 12 % | 13.5 % |
| Exit multiple of owner earnings | 8 | 14.2 | 15 |
| Value per share | $23 | $102 | $131 |
| **Return a year from $71.52** | **−31.7 %** | **+12.5 %** | **+22.2 %** |
| Highest price today that earns 10 % a year | $17 | $77 | $98 |

**The trend most likely to break the base case** is weaker orders. Sales stay flat, and leftover costs and new tariffs cut the margin to 9.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Fewer orders, exit multiple 10 | −12.1 % | $36.56 |
| Fewer orders, exit multiple 14.2 | −0.6 % | $52.76 |
| Base business, exit multiple 10 | +0.3 % | $54.15 |

They are in `inputs-orders.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 44 % of companies with similar margins did as well as this base case over three years, and 38 % did as badly as the
stress case. A result like the stress case is therefore common.

- **Starting margin** of 11.5 % is about $311M before interest. It is the 2026 forecast of $400M less a 21 % tax and some restructuring costs, plus depreciation, less capital spending. The 2027 cash forecast points to a
  similar level.
- **Debt and cash** are shown after the sale: $870M of debt once $280M is repaid, and $25M of cash once the buyback is paid.
- **Base multiple** is the company's own today, after debt.
- **Shares** are 50.0M: 54.6M in October, less about 6M bought with the $450M, plus an allowance for unvested awards. The final number is known in the first half of 2027.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** Helly Hansen grows faster than 5 % while the costs left by Lee fall as planned, or the price falls to about $54. At that price the base business earns 10 % a year at a multiple of 10.

**The base case is broken if** any of these happens:
- Wrangler sales fall for two quarters in a row;
- the adjusted gross margin falls below 47 %;
- the 2027 forecast drops below $6.60 a share;
- it borrows for another large purchase.

**Next review:** fourth-quarter results on or about March 2, 2027.

## Limits

- One point of margin changes the value by about $9.60 a share.
- `facts.json` includes Lee in 2025 and before. Its 12-month figures mix the two, and I did not use them.
- I did not count the possible later payments for Lee, which the company values at $77M, about $1.50 a share.
- Growth, margins and multiples are my judgement. Yahoo had not yet published the daily close, so the price is its last trade of the day.

## Second check

Added 2026-12-24. No input changed.

- **Kontoor sells customer bills to banks and gets the cash early.** In September $259M of sold bills were still unpaid, up from $162M a year ago. They do not appear
  as debt. If they count as debt, the base case returns 10.6 % a year, not 12.5 % ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)).

## Sources

SEC EDGAR, CIK 1760965 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-03, buyback, loan payments and 2027 outlook: 0001760965-26-000072
- Restated 2025 quarters without Lee: 0001760965-26-000051
- 10-Q (debt, tariff refunds): 0001760965-26-000075
- Sale of Lee completed: 0001760965-26-000082
- Share buyback agreement: 0001760965-26-000084
