# TriNet (TNET): 2026-12-23

**View: fairly priced for a recovery that has not started.** At $60.43 (last trade of 2026-12-23) the base case returns about 10 % a year for three years, against an assumed 8 % for the index. If health claims
rise faster than prices again, the result is between −16 % a year and +2 %.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

TriNet handles payroll and staff matters for small companies, and buys health insurance for their workers as one large group. It bears part of the health claims itself, so a bad year for claims cuts its profit. Its largest shareholder, Atairos, owned about 38 % in January 2026.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 4,994 | 5,053 | 5,010 | 4,827 |
| Net income, $M | 375 | 173 | 155 | 172 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 405 | 136 | 169 | 219 |

- **It is losing workers.** It served 295,000 workers in September, 11 % fewer than a year before. Part of the fall followed price increases for health plans.
- **Higher prices helped profit.** Health and injury claims took 86 % of insurance revenue in nine months, against 90 % a year earlier. They took 84 % in 2023.
- **Part of this year's gain will not repeat.** It includes $21M recovered from earlier years. Last quarter's profit before tax fell 22 %, because fewer workers brought in less revenue.
- **The company sees better signs.** It says that more clients stay and that new sales are growing again. It expects 2026 profit near $3.35 a share, the top of its range.
- **Most of the cash on its balance sheet belongs to clients.** Its own cash and investments are about $377M, against $900M of debt due in 2029 and 2031.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +2.5 % | +5 % |
| Final owner-earnings margin (3.65 % today) | 2.2 % | 4.8 % | 6.2 % |
| Exit multiple of owner earnings | 9 | 15 | 16 |
| Value per share | $12 | $80 | $122 |
| **Return a year from $60.43** | **−41.5 %** | **+9.8 %** | **+26.4 %** |
| Highest price today that earns 10 % a year | $9 | $60 | $92 |

**The trend most likely to break the base case** is health costs. Claims rise faster than prices, TriNet raises prices once more and loses more clients. Revenue stays flat and the margin falls to 3.2 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Higher claims, exit multiple 12 | −15.8 % | $27.08 |
| Higher claims, exit multiple 19.2 | −8.8 % | $34.44 |
| Base business, exit multiple 12 | +2.0 % | $48.18 |

They are in `inputs-claims.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 42 % of companies with similar margins did as well as this base case over three years, and 41 % did as badly as the
stress case.

- **Starting margin** of 3.65 % is about $176M before interest. It is net income without the $21M recovery, plus after-tax interest and depreciation, less capital spending. Cash flow looks better at $219M after
  interest, but TriNet paid only $17M of income tax.
- **Base multiple** of 15 is below the 19.2 that buyers pay today, because today's profit is low. At 19.2 the base value would be about $99.
- **Shares** are 47.3M: 45.8M in October plus an allowance for 2.3M unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the number of workers grows in 2027 while claims stay below 88 % of insurance revenue, or the price falls to about $48. At that price the base business earns 10 % a
year at a multiple of 12.

**The base case is broken if** any of these happens:
- the number of workers falls more than 3 % in 2027;
- claims take more than 91 % of insurance revenue for a full year;
- clients leave after the January price changes;
- it borrows to buy back shares or a competitor.

**Next review:** fourth-quarter results and the 2027 forecast in mid-February 2027. January is when most clients choose to stay or leave.

## Limits

- One point of margin changes the value by about $18.60 a share, so small errors matter here.
- Claims for the latest quarters are estimates and may change.
- Growth, margins and multiples are my judgement. Yahoo had not yet published the daily close, so the price is its last trade of the day.

## Sources

SEC EDGAR, CIK 937098 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and 2026 forecast: 0000937098-26-000061
- 10-Q (own cash, debt, one-time recovery, awards): 0000937098-26-000065
- 10-K for 2025 (claims ratio, Atairos): 0000937098-26-000010
