# Gray Media (GTN): 2026-12-23

**View: avoid unless you want a bet on heavy debt.** At $7.61 (close of 2026-12-21) the base case returns about 10 % a year for three years, against an
assumed 8 % for the index. If pay-TV fees fall somewhat faster, the shares are worth nothing in this model. Debt and preferred stock are about eight times
the market value of the shares.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Gray owns local television stations across the United States. It sells advertising and charges cable and satellite firms to carry its channels.

| Year | 2022 (election) | 2023 | 2024 (election) | 2025 |
|---|---|---|---|---|
| Revenue, $M | 3,676 | 3,281 | 3,644 | 3,095 |
| Political advertising, $M | 515 | 79 | 497 | 42 |
| Owner earnings, $M (operating cash + after-tax interest − capital spending − stock pay) | 622 | 590 | 878 | 450 |
| Owner earnings, % of revenue | 16.9 | 18.0 | 24.1 | 14.5 |

- **I value a two-year average.** Elections make even years much richer. Using 2026 alone would make the shares look far too cheap.
- **2026 is a record election year.** Gray expects $630M to $640M of political advertising and about $3.7B of revenue.
- **Ordinary advertising is flat.** It rose 1 % last quarter, and purchased stations supplied $24M of the $358M.
- **Pay-TV fees are shrinking underneath.** They rose 6 % last quarter to $366M. Without $37M from purchased stations they fell by about 5 %.
  Networks took $216M of the total.
- **Debt was $5.8B in September,** 5.7 times profit by the lenders' measure. Gray expects $450M of interest this year.
- **It has bought time.** In the autumn it moved about $2B of repayments to later years, including its credit line. Only $150M is left for 2028.
  It also plans to repay $175M to $200M this quarter.
- **Preferred stock ranks ahead of the shares:** $600M at face value, costing about $48M a year. It bought back $50M of it for $30M in June.
- **It is swapping stations.** On December 17 it began an exchange with Sinclair, three markets each way, with no cash paid.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year, on the two-year average | −4 % | −1 % | +1 % |
| Final owner-earnings margin before interest (17.5 % today) | 14 % | 17 % | 19 % |
| Exit multiple of owner earnings | 9 | 11.6 | 12 |
| Value per share in 2029 | $0 | $10.20 | $26.30 |
| **Return a year from $7.61** | **−100 %** | **+10.2 %** | **+51.2 %** |
| Highest price today that earns 10 % a year | $0 | $7.70 | $19.80 |

**The trend most likely to break the base case** is that pay-TV fees fall faster. Revenue then drops 3 % a year and the margin falls to 15.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Fees fall faster, exit multiple 10.6 | −100 % | $0 |
| Fees fall faster, exit multiple 11.6 | −100 % | $0 |
| Base business, exit multiple 10.6 | −13.9 % | $3.60 |

They are in `inputs-paytv.json`, written before either file was run. A value of zero is the model's floor. Real shares would keep some value while lenders wait.

- **Starting revenue** of $3,401M is the average of 2025 and the middle of the 2026 forecast.
- **Starting margin** is my estimate for the same two years, after capital spending, stock pay and normal tax.
- **Base multiple** is the company's own today, counting debt and preferred stock.
- **Debt and cash** are my estimates for the end of 2026: $5,640M and $160M, after this quarter's election money.
- **Interest** of $358M a year includes $48M of preferred dividends. I allow for part of the interest not being deductible in years without elections.
- **Shares** are 105M: October's 103.0M of both classes plus my allowance for unvested stock.

[AMC Global Media](../AMCX-2026-12-23/README.md) has a dossier from the same day with the same problem: falling pay-TV fees under heavy debt.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** pay-TV fees without purchases stop falling for two quarters and net debt drops below $5.2B
before the 2028 election.

**The base case is broken if** any of these happens:
- pay-TV fees without purchases fall by more than 6 % for two quarters;
- networks take a larger share when their contracts come up from mid-2027;
- Gray borrows more to buy stations;
- net debt is not falling in 2027, a year without big elections.

**Next review:** late February 2027, with fourth-quarter results and the first 2027 forecast.

## Limits

- One point of margin changes the 2029 value by about $4.20 a share, and one point of multiple by about $5.30. Small errors matter a great deal.
- I did not value its studio property in Atlanta separately.
- Purchased stations are in the 2026 figures for only part of the year, so the average slightly understates revenue.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked when the debt falls due on 2026-12-24. No input changed.

- **$350M falls due inside the forecast:** $150M of loans in December 2028 and $200M of notes in July 2029. Cash plus today's earnings would cover both ([FINDING-419](../../findings/FINDING-419-debt-due-inside-the-forecast.md)).
  I first wrote $739M and $350M, which was wrong: those are September's figures, before the October refinancing described above.

## Sources

SEC EDGAR, CIK 43196 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and forecast: 0001437749-26-035398; 10-Q: 0001437749-26-035462
- 10-K for 2025: 0001437749-26-005803; Sinclair exchange: 0001437749-26-040679
