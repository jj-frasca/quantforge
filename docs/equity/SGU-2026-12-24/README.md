# Star Group (SGU): 2026-12-24

**View: a shrinking business at about a fair price; better near $10 to $11.** At $12.80 (2026-12-24) the base case returns about 8.7 % a year for three years, payouts included, against an assumed 8 % for the index.
If customers leave faster, the loss is 4 % to 16 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Star delivers heating oil and propane to homes in the American Northeast, and repairs heating and cooling systems. It says it is the largest seller of home heating oil in the country, with about 457,000 customers. Its year ends in September.

| $M, year to September | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| Sales | 1,952.9 | 1,766.1 | 1,784.4 | 1,957.5 |
| Operating profit | 62.5 | 61.1 | 114.5 | 174.7 |
| Operating cash | 123.7 | 111.0 | 71.0 | 69.1 |
| Capital spending | 9.0 | 10.7 | 14.9 | 17.5 |
| Spent on buying companies | 19.8 | 49.4 | 88.1 | 3.5 |

- **It loses customers every year.** Without purchases, 4.4 % left in 2026 and 4.7 % in 2025. Some switch to gas or electric heat, some move, and some find a lower price.
- **It fills the gap by buying rivals.** That cost $157M in the three years to 2025. Money spent this way is not free cash.
- **The last profit figure is too high.** $56M of the $174.7M was a paper gain on fuel hedges. The winter was also 11.5 % colder than the one before.
- **It earns a margin per gallon.** When fuel gets dearer it passes most of the cost on, but customers then use less and shop around. Fuel prices rose sharply this year.
- **It pays $0.79 a year for each unit,** or 6.2 % of the price. Payouts and unit buybacks cost $33M in 2026. It has bought back units for years: 33 million are left, from 46 million in 2020.
- **Debt is moderate.** It owes $170M, mostly on a loan that ends in September 2029.
- **State law points one way.** New York is home to 41 % of its homes. The state has passed a ban on oil, gas and propane heating in most new buildings. Sellers lost their court challenge in 2026 and have asked the Supreme Court to hear it. The ban does not cover existing homes, so the harm should come slowly.
- **Unit holders have little say.** A private general partner picks the board. In July the board raised the chief executive's salary by 41 % to $750,000.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −6 % | −2 % | +1 % |
| Final owner-earnings margin (about 4.7 % today) | 3.0 % | 4.2 % | 5.0 % |
| Exit multiple of owner earnings | 4 | 6.5 | 8 |
| Taken off the cash, $M | 42 | 25 | 25 |
| Value per unit | $5 | $16 | $27 |
| **Return a year from $12.80** | **−27.9 %** | **+8.7 %** | **+28.3 %** |
| Highest price today that earns 10 % a year | $4 | $12 | $20 |

**The trend most likely to break the base case** is that customers leave faster:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Customers leave faster, exit multiple 4.5 | −15.5 % | $6 |
| Customers leave faster, exit multiple 6.5 | −4.1 % | $8 |
| Base business, exit multiple 4.5 | −2.8 % | $9 |

They are in `inputs-losses.json`, written before either file was run.

- **Owner earnings in a normal winter are about $92M, my estimate.** I start from $140M of profit before interest, tax, depreciation and hedge gains, against $152M in the cold year just ended. Then I take off $15M of capital spending, $30M of tax and $3M paid to the general partner and managers.
- **The base case buys no more companies.** So the whole $92M is free, but sales shrink 2 % a year.
- **The low multiple of 6.5** fits a business that shrinks. It is about what the market pays today.
- **The base case needs yearly owner earnings of only 0.84 times today's figure.** In the past, 61 % of companies with a similar starting margin did at least that well ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)). Few of those had a shrinking market, so I would not lean on it.
- **Taken off the cash, base $25M:** $15M of pension and other long-term debts, $7.5M of accident claims above the money set aside for them, and a little for closing depots. `ledger.json` lists every item (ADR-512).

## Compared with Genie Energy

| | Star | [Genie](../GNE-2026-12-24/README.md) |
|---|---|---|
| Sells | Heating oil, propane and repairs | Electricity and gas supplied by others |
| Customers | Leave slowly, year after year | Can switch at any time |
| Base return a year | +8.7 % | +2.6 % |

Star has the longer ties with its customers, because it also services their boilers.

## What would change the view

**It becomes attractive if** the price falls to about $10 to $11.

**The base case is broken if** any of these happens:
- more than 5.5 % of customers leave in a year, before purchases;
- it spends more on buying companies than it pays to unit holders, and debt rises above $220M;
- profit before interest, tax, depreciation and hedge gains falls below $115M in a normal winter.

**Next review:** early February 2027, with first-quarter results. Heating season runs to March.

## Sources

Reports to the SEC of July and December 2026.
