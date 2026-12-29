# 8x8 (EGHT): 2026-12-23

**View: avoid for now; its best revenue is shrinking and it has a lot of debt.** At $1.88 (close of 2026-12-23) the base case returns about 8 % a year for three years, the same as I assume for the index.
If subscriptions keep falling, shareholders lose between 18 % a year and everything.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

8x8 sells phone, video and call-center software by subscription. It also charges companies, mostly in Asia, for each message or call they send through its network.

| Year to March | 2024 | 2025 | 2026 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 728.7 | 715.1 | 735.8 | 752.5 |
| Operating profit, $M | −27.6 | 15.2 | 18.9 | 24.3 |
| Owner earnings after interest, $M (operating cash − equipment − software built in-house − stock pay) | 0 | 10 | 19 | 36 |

- **Growth comes from the less profitable side.** Usage revenue rose 51 % last quarter, to $52M. Subscription revenue fell 6 %, to $135M, as customers left or cut back.
- **So gross profit is falling.** Revenue rose 4 % but the gross margin dropped from 65 % to 60 %.
- **Cost cuts have carried profit.** Stock pay fell from $62M to $17M a year. That cannot be repeated.
- **It expects less cash.** Its forecast of $49M to $54M of operating cash for the year to March 2027 is below the last twelve months ($65M).
- **New debt is expensive.** On December 14 it took a $100M loan at the market rate plus 6.25 %, about 10 % today. It can borrow $200M more on the same terms to repay its 4 % convertible notes, which fall
  due in 2028.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +1 % | +4 % |
| Final owner-earnings margin (5 % today) | 2 % | 5 % | 8 % |
| Exit multiple of owner earnings | 6 | 13.3 | 14 |
| Value per share | $0 | $2.37 | $5.57 |
| **Return a year from $1.88** | **total loss** | **+8.1 %** | **+43.6 %** |
| Highest price today that earns 10 % a year | none | $1.78 | $4.18 |

**The trend most likely to break the base case** is that subscriptions keep falling 6 % a year while usage growth slows. Sales slip 1 % a year and the margin drops to 3 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Subscriptions keep falling, exit multiple 8 | total loss | none |
| Subscriptions keep falling, exit multiple 13.3 | −28.5 % | $0.52 |
| Base business, exit multiple 8 | −18.1 % | $0.78 |

They are in `inputs-subscriptions.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 54 % of companies with similar margins did as well as this base case over three years, and 31 % did as
badly as the stress case. The business result is ordinary. The debt is what turns a poor result into a large loss.

- **Starting margin** of 5 % is about $38M. It is the middle of the cash forecast plus interest, less capital spending, stock pay and a fuller tax charge. Past losses shelter most tax today.
- **Cash and debt** are September's, after the October repayment and the December loan.
- **Interest** of $18M a year after tax allows for the 4 % notes being replaced by the dearer loan.
- **Base multiple** is the company's own today, after debt.
- **Shares** are 153M: 145.9M in October plus an allowance for awards. The convertible notes would add shares only at a price far above today's.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** subscription revenue stops falling for two quarters while gross profit in dollars grows.

**The base case is broken if** any of these happens:
- the gross margin falls below 57 %;
- subscription revenue falls faster than 7 % a year;
- operating cash for the year to March 2027 comes in below $49M;
- it cannot draw the $200M loan, which has a limit on debt against profit.

**Next review:** third-quarter results in early February 2027.

## Limits

- One point of margin changes the value by about $0.78 a share, a third of the base value.
- Criminals copied some customer contact and contract data in June through a supplier's software. The company expects no material cost, and I count none.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1023731 (`facts.json` holds annual figures with accession numbers; software spending is read from the cash flow statements):
- Results and forecast for the quarter to 2026-09-30: 0001023731-26-000166; 10-Q (subscription and usage revenue, debt): 0001023731-26-000170
- New loan: 0001023731-26-000190; data theft: 0001023731-26-000084; 10-K for the year to March 2026: 0001023731-26-000041
