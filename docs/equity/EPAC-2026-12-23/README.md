# Enerpac Tool Group (EPAC): 2026-12-23

**View: a good business at a high price; wait.** At $34.11 (close of 2026-12-23) the base case returns about 16 % a year for three years, against an assumed 8 % for the index. But it needs today's
multiple of 19 to last. At 13 the base case earns about 1 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Enerpac makes heavy hydraulic tools for lifting, bolting and cutting, and sends crews to use them at plants. In October 2026 it bought SFE Group, which makes portable machining and welding tools.

| Year to August | 2024 | 2025 | 2026 |
|---|---|---|---|
| Revenue, $M | 590 | 617 | 652 |
| Operating profit, $M | 122 | 134 | 129 |
| Owner earnings, $M (operating cash + after-tax interest − capital spending − stock pay) | 67 | 86 | 112 |

- **Tools are growing, services are not.** Without purchases and currency moves, product sales rose 7 % in the year and service sales fell 12 %, mainly in Europe and the Middle East.
- **Service work picked up late in the year.** It grew 9 % in the last quarter.
- **Margins slipped.** Gross margin fell from 50.5 % to 49.2 %. Fourth-quarter profit fell 13 %, partly because of deal costs and bonuses.
- **Cash was unusually good in 2026.** Stocks of goods fell and capital spending was only $11M, down from $19M.
- **SFE Group cost about $472M:** $452M in cash and $20M in share awards. It had sales of about $170M and adjusted profit (EBITDA) of about $44M, so the price was nearly 11 times that profit.
- **The 2027 forecast** is sales of $825M to $845M, with ten months of SFE, and 4 % to 6 % growth without it.
- **Debt has gone from almost nothing to about 2.3 times** yearly adjusted profit.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +5 % | +7 % |
| Final owner-earnings margin before interest (14.5 % today) | 11 % | 16 % | 18 % |
| Exit multiple of owner earnings | 11 | 18.8 | 20 |
| Value per share | $12 | $53 | $68 |
| **Return a year from $34.11** | **−28.8 %** | **+15.5 %** | **+26.1 %** |
| Highest price today that earns 10 % a year | $9.25 | $39.51 | $51 |

**The trend most likely to break the base case** is that industrial spending stays flat and service work keeps shrinking. Sales then stay where they are and the margin slips to 13 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Industry stays flat, exit multiple 13 | −12.9 % | $17 |
| Industry stays flat, exit multiple 18.8 | +0.3 % | $26 |
| Base business, exit multiple 13 | +1.4 % | $27 |

They are in `inputs-industry.json`, written before either file was run.

- **Starting revenue** of $827M is Enerpac's 2026 sales plus about $175M for a year of SFE.
- **Starting margin** of 14.5 % is about $120M. It adds SFE's profit but charges normal capital spending and tax, so it is only a little above 2026's $112M.
- **Cash and debt** of $142M and $612M are my estimates after the purchase. The debt is the $300M loan and $312M drawn on the credit line.
- **Base multiple** is the company's own today, after debt and cash.
- **Shares** are 52.3M: 51.3M in October plus an allowance for awards, including those given to SFE's staff.
- **Few similar companies did as well as the base case.** It needs yearly owner earnings to reach 1.3 times today's figure in three years. In the past, 32 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).

## What would change the view

**It earns a fresh valuation, and may be attractive, if** service sales grow for three quarters running and gross margin is back above 50 %, or the price falls to about $27. At that price the base
business earns 10 % a year at a multiple of 13.

**The base case is broken if** any of these happens:
- sales without purchases grow by less than 2 % in 2027;
- adjusted profit for 2027 comes in below the forecast of $195M to $205M;
- service sales fall again over a full year;
- it makes another large purchase before debt is below twice yearly adjusted profit.

**Next review:** first-quarter results, which had not been filed when I wrote this.

## Limits

- One point of margin changes the value by about $3.80 a share.
- SFE's figures come from the company's own releases and are not audited accounts.
- The company recorded an expected $7M tariff refund. I count none of it.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 6955 (`facts.json` holds annual figures with accession numbers):
- Results for the year to 2026-08-31 and forecast: 0001171843-26-006921; 10-K: 0000006955-26-000109
- SFE Group purchase completed (sales and profit): 0001140361-26-041034
