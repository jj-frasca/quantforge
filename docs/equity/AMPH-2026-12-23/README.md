# Amphastar Pharmaceuticals (AMPH): 2026-12-23

**View: not cheap enough yet.** At $29.46 (close of 2026-12-21) the base case returns about 9.4 % a year for three years, against an
assumed 8 % for the index. The shares have risen 75 % from their May low. Two risks are easy to miss. The company may owe
Eli Lilly up to $350M more for a drug it bought in 2023, and the FDA has warned it about one of its plants.
Taxes were also unusually low: at the full charge the base case returns about −1 %.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Amphastar makes hard-to-copy generic injections, plus two brands of its own: Baqsimi, a nasal spray for dangerously low blood sugar, and
Primatene Mist, an asthma inhaler sold without a prescription.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 644 | 732 | 720 | 746 |
| Owner earnings before interest, $M (operating cash + after-tax interest − capital spending − stock pay) | 139 | 169 | 112 | 128 |
| Owner earnings before interest, % of revenue | 21.6 | 23.1 | 15.6 | 17.1 |

- **Lilly gets more if Baqsimi does well.** In June the drug passed $175M of sales in a contract year, and Amphastar paid $100M. It owes
  $100M more for each year above $200M, twice at most, and $150M if total sales reach $950M by mid-2028. These payments
  are not in operating cash, so a screen misses them. All $350M would be 27 % of the company's market value.
- **The large payment could go either way.** Baqsimi has sold about $573M since the purchase. It needs about $215M a year from here to reach
  $950M in time. It sold $183M in the last twelve months, but the third quarter alone was $59M, up 10 %.
- **The FDA sent a warning letter in July** about the South El Monte plant. It does not stop sales. But repairs have slowed
  releases, raised costs and left $12.5M of orders waiting.
- **Older products keep losing price.** Third-quarter glucagon sales fell 37 % and epinephrine 19 %. Gross margin fell from 51.4 % to
  48.0 %. The company expects glucagon to fall further.
- **New products are filling the gap.** Ipratropium and teriparatide, launched within the last year, added $13M in the quarter.
  An insulin copy is waiting for FDA approval.
- **Debt is moderate:** $620M against $235M of cash and investments. It includes $345M of 2 % convertible notes due in March 2029. They
  convert at $62.96, so they will probably be repaid in cash.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +3 % | +8 % |
| Final owner-earnings margin before interest (17 % today) | 10 % | 17 % | 21 % |
| Exit multiple of owner earnings | 8 | 13.1 | 14 |
| Payments to Lilly, $M | 0 | 100 | 350 |
| Value per share in 2029 | $8 | $39 | $57 |
| **Return a year from $29.46** | **−35.6 %** | **+9.4 %** | **+24.7 %** |
| Highest price today that earns 10 % a year | $6 | $29 | $43 |

**The trend most likely to break the base case** is plant repairs and falling prices together. Revenue then falls 1 % a year and the
margin drops to 13 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Plant and price trouble, exit multiple 10 | −14.0 % | $14 |
| Plant and price trouble, exit multiple 13.1 | −4.8 % | $19 |
| Base business, but all $350M owed to Lilly | +3.7 % | $25 |
| Base business, exit multiple 10 | −0.9 % | $22 |

They are in `inputs-plant.json`, written before either file was run.

- **Starting margin** is the last twelve months' cash.
- **Base growth** is above the recent average of about 1 %, because of the new products.
- **Base multiple** is the company's own today, after debt and cash.
- **Shares** are 43.5M: October's count plus the company's own figure for options. Another 3.6M options have an average exercise price
  of $33. They would dilute holders in the base and bull cases, which I did not count.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the FDA closes the warning letter, gross margin returns above 50 %, and
revenue still grows 5 % or more. A price near $22 would also do it, since the base business then earns 10 % even at a multiple of 10.

**The base case is broken if** any of these happens:
- the FDA stops products from the plant or blocks new approvals there;
- gross margin falls below 46 % for a full year;
- a generic Baqsimi is approved;
- all of Lilly's payments fall due without matching profit from the drug.

**Next review:** late February 2027, with full-year results.

## Limits

- The share of sales made at the warned plant is not in the parts of the filings I read.
- Payments to partners for early drugs, up to $356M if everything succeeds, are left out. Most depend on sales that do not exist yet.
- The notes due in 2029 will cost more than 2 % to replace. That is not in the cases.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked taxes against the September report on 2026-12-24. No input changed.

- **The starting margin counts tax savings that will run out.** Amphastar paid $7M of income tax in the last 12 months against a charge of
  $31M. Part of the gap came from using up $15M of earlier refunds and deposits this year; only $2.5M of those are left.
- **With tax at the full charge,** the margins would be 3.2 points lower and the base case would return about −1 % a year, not 9.4 % ([FINDING-417](../../findings/FINDING-417-low-cash-taxes.md)).

## Sources

SEC EDGAR, CIK 1297184 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001297184-26-000051; 10-Q: 0001297184-26-000053
- FDA warning letter, 2026-07-08: 0001297184-26-000041
- Baqsimi sales in 2023 and 2024: 10-K 0001297184-25-000008; in 2025: 10-K 0001297184-26-000009
