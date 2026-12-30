# Concentrix (CNXC): 2026-12-23

**View: speculative; cheap if AI replaces call-centre work slowly, and close to worthless if it does so quickly.** At $29.37 (close of 2026-12-23) the base case returns about 12 % a year for three years,
against an assumed 8 % for the index. If AI takes simple work faster, the result is between a 17 % loss a year and a total loss.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Concentrix answers calls and messages, and runs back-office work, for large companies in 74 countries. Its five largest clients bring about 19 % of sales. It bought its French rival Webhelp in 2023, mostly with debt
and shares.

| Year to November | 2023 | 2024 | 2025 | 12 months to August 2026 |
|---|---|---|---|---|
| Revenue, $M | 7,115 | 9,619 | 9,826 | 9,969 |
| Operating profit before goodwill and other write-offs, $M | 661 | 596 | 610 | 499 |
| Owner earnings after interest, $M (operating cash − capital spending − stock pay) | 435 | 333 | 476 | 485 |

- **Sales have started to shrink.** They fell 1.2 % last quarter. The company expects a fall of 3 % to 5 % this quarter before currency changes.
- **The change is uneven.** Sales to banks and insurers rose 12.5 % last quarter. Sales to healthcare clients fell 16.6 % and to technology clients 10 %.
- **It is cutting jobs on a large scale.** Severance cost $92M in nine months and affected about 30,000 employees. I count this as a normal cost.
- **It has written off $2.6B in under a year,** mostly goodwill, because its share price fell.
- **Debt is the main danger.** It owes $4.39B and holds $245M in cash, 98 % of it outside the United States. Net debt is about 2.9 times adjusted EBITDA over the last 12 months, and its lenders allow 3.75. With the same debt,
  a fall of about 23 % in that profit would reach the limit.
- **One loan falls due on December 27, 2026.** It is part of the $450M due within a year. The filings I read show no replacement, but an unused $1.1B credit line that runs to 2030 is larger than the amount due.
- **Managers are changing.** A new finance chief started on December 1. The head of customer success leaves on December 31.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −7 % | −2 % | +1 % |
| Final owner-earnings margin (7.0 % today) | 4 % | 6.7 % | 7.5 % |
| Exit multiple of owner earnings | 5 | 9 | 9.5 |
| Value per share | $0 | $41 | $71 |
| **Return a year from $29.37** | **total loss** | **+11.7 %** | **+34.2 %** |
| Highest price today that earns 10 % a year | none | $31 | $53 |

**The trend most likely to break the base case** is AI taking simple calls faster than new work arrives. Sales fall 5 % a year, the low end of this quarter's forecast, and the margin drops to 5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| AI moves faster, exit multiple 6.5 | total loss | none |
| AI moves faster, exit multiple 9 | −39.3 % | $4.93 |
| Base business, exit multiple 6.5 | −17.1 % | $12.55 |

They are in `inputs-ai.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 58 % of companies with similar margins did as well as this base case over three years, and 28 % did as badly as
the stress case. That history has no close match for AI's effect on call centres.

- **Starting margin** of 7.0 % is about $690M before interest. Cash flow and profit both point to that level, after stock pay, severance and tax.
- **Claims** of $139M are the $102M pension shortfall and half of $74M in disputed taxes.
- **Base multiple** is about the company's own today, after debt.
- **Shares** are 64.0M: 60.9M outstanding plus about 3.1M unvested shares that already receive dividends.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** sales before currency changes fall by less than 2 % for two quarters while net debt drops below $3.7B, or the price falls to about $12. At that price the base business earns
10 % a year at a multiple of 6.5.

**The base case is broken if** any of these happens:
- sales before currency changes fall 5 % or more in a quarter;
- net debt rises above 3.25 times adjusted EBITDA;
- a client among the five largest moves its work to AI or to a rival;
- severance stays near $30M a quarter through 2027.

**Next review:** fourth-quarter results and the 2027 forecast in January 2027.

**What to compare, added 2026-12-30:** The company's own forecast is a fall of 3 % to 5 % before currency changes, so its low end reaches the mark. The forecast for 2027 matters more. See [FINDING-634](../../findings/FINDING-634-what-to-compare-later-in-january.md).

## Limits

- One point of margin changes the value by about $16 a share, more than half today's price. Small errors in the inputs matter more here than in most dossiers.
- It sells some client bills to banks for early cash, $916M of them in nine months. I did not find the unpaid balance, so it is not in the debt figure.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I added up when the debt falls due on 2026-12-24. No input changed.

- **About $3.4B of the $4.4B debt falls due inside the forecast,** nearly twice the company's market value ([FINDING-419](../../findings/FINDING-419-debt-due-inside-the-forecast.md)). The page named only the first $450M.
  About $2.8B of it comes by the end of September 2028: a loan this month, a credit line secured on client bills in March 2028, $800M of notes and two bank loans. Then $600M of notes follow on March 1, 2029. The totals are my estimates, because the filing does not give the balance of each bank loan.
- **Cash and today's earnings would supply about $1.3B by March 2029.** That leaves about $2.1B. The $1.1B credit line was unused in August and runs to 2030, but the company can draw on it only while it meets its loan terms. Even then about $1B must come from new
  borrowing. The line secured on client bills,
  $620M in August, was extended in March 2026 and may be again.
- **Concentrix has borrowed again before.** It sold the $600M of notes in February 2026 to help repay $800M. But its lenders allow debt of 3.75 times profit and it is near 2.9, so falling profit would close
  that door. No case shows that.

## Sources

SEC EDGAR, CIK 1803599 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-08-31: 0001803599-26-000147; 10-Q (debt, severance, clients by industry): 0001803599-26-000155
- 10-K for the year to 2025-11-30 (largest clients, lender limits, write-offs): 0001803599-26-000027
- 8-Ks of 2026-09-18 and 2026-11-03 on management changes
