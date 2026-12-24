# Asbury Automotive (ABG): 2026-12-24

**View: avoid at this price; look again near $125.** At $207.96 (2026-12-24) the base case returns about 2.6 % a year for three years, against an assumed 8 % for the index.
Its profit per new car is still far above 2019. If most of that goes, the loss is 20 % to 31 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Asbury owns 155 car dealerships in the United States and a company that sells service contracts.

| | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|
| Revenue, $M | 17,189 | 17,999 | 17,588 |
| Operating profit, $M | 836 | 861 | 746 |
| Write-downs inside operating profit, $M | 150 | 141 | 119 |
| Net income, $M | 430 | 492 | 468 |

- **Profit is falling on every line.** Last quarter gross profit fell 9 % and operating profit 15 %, partly because it sold some dealerships.
- **Net income overstates the business.** It includes $126M of gains, before tax, from selling dealerships this year. Those cannot repeat every year.
- **Service shrank too.** In dealerships open in both years its gross profit fell 2 %, while AutoNation's rose 1 %.
- **Debt is $3.4 billion,** 3.5 times yearly earnings by its own measure. It bought dealerships for $1.8 billion in 2025.
- **Cheap debt runs out.** $1.2 billion of notes at about 4.6 % come due in 2028 and 2029.
- **It spends far more than its depreciation:** $248M on property and equipment in nine months, against $69M.
- **There is a real chance of improvement.** All stores moved to one new software system in October. Stores that moved first grew service profit by 5 %.
- **A new chief executive** took over in May. A consumer regulator dropped its case in October, but may file it again.

## Why its car profits look less safe than AutoNation's

Asbury earned $2,949 on each new car last quarter, against $1,619 in late 2019. That is 5.6 % of the price, up from 4.3 %. AutoNation's share is already back below 2019.

**A different mix of brands does not explain it.** Asbury has bought several large groups since 2019, so I checked each type of car:

| Gross profit per new car | Late 2019 | Last quarter |
|---|---|---|
| Luxury | $3,586 | $5,974 |
| Imports | $674 | $2,028 |
| Domestic | $1,822 | $2,129 |
| All, at the 2019 mix | $1,619 | $3,054 |

Imports, such as Toyota and Honda, make up over half of its new cars and earn three times as much as in 2019. The average for all cars fell 12 % in the last year.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −1 % | +1.5 % | +3 % |
| Final margin after tax, before interest (2.9 % today) | 2.0 % | 2.8 % | 3.3 % |
| Exit multiple of that profit | 11 | 12 | 13 |
| Claims, $M | 50 | 50 | 50 |
| Value per share | $71 | $225 | $352 |
| **Return a year from $207.96** | **−30.2 %** | **+2.6 %** | **+19.2 %** |
| Highest price today that earns 10 % a year | $53 | $169 | $265 |

**The trend most likely to break the base case** is profit per new car going most of the way back to 2019:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Car profits fall further, exit multiple 10 | −31.4 % | $50 |
| Car profits fall further, exit multiple 12 | −19.8 % | $81 |
| Base business, exit multiple 10 | −7.0 % | $126 |

They are in `inputs-carprofit.json`, written before either file was run.

- **Profit** starts from operating profit without one-off items. I take off interest on cars in stock and 25 % tax.
- **Property spending** is set at $200M a year, not this year's higher rate. That is my assumption and it helps the company.
- **Base margin** of 2.8 % is about last quarter's rate, plus small savings from the software.
- **Exit multiple:** 12 before interest equals about 8 times net income, close to today. The shares ended the last three years at 8 to 11 times.
- **Claims** are higher interest when the cheap notes are replaced.
- **Shares** are 18.05M, including staff awards.

[AutoNation](../AN-2026-12-24/README.md) has the comparison table. It is the better of the two on every line there.

## What would change the view

**It earns a fresh valuation if** the price is near $125, or service gross profit grows by 5 % in dealerships open in both years.

**The bear case is likely if** profit per new car falls below $2,400.

**Next review:** early February 2027, with full-year results.

## Limits

- The service-contract company collects cash years before it books the profit. I did not add that cash, because it is owed as future repairs.
- `margins.json` has gaps, because the company changed how it reports property spending.

## Sources

SEC EDGAR, CIK 1144980 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001144980-26-000109; 10-Q: 0001144980-26-000112
- Results for 2025: 0001144980-26-000007; for 2019: 0001144980-20-000010
- Chief executive: 0001144980-26-000083. Share prices: Yahoo closes
