# HNI (HNI): 2026-12-23

**View: watch; the Steelcase purchase is going well, and the price already expects that.** At $50.03 (close of 2026-12-23) the base case returns about 6 % a year for three years, less than the 8 % assumed for the index. If office demand stalls, the shares return between −22 % and −6 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

HNI makes office furniture and home fireplaces. On December 10, 2025 it bought Steelcase, a larger office furniture maker.

| Year | 2023 | 2024 | 2025 | 12 months to October 2026 |
|---|---|---|---|---|
| Revenue, $M | 2,434 | 2,526 | 2,839 | 5,301 |
| Operating profit, $M | 90 | 206 | 126 | 161 |
| Operating cash, $M | 268 | 227 | 276 | 241 |

- **The last column does not hold a full year of Steelcase**, and its profit carries purchase costs.
- **Demand is growing.** Office sales rose about 6 % last quarter without Steelcase, and office orders rose 6 %. Fireplace sales rose 5 %.
- **HNI's own office business is very profitable.** Its adjusted operating margin reached 16.2 %. Steelcase earned 9.0 %.
- **Savings are ahead of plan.** The company now expects at least $130M a year when complete, with $70M by the end of 2027.
- **It forecasts** adjusted earnings per share up 20 % to 25 % in 2026, and says 2027 growth will outweigh the loss of tariff refunds and tax benefits.
- **Reported cash is much weaker.** Nine-month operating cash fell to $163M from $199M, although sales more than doubled.
- **Debt is $1.35B** against $110M of cash.
- **It has started buying back shares again**, with a $50M purchase announced on December 14.
- **The shares have swung widely**, between $28.93 and $52.79 in a year.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +2.5 % | +4.5 % |
| Final owner-earnings margin (5.0 % today) | 3.2 % | 6.2 % | 7.3 % |
| Exit multiple of owner earnings | 7 | 12.5 | 14 |
| Value per share | $3 | $60 | $89 |
| **Return a year from $50.03** | **−59.4 %** | **+6.2 %** | **+21.2 %** |
| Highest price today that earns 10 % a year | $3 | $45 | $67 |

**The trend most likely to break the base case** is office demand. It stalls, rising costs eat half the savings, and Steelcase's business outside the US stays weak. Revenue is flat and the margin slips to 4.7 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Stalled offices, exit multiple 9 | −21.9 % | $18 |
| Stalled offices, exit multiple 12.5 | −9.6 % | $28 |
| Base business, exit multiple 9 | −6.3 % | $31 |

They are in `inputs-offices.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 45 % of companies with similar margins did as well as this base case over three years, and 43 % did as badly as the stress case.

- **Starting revenue** is $5,900M, my estimate for 2026 with a full year of Steelcase.
- **Starting margin** of 5.0 % is about $295M, and it is a judgement. Cash reported over the last 12 months, less capital spending and stock pay and before interest, gives about $150M. The company's adjusted earnings forecast gives about $370M, but leaves out merger costs and includes tariff refunds.
- **Base multiple** is 12.5, well below the company's own multiple of 17.2 today, because today's margin is held down by merger costs.
- **Other claims** of $150M cover merger costs and pensions.
- **Shares** are 73.5M, with an allowance for unvested awards. Buybacks are not modelled.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $40, or a full year of cash after capital spending and stock pay passes $300M.

**The base case is broken if** any of these happens:
- office orders fall for two quarters in a row;
- savings by the end of 2027 are below $70M;
- 2027 adjusted earnings per share do not grow;
- Steelcase's adjusted margin falls below 7 % for a full year.

**Next review:** fourth-quarter results in late February 2027.

## Limits

- One point of margin changes the value by about $13 a share, more than a quarter of the price. The starting margin is uncertain by more than that.
- The company does not say how large its tariff refunds were, so I could not remove them exactly.
- I first ran the files with a wrong price of $44.90. I corrected it to $50.03 and ran them again. No assumption changed.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

- Results for the quarter to 2026-10-03 and forecast: 0000048287-26-000145
- 10-Q (cash flow, debt, shares): 0000048287-26-000147
- Share purchase agreement: 0000048287-26-000152
