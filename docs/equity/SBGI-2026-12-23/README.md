# Sinclair (SBGI): 2026-12-23

**View: not attractive at this price; the shares are near their high for the year and rest on $4.0B of debt.** At $17.81 (close of 2026-12-23) the base case returns about 6 % a year for three years, against an assumed 8 % for the index. If homes drop cable
faster, holders lose between about half and all of their money.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Sinclair owns or runs local TV stations across the United States and owns the Tennis Channel. About half its revenue is fees that cable and streaming companies pay per home. Most of the rest is advertising.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 3,134 | 3,548 | 3,169 | 3,376 |
| Operating profit, $M | −331 | 551 | 173 | 291 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 98 | −37 | 64 | 210 |

- **2026 is a record election year.** Political advertising should reach about $455M, against almost nothing in 2025. The company's own profit measure should be $825M to $835M in 2026. It was $483M in 2025. I use the average of the two years.
- **Ordinary advertising is slipping.** It fell 4 % last quarter. Fees rose only 1 %.
- **Interest takes most of the cash.** Net interest is about $290M to $295M this year. I estimate the business earns about $440M before interest in an average year.
- **It has cash outside the borrowing company.** Of its $659M of cash, $489M sits in Sinclair Ventures, which does not owe the $4.0B. Other investments are in the accounts at $363M.
- **It keeps Ventures for now.** The company looked at splitting it off and decided in November not to.
- **It is swapping stations.** In December 2026 it traded stations in three markets for Gray's stations in three others. No money changed hands. It says it is still looking at other deals.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | 0 % | +1.5 % |
| Final owner-earnings margin (13 % today) | 9 % | 13.5 % | 17 % |
| Exit multiple of owner earnings | 6.5 | 9 | 9.5 |
| Value per share | $0 | $21 | $47 |
| **Return a year from $17.81** | **−100 %** | **+6.3 %** | **+38.0 %** |
| Highest price today that earns 10 % a year | $0 | $16 | $35 |

**The trend most likely to break the base case** is homes dropping cable faster than fees rise, while ordinary advertising keeps shrinking. Revenue falls 3 % a year and the margin drops to 10.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Cable shrinks faster, exit multiple 7.5 | −100 % | $0 |
| Cable shrinks faster, exit multiple 9 | −54.2 % | $1.29 |
| Base business, exit multiple 7.5 | −11.9 % | $9.14 |

They are in `inputs-cable.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 49 % of companies with similar margins did as well as this base case over three years, and 31 % did as badly as the
stress case. Few of those companies had this much debt.

- **Starting margin** of 13 % is about $440M before interest: average yearly profit of about $655M by the company's measure, less $77M of capital spending, $52M of stock pay and about $85M of tax.
- **Starting revenue** of $3,370M is the average of 2025 and the 2026 forecast.
- **Cash** of $859M is $609M of September cash plus $250M for the other investments, which I count at about two thirds of their accounting value. I left out $50M that the business needs day to day.
- **Base multiple** is 9, a little below the company's own multiple of about 10 today and the same as in the Nexstar dossier. At a multiple of 10 the value would be about $6 higher.
- **Shares** are 74M: 72.3M in September plus an allowance for unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** a deal brings debt well below $3B, or the price falls to about $9. At that price the base business earns 10 % a year at a multiple of 7.5.

**The base case is broken if** any of these happens:
- fee revenue falls for two quarters;
- ordinary advertising falls more than 5 % in 2027;
- the 2027 forecast for the company's profit measure is below $480M;
- it pays for a large purchase with more debt.

**Next review:** fourth-quarter results in late February 2027.

## Limits

- Debt makes everything larger: one point of margin changes the value by about $5 a share, more than a quarter of the price.
- The $4.0B is owed by the TV business and not by Ventures. If the TV business failed, holders might keep something worth several dollars a share in Ventures. The cases that show $0 ignore this, so they are too low.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1971213 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and 2026 forecast: 0001971213-26-000046
- 10-Q (other investments, debt): 0001971213-26-000047
- Results for 2025: 0001971213-26-000009
- Station swap with Gray: 0001971213-26-000056
