# Lear (LEA): 2026-12-23

**View: closer look; it buys back a lot of stock at a modest price, but its profit depends on how many cars are built.** At $101.62 (close of 2026-12-23) the base case returns about 14 % a year for three years, against an assumed 8 % for the index. If car production keeps falling, the
shares lose 7 % to 16 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Lear makes car seats and electrical systems. General Motors bought 22 % of its output in 2025, Ford 12 %, and Mercedes-Benz and Volkswagen 10 % each.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 23,467 | 23,306 | 23,259 | 23,794 |
| Net income, $M | 572 | 507 | 437 | 584 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 555 | 497 | 461 | 630 |
| Shares bought back, $M | 296 | 417 | 325 | 525 |

- **Profit is rising while car production falls.** Last quarter sales rose 2 % and core operating profit rose 6 %, although 2 % fewer cars were built.
- **The margin is thin.** Core operating profit was 4.4 % of sales last quarter. It leaves out about $200M of restructuring costs this year. Similar costs have come back each year, so I count them.
- **Sales are running a little low.** At a conference in early December the company said sales for 2026 would be near the bottom of its $23.35B to $23.75B range.
- **2027 looks flat.** Some contracts end, and new ones reach full size only in 2028 and 2029.
- **It buys back many shares.** It has spent $350M this year and may spend up to $1.5B by the end of 2029. That limit is about 30 % of the company's value today.
- **Debt is manageable.** It owes $2.7B at an average rate near 4 %, and holds $889M of cash. Notes of $550M are due in 2027.
- **The finance chief changes on March 1, 2027.** Jared Fedele replaces Jason Cardew, who is retiring.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −5 % | +1 % | +3 % |
| Final owner-earnings margin (2.6 % today) | 1.4 % | 3 % | 3.8 % |
| Exit multiple of owner earnings | 7 | 10.5 | 11.5 |
| Value per share | $17 | $152 | $236 |
| **Return a year from $101.62** | **−44.6 %** | **+14.4 %** | **+32.5 %** |
| Highest price today that earns 10 % a year | $13 | $114 | $178 |

**The trend most likely to break the base case** is car production. It falls slowly, mostly in China and Europe, and car makers refuse to pay for lower volumes. Revenue falls 2.5 % a year and the margin drops to 2.1 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Production falls, exit multiple 8 | −16.3 % | $45 |
| Production falls, exit multiple 10.5 | −6.5 % | $62 |
| Base business, exit multiple 8 | +4.2 % | $86 |

They are in `inputs-volume.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 50 % of companies with similar margins did as well as this base case over three years, and 36 % did as badly as the
stress case. The base case is about an even bet.

- **Starting margin** of 2.6 % is about $620M before interest. The company forecasts free cash flow of $565M to $665M; I add interest after tax and take off stock pay.
- **Base margin** of 3 % is what is left if restructuring costs fall by about half.
- **Base multiple** is 10.5, slightly below the company's own multiple of 11.4 today, which rests on a year of heavy restructuring.
- **Claims** of $250M are $144M for other owners of its subsidiaries and about $106M of pension and medical shortfalls.
- **Shares** are 49.2M: 48.2M in October plus an allowance for unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $86, or the 2027 forecast shows restructuring costs below $120M with core operating profit above $1.15B.

**The base case is broken if** any of these happens:
- core operating profit falls below 4 % of sales for two quarters;
- General Motors or Ford moves a large seat contract to another supplier;
- the 2027 forecast shows sales more than 4 % lower;
- it still spends $200M or more on restructuring in 2027.

**Next review:** fourth-quarter results and the 2027 forecast in early February 2027.

**Before using the new forecast:** Lear's free cash flow ended a median 17 % below the middle of its first forecast from 2019 to 2025, and below the range in four of seven years, though only 1 % below in 2025 ([FINDING-628](../../findings/FINDING-628-how-far-first-forecasts-miss.md)). Test the base case at the low end of the range as well.

## Limits

- Margins are thin: one point changes the value by about $62 a share, or more than half of today's price.
- Buying back shares at a low price would add value that these cases leave out, because they hold the share count flat.
- Tariff refunds pass through to customers, and I found no lasting effect on profit.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.
- Corrected 2026-12-24: owner earnings for the 12 months to September were shown as $635M, using stock pay for 2025. With stock
  pay to September they are $630M. The cases do not change.

## Sources

[Summary of the December 3 conference](https://quartr.com/events/lear-corporation-lea-goldman-sachs-industrials-and-materials-conference-2026_3gqzyqC5) and [transcript of the second-quarter call](https://www.fool.com/earnings/call-transcripts/2026/08/03/lear-lea-q2-2026-earnings-call-transcript/), for the 2027 outlook.

SEC EDGAR, CIK 842162 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-03 and forecast: 0000842162-26-000090
- 10-Q (debt, other owners, shares): 0000842162-26-000092
- New finance chief: 0000842162-26-000084
- Share purchase limit: 0000842162-26-000080
- 10-K for 2025 (customers, pensions): 0000842162-26-000011
