# Angi (ANGI): 2026-12-23

**View: avoid until it shows that cost cuts reach the bank account; it is shrinking and has debt due in 2028.** At $5.17 (close of 2026-12-23) the base case returns about 18 % a year for three years, against an assumed 8 % for the index. But it needs the margin to triple, and few
similar companies have managed that. If homeowners and tradespeople keep leaving, holders lose between a third a year and everything.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Angi connects homeowners with plumbers, builders and other tradespeople, who pay for each request they receive.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,359 | 1,185 | 1,031 | 969 |
| Operating profit, $M | −27 | 22 | 65 | −222 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 3 | 71 | 31 | −18 |

- **It has shrunk for four years.** Sales are 45 % below 2022. They fell 9 % last quarter, a little less than the quarter before.
- **Fewer tradespeople use it.** There were 101,000 active in the United States last quarter, 14 % fewer than a year ago. Requests passed to them fell 18 %.
- **Large contractors pay more.** Their spending rose more than 20 %, and revenue per request rose 10 %.
- **A new chief executive is cutting hard.** Mike Steib took over in September 2026. The company is removing about 300 jobs to save $50M to $60M a year, and says it may spend some of that again. The cuts cost $18M to $30M.
- **The 2026 loss is a write-off** of $235M for past purchases. It cost no cash.
- **Cash flow is weak.** It made $38M of operating cash in nine months, half as much as a year ago.
- **Debt is due in August 2028.** It owes $400M at the low rate of 3.9 % and has $203M of cash. It repaid $100M this year.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −12 % | −3 % | +2 % |
| Final owner-earnings margin (2.5 % today) | 1 % | 7.5 % | 11 % |
| Exit multiple of owner earnings | 4 | 7 | 9 |
| Value per share | $0 | $8 | $23 |
| **Return a year from $5.17** | **−100 %** | **+17.6 %** | **+64.9 %** |
| Highest price today that earns 10 % a year | $0 | $6 | $17 |

**The trend most likely to break the base case** is fewer requests. Homeowners and tradespeople keep leaving, which uses up half of the savings. Revenue falls 9 % a year and the margin reaches only 4.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Requests keep falling, exit multiple 5 | −100 % | $0 |
| Requests keep falling, exit multiple 7 | −34.2 % | $1.11 |
| Base business, exit multiple 5 | +1.2 % | $4.02 |

They are in `inputs-leads.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): only 16 % of companies with similar margins did as well as this base case over three years, and 56 % did as badly as the
stress case. The base case is therefore hopeful. The evidence for it is the announced savings: $50M would by itself add about 5 points of margin. The evidence against it is four years of falling sales, through which earlier cuts did not lift cash.

- **Starting margin** of 2.5 % is about $24M before interest. The company's own profit measure, less capital spending, stock pay and tax, gives about $36M. Cash flow over 12 months gives slightly less than zero. I chose a figure between them, nearer the first.
- **Claims** of $24M are the middle of the expected cost of the job cuts.
- **Base multiple** is 7, because the business is shrinking. The company's own multiple of about 18 today reflects very low profit.
- **Shares** are 43.5M: 41.0M in October plus an allowance for unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** operating cash less capital spending and stock pay passes $50M over 12 months while revenue falls less than 5 % a year.

**The base case is broken if** any of these happens:
- requests fall more than 15 % again in the first half of 2027;
- it replaces the 2028 debt at a rate above 9 %, or cannot replace it by the end of 2027;
- the savings are mostly spent again;
- the new software is late and capital spending stays above $60M.

**Next review:** fourth-quarter results in February 2027.

## Limits

- Debt is large next to the value of the shares, and one point of margin changes the value by about $2 a share.
- The cases do not include a higher interest rate after 2028.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

`facts.json` leaves out operating cash flow, because the company has used two different tags for it. The figures above come from the filings.

SEC EDGAR, CIK 1705110 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and the job cuts: 0001705110-26-000104
- 10-Q (cash flow, debt, awards): 0001705110-26-000105
- 10-K for 2025: 0001705110-26-000011
- New chief executive: 0001104659-26-109801
