# TaskUs (TASK): 2026-12-23

**View: watch closely; AI could help or hurt it.** At $9.99 (close of 2026-12-23) the base case returns about 11 % a year for three years, against an assumed 8 % for the index. If AI replaces its
customer-service staff faster than AI work grows, the result is between −26 % and −4 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

TaskUs employs about 64,700 people, many in the Philippines and India. They answer customers' questions, check online content and prepare data for AI developers. Investment funds of Blackstone formed the company.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 924.4 | 995.0 | 1,183.5 | 1,242.8 |
| Operating profit, $M | 95.0 | 92.4 | 140.6 | 142.1 |
| Owner earnings after interest, $M (operating cash − capital spending − stock pay) | 60 | 58 | 44 | 80 |

- **Its largest client is leaving fast.** That client was 27 % of revenue a year ago and 17 % last quarter, so its spending fell by about a third. The 2025 annual report names Meta as the largest client.
- **Everyone else is growing.** Without that client, revenue rose nearly 20 % last quarter. Total revenue rose 5.4 %.
- **AI work is the fastest part.** It grew 28 %, to $75M a quarter. Customer service, the largest part, grew 7 %. Content checking fell 16 %.
- **Margins are falling.** Profit before depreciation and one-off items was 18.8 % of revenue, against 21.2 % a year earlier.
- **A second client is now large.** It went from under 10 % of revenue to 14 % in a year.
- **It borrowed to pay a dividend.** In March it paid holders $3.65 a share, $333M in all. The loan doubled to $494M and costs 6.8 % a year.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −8 % | +4 % | +9 % |
| Final owner-earnings margin (8.5 % today) | 5 % | 8 % | 10 % |
| Exit multiple of owner earnings | 6 | 12 | 13 |
| Value per share | $1 | $14 | $22 |
| **Return a year from $9.99** | **−51.6 %** | **+10.7 %** | **+30.8 %** |
| Highest price today that earns 10 % a year | under $1 | $10 | $17 |

**The trend most likely to break the base case** is that AI tools replace customer-service staff faster than AI work grows, while the largest client keeps cutting. Sales fall 4 % a year and the margin drops
to 6 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| AI replaces staff, exit multiple 8 | −26.1 % | $3.03 |
| AI replaces staff, exit multiple 12 | −12.1 % | $5.10 |
| Base business, exit multiple 8 | −4.0 % | $6.65 |

They are in `inputs-ai.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 49 % of companies with similar margins did as well as this base case over three years, and 28 % did as
badly as the stress case.

- **Starting margin** of 8.5 % is about $106M. It is this year's cash forecast ($165M) less capital spending ($45M) and stock pay, plus interest after tax. I then take off some of the costs the company
  leaves out of that forecast.
- **Claims** are $12M for the $3.65 dividend still owed on share awards that have not vested.
- **Base multiple** is the company's own today, after debt.
- **Shares** are 95.5M: 91.7M in October plus an allowance for awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the largest client's spending stops falling while the rest grows more than 15 %, or the price falls to about $6.65. At that price the base business
earns 10 % a year at a multiple of 8.

**The base case is broken if** any of these happens:
- customer-service revenue shrinks from a year earlier;
- profit before depreciation falls below 17.5 % of revenue;
- the second-largest client starts to cut as well;
- it borrows again to pay holders.

**Next review:** fourth-quarter results in late February 2027, with the first 2027 forecast.

## Limits

- One point of margin changes the value by about $2 a share.
- Management says it could gain work in 2027 as its largest client uses fewer suppliers. I give no credit for that.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1829864 (`facts.json` holds annual figures with accession numbers):
- Results and forecast for the quarter to 2026-09-30: 0001829864-26-000154; 10-Q (clients, services, loan, dividend): 0001829864-26-000156
- 10-K for 2025 (names the largest client): 0001829864-26-000012
- Management's comment on 2027: [transcript of the November 4 call](https://www.webull.com/news/15868018103720960)
