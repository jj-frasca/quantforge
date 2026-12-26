# Omega Flex (OFLX): 2026-12-24

**View: watch, better near $16 to $19.** At $20.75 (2026-12-24) the base case returns about 7.9 % a year for three years, against an assumed 8 % for the index.
If home building keeps falling, the loss is 20 % to 25 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Omega Flex makes bendable steel pipe that carries gas inside houses, sold as TracPipe. It replaces rigid iron pipe and is faster to fit. North America brings 97 % of sales.

| $M | 2022 | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|---|
| Sales | 125.5 | 111.5 | 101.7 | 98.3 | 98.1 |
| Operating profit | 31.0 | 25.8 | 21.6 | 16.9 | 11.9 |
| Operating cash | 15.2 | 23.4 | 20.9 | 17.2 | 8.5 |
| Capital spending | 0.9 | 1.6 | 2.0 | 1.8 | 1.4 |

- **It has been a very good business.** It kept 60 cents of each sales dollar after production costs in 2025 and needs little equipment. It has $43M in cash and no debt.
- **Profit has fallen every year since 2021.** Operating profit was $35.1M then.
- **Costs jumped this year.** It kept 51.6 cents of each sales dollar last quarter, against 60.2 cents a year earlier. The company blames materials, freight and tariffs for a new pipe fitting launched on 1 July.
- **The company calls this temporary.** It ties about half of the nine-month profit fall to the new fitting. In March it said tariffs would not materially affect profits.
- **Home building is still falling.** Builders started single-family homes at a yearly pace of 786,000 in November, the lowest since May 2020.
- **Some claims are no longer insured.** Pipe damaged by lightning can cause fires. Since September 2025 the company itself bears most new claims on its older yellow pipe. None was open at the end of September.
- **The dividend is larger than the cash coming in.** It costs $13.7M a year, a yield of 6.6 %. Operating cash less capital spending was $7.1M over the last year, partly because the company built up stock.
- **It changed its auditor in June** after asking several firms to bid. Neither side reported a disagreement.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −3 % | +3 % | +6 % |
| Final owner-earnings margin (about 9.1 % today) | 7.0 % | 13.0 % | 16.5 % |
| Exit multiple of owner earnings | 10 | 14 | 17 |
| Taken off the cash, $M | 20 | 11 | 8 |
| Value per share | $11 | $26 | $41 |
| **Return a year from $20.75** | **−20.1 %** | **+7.9 %** | **+25.0 %** |
| Highest price today that earns 10 % a year | $8 | $20 | $30 |

**The trend most likely to break the base case** is that home building keeps falling:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Home building keeps falling, exit multiple 10 | −25.0 % | $7 |
| Home building keeps falling, exit multiple 14 | −20.4 % | $8 |
| Base business, exit multiple 10 | −0.3 % | $15 |

They are in `inputs-housing.json`, written before either file was run.

- **Owner earnings** are operating profit after a 25 % tax, with capital spending equal to wear. Interest on the cash is left out.
- **The base margin of 13 %** means an operating margin of about 17 %, as in 2025. The five-year average is 16.5 % on cash figures that include interest (`margins.json`).
- **Few similar companies did as well as the base case.** It needs yearly owner earnings to reach 1.6 times today's figure in three years. In the past, 24 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).
- **Home building keeps falling** means sales fall 7 % a year and the margin drops to 5.5 %.
- **Taken off the cash, base $11M:** two dividends a buyer today will not receive ($3.4M each) and $4.2M for uninsured claims and other debts. `ledger.json` lists every item for each case (ADR-512).

## Compared with Cavco

| | Omega Flex | [Cavco](../CVCO-2026-12-24/README.md) |
|---|---|---|
| Tied to | New houses built on site | Homes built in factories |
| Profit | Down by two-thirds since 2021 | Flat, on record sales |
| Money | $43M in cash, no debt | $272M of free cash, almost no debt |
| Base return a year | +7.9 % | −1.6 % |
| View | Watch | Too expensive |

Omega Flex is priced closer to its weak results. Cavco is priced for growth.

## What would change the view

**It becomes attractive if** the price falls to about $19 and the share kept after production costs is back above 57 %, or single-family building starts to rise.

**The base case is broken if** any of these happens:
- the share kept after production costs is still below 54 % by mid-2027;
- a large uninsured fire claim is filed;
- sales fall more than 5 % in 2027.

**Next review:** mid-March 2027, with the annual report.

## Sources

Reports to the SEC of March, June, October and December 2026. [Home builders' association, December 2026](https://www.nahb.org/news-and-economics/press-releases/2026/12/single-family-starts-fall-to-six-year-low-as-affordability-challenges-persist).
