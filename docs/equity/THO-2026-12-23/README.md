# Thor Industries (THO): 2026-12-23

**View: worth watching; the price asks only for a modest recovery, but sales are still falling.** At $66.65 (close of 2026-12-23) the base case returns about 15 % a year for three years, against an assumed 8 % for the index. If retail sales keep falling, the
result is between −16 % and −9 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Thor is the world's largest maker of caravans and motorhomes, with brands such as Jayco, Keystone and Airstream, and Hymer in Europe. Its business year ends on July 31.

| Year | 2024 | 2025 | 12 months to July 2026 |
|---|---|---|---|
| Revenue, $M | 10,043 | 9,579 | 9,608 |
| Net income, $M | 265 | 259 | 178 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 368 | 424 | 142 |

- **Demand is getting worse.** Sales fell 11 % in the quarter to October 2026 and profit was close to zero. That quarter is usually weak.
- **The company expects a poor year.** For the year to July 2027 it forecasts sales of $8.5B to $9.0B and earnings of $2 to $3 a share. It assumes the North American market falls to about 270,000 units and does not recover.
- **It has lost customers to rivals.** Its share of North American caravans fell from 38.2 % to 35.4 % in a year. Part of that was planned, as it closed weak brands. It gained share in motorhomes.
- **It has a new plan.** On December 21 it said it aims to add about $350M a year to profit before interest, tax and depreciation by July 2031, without a better market.
- **Dealers are not overstocked.** They hold about 8 % fewer Thor vehicles than a year ago.
- **Debt is modest.** It owes about $0.9B and holds $0.4B of cash. It has also promised to buy back up to $3.2B of vehicles if dealers fail. This cost it only $7M in 2024 and nothing material since, but it matters most in a deep slump.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −5 % | +2.5 % | +7 % |
| Final owner-earnings margin (3.1 % today) | 1.8 % | 4 % | 5 % |
| Exit multiple of owner earnings | 8 | 13 | 14 |
| Value per share | $19 | $101 | $157 |
| **Return a year from $66.65** | **−33.9 %** | **+15.0 %** | **+33.0 %** |
| Highest price today that earns 10 % a year | $14 | $76 | $118 |

**The trend most likely to break the base case** is retail demand. Sales keep falling in North America and Europe, and Thor gives more discounts. Revenue falls 3 % a year and the margin drops to 2.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Demand keeps falling, exit multiple 10 | −16.2 % | $29.50 |
| Demand keeps falling, exit multiple 13 | −8.7 % | $38.08 |
| Base business, exit multiple 10 | +6.2 % | $59.94 |

They are in `inputs-retail.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 43 % of companies with similar margins did as well as this base case over three years, and 36 % did as badly as the
stress case.

- **Starting revenue** is $8,750M, the middle of this year's forecast, not the higher figure in the table.
- **Starting margin** of 3.1 % is about $273M before interest: forecast earnings of about $131M, plus $33M of interest after tax, plus about $260M of depreciation and write-downs of past purchases, less about $150M of capital spending.
- **Base margin** of 4 % compares with about 3.7 % before interest on average over the last three years.
- **Base multiple** of 13 is a little below the company's own of about 15 today, because profit is low this year.
- **Shares** are 52.5M: 51.8M on November 30 plus an allowance for unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** North American retail sales stop falling for two quarters while its caravan market share rises, or the price falls to about $60. At that price the base business earns 10 % a year at a multiple of 10.

**The base case is broken if** any of these happens:
- it cuts the forecast below $2 a share;
- its share of North American caravans falls below 34 %;
- dealer stocks rise while retail sales fall;
- buying vehicles back from failed dealers costs it more than $25M in a year.

**Next review:** second-quarter results in early March 2027.

## Limits

- One point of margin changes the value by about $27 a share, two fifths of the price.
- This is a business that swings a lot: sales were $16.3B in the year to July 2022.
- The SEC data feed stops at July 2026. The latest report ends on October 31, so `facts.json` uses that date and refuses to give 12-month totals. I took the October quarter from the 10-Q itself. Capital spending comes from the 10-K.
- Thor announced a letter of intent to buy Carthago, a German motorhome maker, on December 17. I found no price and left it out.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 730263 (`facts.json` holds annual figures with accession numbers):
- Results, questions and answers and forecast for the quarter to 2026-10-31: 0000730263-26-000038
- 10-Q for the same quarter (cash, debt, share count): 0000730263-26-000037
- Five-year improvement plan: 0000730263-26-000044
- 10-K for the year to 2026-07-31 (capital spending, buy-back promises): 0000730263-26-000027
