# Green Brick Partners (GRBK): 2026-12-24

**View: wait for a lower price, near $40; a very good homebuilder while new home sales are falling fast.** At $49.00 (close of 2026-12-24) the base case returns about 4.2 % a year for three years, against an assumed 8 % for the index.
If its gross margin falls to the level of an ordinary builder, the loss is 2 % to 8 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Green Brick buys land, prepares it and builds homes on it, mostly in Dallas and other Texas cities. It sells about 3,900 homes a year.

| | 2023 | 2024 | 2025 | Quarter to September 2025 | Quarter to September 2026 |
|---|---|---|---|---|---|
| Revenue, $M | 1,778 | 2,099 | 2,098 | 492 | 448 |
| Profit before tax, $M | 391 | 512 | 438 | 107 | 78 |
| Before-tax margin | 22 % | 24 % | 21 % | 22 % | 17 % |

- **It keeps more of each sale than other builders.** Gross margin was 28.0 % last quarter, against 20.9 % at M/I Homes. It prepares its own land, bought years earlier.
- **That margin is falling fast.** It was 32.1 % a year before. Discounts reached 11 % of new orders, and the average price fell 12 %.
- **Sales hold up only because prices fall.** Orders rose 3 % in number and fell 1 % in dollars.
- **Debt is low.** Home building debt is $305M, against $2.0B of shareholders' money.
- **Profit goes into land.** It owns 40,900 lots, about ten years of sales. Operations produced $451M of cash in five years, against $1,462M of profit.
- **It bought back shares** for $84M in 2025 and $18M last quarter.
- **Two investors matter.** Greenlight Capital had 22 % of the votes and the co-founder 4.5 % in the last annual report.

## What national figures say

New home sales have dropped since the company's last report. These are monthly US figures at a yearly rate.

| | November 2025 | October 2026 | November 2026 |
|---|---|---|---|
| New homes sold, thousands | 757 | 632 | 562 |
| Months of supply | 7.7 | 8.9 | 10.1 |
| Homes finished, thousands | 1,007 | 900 | 741 |

- **Texas building permits were 20 % lower** in November than a year before.
- **Mortgage rates are about 7.2 %,** up from 7.0 % in September.
- Monthly figures jump around and are revised, but all of these point the same way.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −5 % | +2 % | +6 % |
| Final margin after tax, before interest (14.0 % today) | 6.8 % | 12.3 % | 15.3 % |
| Exit multiple of that profit | 12 | 9 | 10 |
| Claims, $M | 50 | 195 | 400 |
| Value per share | $33 | $55 | $82 |
| **Return a year from $49.00** | **−12.6 %** | **+4.2 %** | **+18.7 %** |
| Highest price today that earns 10 % a year | $25 | $42 | $62 |

**The trend most likely to break the base case** is that the margin advantage disappears. With gross margin at 22 % and flat sales:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Gross margin 22 %, exit multiple 8 | −8.4 % | $28 |
| Gross margin 22 %, exit multiple 10 | −2.5 % | $34 |
| Base business, exit multiple 7 | −3.1 % | $33 |

They are in `inputs-margins.json`, written before either file was run.

- **Profit is used instead of cash,** because cash depends on how much land it buys. Claims include the extra land that growth needs, plus $50M of preferred shares.
- **Starting revenue** of $1,800M and the margin are last quarter's, for a full year.
- **Base margin** assumes that gross margin slides from 28 % to about 25.5 %.
- **The bear multiple is higher** because profit would be at a low point. The value is then about 72 % of today's book value.
- **I had not seen the November sales figures when I set the cases.** They make the base case less likely.

## Compared with M/I Homes

| Quarter to September 2026 | Green Brick | M/I Homes |
|---|---|---|
| Gross margin | 28.0 % | 20.9 % |
| Fall in a year, points | 4.1 | 3.0 |
| Home orders, against a year before | +3 % | −2 % |
| Debt, share of capital | 13 % | 18 % |
| Price ÷ profit, last quarter for a year | 9.1 | 11.3 |
| Price ÷ book value | 1.06 | 0.89 |

**Green Brick costs less against its profit and more against its land.** That is fair if its margin lasts. If it does not, M/I Homes is safer, because it sells below the cost of its homes and land. I have not valued it.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is near $40, or gross margin stays above 27 % for two more quarters while sales recover.

**The base case is broken if** any of these happens:
- gross margin falls below 24 %;
- it writes down land by more than $50M;
- orders fall more than 10 % for two quarters.

**Next review:** late February 2027, with fourth-quarter results. New home sales are published each month.

## Limits

- **The bear case is not a repeat of 2008,** when many builders lost most of their value.
- Its margin was 11 % to 15 % before tax from 2015 to 2020, well below today's. The base case assumes that it stays higher.
- `margins.json` measures cash after land purchases, so its 4 % average understates profit in years of growth.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1373670 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001628280-26-067938; 10-Q: 0001628280-26-067949
- 10-K for 2025 (owners, brands): 0001628280-26-011798
- M/I Homes results: 0000799292-26-000030
- FRED series, read 2026-12-24: HSN1F, MSACSR, COMPU1USA, TXBPPRIVSA, MORTGAGE30US
