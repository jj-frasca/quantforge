# Huron Consulting (HURN): 2026-12-24

**View: growing well, but the price already counts on it; better near $150.** At $180.03 (2026-12-24) the base case returns about 3.4 % a year for three years, against an assumed 8 % for the index.
If hospitals and universities cut consultants, the loss is 12 % to 23 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Huron advises hospitals (51 % of sales) and universities (29 %), and some companies (20 %). It also runs back-office work for them and installs their software.

| $M | 2022 | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|---|
| Sales | 1,159 | 1,399 | 1,522 | 1,699 | 1,860 |
| Operating profit | 100 | 125 | 169 | 179 | 196 |
| Operating cash | 85 | 135 | 201 | 193 | 142 |

- **Growth is strong.** Sales before travel costs rose 11.6 % last quarter, and 6.7 % without purchased companies. Hospital work rose 16.5 %, almost half of it purchased.
- **It raised its profit forecast.** It now expects $9.20 to $9.40 a share for 2026, by its own measure. That measure leaves out some real costs, such as $12.6M of extra payments for companies it bought.
- **Cash is behind profit.** Unpaid bills and work not yet billed grew by $100M in nine months. Operating cash fell to $15M, from $67M a year earlier.
- **Share pay is large.** It was $46.5M in 2025, about a quarter of operating profit.
- **It borrowed to buy its own shares.** It spent $234M on them in nine months. Bank loans rose from $511M to $815M in the same time.
- **An old investment is going bad.** It lent $40.9M to Shorelight, which brings foreign students to American universities. The notes are now valued at $22.3M and fall due on 17 January 2027. I count them as zero.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | 0 % | +7 % | +10 % |
| Final owner-earnings margin, before interest (about 9.2 % today) | 6.5 % | 9.8 % | 11 % |
| Exit multiple of owner earnings, debt included | 11 | 16 | 18 |
| Taken off the cash, $M | 75 | 40 | 30 |
| Value per share | $47 | $199 | $286 |
| **Return a year from $180.03** | **−35.8 %** | **+3.4 %** | **+16.7 %** |
| Highest price today that earns 10 % a year | $36 | $149 | $215 |

**The trend most likely to break the base case** is that hospitals and universities cut consultants:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Hospitals and universities cut consultants, exit multiple 12 | −22.5 % | $63 |
| Hospitals and universities cut consultants, exit multiple 16 | −12.4 % | $91 |
| Base business, exit multiple 12 | −7.1 % | $108 |

They are in `inputs-budgets.json`, written before either file was run.

- **Owner earnings today are about $171M before interest, my estimate.** I start from the company's $9.30 a share, add back $33M of interest after tax, and take off about $15M for software it builds, job cuts and higher equipment spending.
- **The cash flow shows less.** Operating cash over the last year, after capital spending, software and share pay, was only about $55M. The base case assumes that the unpaid bills are collected.
- **The base case asks for a lot.** Yearly owner earnings must end about 30 % higher. In the past, 35 % of similar companies managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)). Measured from the cash flow, Huron's five-year average margin was 5 %.
- **Hospitals and universities cut consultants** means sales grow 1 % a year and the margin falls to 8 %. Both kinds of client depend on public money. So far, tight budgets have not slowed total sales, but consulting for universities shrank last quarter.
- **Taken off the cash, base $40M:** $27.9M still owed for purchased companies, and $12M for more of the same and job cuts. `ledger.json` lists every item (ADR-512).

## Compared with FTI Consulting

| | Huron | [FTI Consulting](../FCN-2026-12-24/README.md) |
|---|---|---|
| Sales last quarter | Up 11.6 % | Up 5.9 % |
| Debt less cash | $789M | $764M |
| Market value | About $2.9B | About $5.7B |
| Base return a year | +3.4 % | +1.5 % |

Huron grows faster but owes far more for its size. Both have used loans to buy back shares, so a bad year would hurt more than it used to.

## What would change the view

**It becomes attractive if** the price falls to about $150, or if operating cash passes $230M in a year.

**The base case is broken if** either of these happens:
- sales without purchased companies grow less than 3 % for two quarters;
- unpaid bills keep growing faster than sales through early 2027.

**Next review:** late February 2027, with full-year results.

## Sources

Annual report of February 2026; third-quarter report and results of November 2026.
