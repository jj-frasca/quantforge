# Cracker Barrel (CBRL): 2026-12-23

**View: avoid for now; the recovery is real, but the price already counts on more.** At $62.67 (close of 2026-12-23) the base case returns about 7 % a year for three years, less than the 8 % assumed for the index. If visits fall again, the shares return between −23 % and −1 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Cracker Barrel runs 655 restaurants with gift shops, mostly beside American highways. Its year ends around July 31. In August 2025 a new logo angered many guests, and the company dropped it.

| Year to July | 2024 | 2025 | 2026 | 12 months to October 2026 |
|---|---|---|---|---|
| Revenue, $M | 3,471 | 3,484 | 3,319 | 3,349 |
| Operating profit, $M | 45 | 55 | −12 | 34 |
| Operating cash − capital spending, $M | 41 | 60 | 88 | 155 |

- **Guests have stopped leaving.** Visits rose 0.4 % last quarter, after falling 7.3 % a year earlier. Sales at existing restaurants rose 5.8 %, but 4 points of that were higher prices.
- **Visits fell 3.0 % and then 7.6 % in the two years before.** The latest gain is small next to that.
- **Recent cash is flattered.** The last column includes a $47M legal settlement and about $15M of tariff refunds.
- **The forecast went up.** For the year to July 2027 it expects $195M to $210M of adjusted profit before depreciation, and $110M to $125M of capital spending.
- **Debt is lower**: $342M, against $550M a year ago. It sold 26 restaurant sites for $77M and now rents them.
- **It closed or sold its loss-making biscuit restaurants** in July.
- **The leaders changed.** David Deno, who used to run the owner of Outback Steakhouse, became chief executive in August. The head of accounting left in December.
- **The shares have more than doubled in a year**, from about $25.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +2.5 % | +4 % |
| Final owner-earnings margin before interest (2.0 % today) | 0.8 % | 3.3 % | 4.5 % |
| Exit multiple of owner earnings | 9 | 15 | 17 |
| Value per share | $0 | $76 | $129 |
| **Return a year from $62.67** | **total loss** | **+6.7 %** | **+27.1 %** |
| Highest price today that earns 10 % a year | $0 | $57 | $97 |

**The trend most likely to break the base case** is that visits fall again once price rises slow. Revenue is flat and the margin stays at 2 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Visits fall, exit multiple 12 | −23.1 % | $21 |
| Visits fall, exit multiple 15 | −15.9 % | $28 |
| Base business, exit multiple 12 | −1.2 % | $45 |

They are in `inputs-visits.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 33 % of companies with similar margins did as well as this base case over three years, and 45 % did as badly as the stress case. For the base case: the margin was about 7 % before 2020. Against it: it has been below 4 % since 2022.

- **Starting margin** of 2.0 % is about $67M: the middle of the profit forecast, less $117M of capital spending, about $13M of stock pay and a small tax bill.
- **Compared with the past:** the five-year average is 2.5 %, and the base case ends at 3.3 %. The reasons to expect more are the closed biscuit business, the lower debt and visits that no longer fall ([FINDING-416](../../findings/FINDING-416-margins-return-to-average.md)).
- **Base multiple** is 15. The company's own multiple is 26 today, because profit is still low.
- **Debt** is the full $345M owed on convertible notes. Drawings of $4.5M on the credit line are left out.
- **Shares** are 23.0M, including unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $45, or visits grow for four quarters in a row while price rises slow to 3 %.

**The base case is broken if** any of these happens:
- visits fall for two quarters;
- adjusted profit before depreciation is below $190M for this year;
- capital spending has to rise above $140M to repair old restaurants;
- the company sells more restaurants to pay its bills.

**Next review:** holiday-quarter results in early March 2027.

## Limits

- One point of margin changes the value by about $27 a share, so small errors matter a lot.
- The notes can turn into shares above $72.23. A hedge covers this up to about $87. The bull case ignores the cost above that.
- It still owns the land and buildings of 330 restaurants. I did not value them separately, so a sale could be worth more than the bear case shows.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

[Restaurant news report on the quarter](https://www.nrn.com/family-dining/cracker-barrel-sees-first-positive-same-store-sales-since-rebranding-controversy).

SEC EDGAR, CIK 1067294 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-30 and forecast: 0001104659-26-133605
- 10-Q (visits, prices, notes): 0001104659-26-133636
- 10-K for the year to 2026-07-31: 0001104659-26-110772
- New chief executive: 0001104659-26-086902
- Sale of 26 sites and the biscuit restaurants: 0001104659-26-085071
- Head of accounting: 0001104659-26-135315
