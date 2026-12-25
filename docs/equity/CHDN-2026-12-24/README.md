# Churchill Downs (CHDN): 2026-12-24

**View: wait for about $69 to $88; a rare asset, fully priced and with a lot of debt.** At $96.15 (2026-12-24) the base case returns about 6.9 % a year for three years, against an assumed 8 % for the index.
Selling its casinos does not lift that by itself. If gamblers spend less, the loss is 12 % to 21 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Churchill Downs owns the racetrack that hosts the Kentucky Derby. Most of its profit comes from halls in Kentucky and Virginia with betting machines based on past horse races. It also owns casinos and the largest website for betting on horses.

| $M | 2022 | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|---|
| Revenue | 1,810 | 2,462 | 2,734 | 2,926 | 3,005 |
| Operating profit | 322 | 564 | 709 | 684 | 767 |
| Net income | 439 | 417 | 427 | 383 | 455 |

- **Growth has slowed.** Revenue rose 2 % last quarter, and cash profit rose 1 %.
- **Kentucky is strong and Virginia is not.** Profit from the Kentucky halls rose 10 % last quarter. In central Virginia it fell $10M, because a rival casino opened in January and a new tax began in July.
- **Demand for the 2027 Derby is ahead of last year.** New seats should open for the 2028 race.
- **Debt is $4.7B,** about 3.8 times yearly cash profit.
- **A new casino in New Hampshire** should open in mid-2027.

## Does selling the casinos help?

- **On 23 December it agreed to sell two casinos for $940M in cash,** in New York and Indiana. Analysts put that at about 8.6 times their yearly cash profit. The deals should close in 2027.
- **It wants to sell seven more.** I estimate that all nine would bring about $2.3B, or $2.0B after tax. The company gives neither figure.
- **The price is close to what the whole company trades at,** about 9.2 times. After tax, the sale gives up slightly more value than it brings in.
- **It helps only if the smaller company earns a higher multiple.** That is possible, because the Derby is unique and debt would fall below 3 times cash profit.

| All nine casinos sold | Return a year | Price that earns 10 % |
|---|---|---|
| Exit multiple 11 | −4.8 % | $62 |
| Exit multiple 13 | +2.1 % | $77 |
| Exit multiple 15 | +8.2 % | $92 |

These are in `inputs-sale.json`. They assume every sale happens at once, which is kinder than what will happen. I wrote them before running the main cases. The tool then refused a negative amount, so I moved the $2.0B from one line to another and cut interest to match.

## Three cases to late 2029, with no sale

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | 0 % | +4 % | +6 % |
| Owner earnings margin (25.7 % today) | 23 % | 26 % | 27.5 % |
| Price ÷ owner earnings at the end | 11 | 13 | 15 |
| Value per share | $58 | $118 | $167 |
| **Return a year from $96.15** | **−15.4 %** | **+6.9 %** | **+20.3 %** |
| Highest price today that earns 10 % a year | $44 | $88 | $126 |

**The trend most likely to break the base case** is gamblers spending less:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Gamblers spend less, exit multiple 11 | −20.7 % | $36 |
| Gamblers spend less, exit multiple 13 | −11.6 % | $50 |
| Base business, exit multiple 11 | −1.4 % | $69 |

They are in `inputs-spend.json`, written before either file was run.

- **Today's 25.7 %** is operating cash plus interest, less maintenance spending and stock pay. I also take off about $90M, because it pays less tax now than it will later.
- **I set aside $450M** in the base case for new buildings, including the Derby seats and New Hampshire. The company plans $200M to $250M for 2027 alone.
- **The multiple of 13** is above Boyd's 11, because of the Derby.
- **Shares** are 69.2M, after October's buybacks and including staff awards. Debt includes the $76M those buybacks cost.

## Compared with Boyd Gaming

[Boyd](../BYD-2026-12-24/README.md) has the full table. The base returns are almost equal. Boyd costs 11 times net income with modest debt, and Churchill Downs 15 times with a lot of it.

## What would change the view

**It becomes attractive if** either of these happens:
- the price is near $69, where even a multiple of 11 earns 10 %;
- the other seven casinos sell for more than 9 times cash profit, and the price is still below $90.

**The base case is broken if** any of these happens:
- profit from the Virginia halls falls for a full year;
- Derby week earns less in 2027 than in 2026;
- the casino sales fail and debt stays above 3.8 times cash profit.

**Next review:** late February 2027, with full-year results, or sooner if more casinos are sold.

## Limits

- The proceeds, the tax on them and the profit lost are my estimates.
- The betting machines depend on state laws in Kentucky and Virginia. A change in those laws could do great harm, and I have not sized it.
- About $140M a year of net income comes from casinos it owns only in part. I count the cash they pay out, not their debt.

## Sources

SEC EDGAR, CIK 20212 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0000020212-26-000082; 10-Q: 0000020212-26-000084; 10-K for 2025: 0000020212-26-000025
- Plan to sell nine casinos: 0000020212-26-000056; sale of two: 0000020212-26-000093; loan change: 0001193125-26-505224
- Results call, 2026-10-29 (transcript, stockanalysis.com)
- Sale multiple: trade press reports of 2026-12-23. Share prices: Yahoo closes
