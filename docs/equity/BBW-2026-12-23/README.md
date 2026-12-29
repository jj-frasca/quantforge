# Build-A-Bear Workshop (BBW): 2026-12-23

**View: avoid until sales stop falling.** The shares look cheap at $19.69 (close of 2026-12-21), after falling from about
$27 when results came out on 3 December. But the base case returns only about 3.0 % a year for three years, against an assumed
8 % for the index. Even if sales stopped falling at once, the return would be 9.2 %.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Build-A-Bear runs 380 of its own stores where customers make stuffed animals. Partners and franchisees run another 303. Fiscal
years end around 31 January, so fiscal 2025 ended in January 2026.

| | FY2023 | FY2024 | FY2025 | Year to October 2026 |
|---|---|---|---|---|
| Revenue, $M | 486 | 496 | 530 | 508 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 44 | 26 | 37 | 28 |
| Owner earnings, % of revenue | 9.0 | 5.2 | 6.9 | 5.4 |

- **The sales decline is getting steeper.** Revenue fell 2.4 % in the first quarter of fiscal 2026, 7.2 % in the second and
  8.3 % in the third. The new forecast of $475M to $490M implies a fall of 11 % to 21 % in the fourth, the holiday quarter.
- **Online orders fell faster.** They were down 18 % over nine months.
- **Profit falls much faster than sales**, because rent and store staff cost the same. Third-quarter profit before tax fell from
  $10.7M to $4.6M.
- **A refund flatters this year.** The company collected about $13M of old tariffs. About $7M of the profit belongs to earlier
  years. Without the refund, the last twelve months' cash margin is about 3.4 %, not 5.4 %.
- **There is no debt, but cash is thin.** Cash fell to $9.7M from $27.7M a year earlier, after $23M of buybacks and a rise in
  capital spending. Store leases of $129M are a further fixed obligation. Their cost is already in these cash figures.
- **More tariffs are possible.** New ones on China and Vietnam, where most products are made, were proposed in November.
- **The chief executive is new.** The former operations chief took over in June 2026.

## Three cases to early 2030

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −8 % | −3 % | +2 % |
| Final owner-earnings margin (5 % today, normalised) | 1.5 % | 4.5 % | 7 % |
| Exit multiple of owner earnings | 6 | 9.7 | 10 |
| Value per share | $6 | $22 | $38 |
| **Return a year from $19.69** | **−32.4 %** | **+3.0 %** | **+24.2 %** |
| Highest price today that earns 10 % a year | $5 | $16 | $28 |

**What moves the base case:**

| | Return a year | Price that earns 10 % |
|---|---|---|
| The second half's decline (12 % a year) lasts three years and profit disappears | −51.6 % | $2 |
| Sales and margin stop falling at once | +9.2 % | $19 |
| Base business, exit multiple 7 | −4.5 % | $13 |
| Margin stays at last year's 3.4 % | −6.2 % | $12 |
| Margin starts at 3.4 % and recovers to 4.5 % | +2.0 % | $16 |

They are in `inputs-trend.json` and `inputs-cash-margin.json`, written before any file was run.

- **Starting revenue** is $482.5M, the middle of the new fiscal 2026 forecast.
- **Normalised margin.** Management's forecast of profit before tax without the refund, less 25 % tax, plus depreciation, less
  $25M of capital spending, gives about 4.9 %. I used 5 %.
- **Base growth** of −3 % a year means about one more bad year, then flat sales.
- **Base multiple** is the company's own today, after cash.
- **Shares** are 12.2M: October's count, less those bought back in November, plus my allowance for unvested stock.

## What would change the view

**It becomes worth a new look if** sales at its own stores and website stop falling for a full quarter without heavier
discounts, and the fiscal 2027 forecast has profit before tax of at least $42M. A price near $16 would pay for the base case.

**The bear case is under way if** fiscal 2027 guidance has revenue falling 5 % or more, the company borrows to keep buying
back shares, or it begins closing stores faster than it opens them.

**Next review:** March 2027, with fourth-quarter results and the fiscal 2027 forecast.

## Limits

- A toy retailer's sales can turn on one popular character. Neither the past decline nor a recovery is easy to predict.
- The worst case assumes nothing for leaving leases. The shares could then be worth less than shown.
- Holiday sales in progress are not known. The implied fourth-quarter decline is my subtraction from management's range.
- The company was chosen because it scored well in a screen and had just fallen. The screen used figures that include the
  tariff refund and the better sales of a year ago.
- Growth, margins and multiples are my judgement. The price is a Yahoo close. The return leaves out reinvesting the dividend.

## Sources

SEC EDGAR, CIK 1113809 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-31, filed 2026-12-03: 0001437749-26-038742
- 10-Q for the same quarter, filed 2026-12-10: 0001437749-26-039303
