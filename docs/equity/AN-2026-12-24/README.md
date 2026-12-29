# AutoNation (AN): 2026-12-24

**View: wait for about $130 to $165; a car dealer that buys back its shares fast, at a fair price.** At $179.11 (2026-12-24) the base case returns about 7.4 % a year for three years, against an assumed 8 % for the index.
If car sales and loan commissions fall further, the loss is 7 % to 16 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

AutoNation sells and services new and used cars across the United States. Parts and service bring in half of its gross profit.

| | 2019 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 21,336 | 26,765 | 27,631 | 27,421 |
| Operating profit, $M | 824 | 1,306 | 1,240 | 1,262 |
| Net income, $M | 450 | 692 | 649 | 722 |
| Diluted shares, M | 91 | 41 | 38 | 33 (last quarter) |

- **Profit is falling, and buybacks hide it.** Without one-off items, profit fell 11 % in nine months. Profit per share still rose 1 %.
- **Reported profit flatters 2026.** It includes $54M of gains on stakes in other companies, before tax.
- **Buybacks are very large.** It has spent about $7.1 billion since the start of 2020. The whole company is worth $5.8 billion today.
- **Debt has grown to pay for them:** $4.4 billion without the loans on cars in stock, up from $2.1 billion at the end of 2019.
- **Service is the steady part.** Its gross profit rose 3 % last quarter, or 1 % in dealerships open in both years. Profit from selling cars fell 8 %.
- **Its own loan arm is growing fast.** Car loans rose to $2.9 billion from $2.2 billion in nine months. It earned $36M, and 2.5 % of the loans are more than 30 days late. The debt behind them is separate and cannot be claimed from the parent.

## Have car profits finished falling?

| New cars | AutoNation 2019 | AutoNation last quarter | Asbury late 2019 | Asbury last quarter |
|---|---|---|---|---|
| Gross profit per car | $1,783 | $2,176 | $1,619 | $2,949 |
| Gross profit as a share of the price | 4.5 % | 4.2 % | 4.3 % | 5.6 % |

- **On new cars, mostly yes.** Each car earns 22 % more than in 2019, but new-car prices rose about 23 % nationally. Its share of the price is already below 2019.
- **On loans and warranties, not clearly.** AutoNation earns about $2,700 a car from them, against about $1,940 in 2019. That is the larger risk.
- **Car sales are flat.** Americans bought cars and light trucks at a yearly rate of 15.7 million in November, against 15.8 million a year before.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −1 % | +1.5 % | +3 % |
| Final margin after tax, before interest (3.0 % today) | 2.0 % | 2.8 % | 3.2 % |
| Exit multiple of that profit | 11 | 12 | 13 |
| Claims, $M | 0 | 100 | 200 |
| Value per share | $91 | $222 | $316 |
| **Return a year from $179.11** | **−20.2 %** | **+7.4 %** | **+20.8 %** |
| Highest price today that earns 10 % a year | $69 | $167 | $237 |

**The trend most likely to break the base case** is a further fall in car sales and in commissions on loans and warranties:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Car profits fall further, exit multiple 10 | −16.2 % | $79 |
| Car profits fall further, exit multiple 12 | −7.0 % | $108 |
| Base business, exit multiple 10 | −1.3 % | $129 |

They are in `inputs-carprofit.json`, written before either file was run.

- **Profit** starts from operating profit without one-off items. I take off interest on cars in stock, 25 % tax, and spending on property above depreciation.
- **Base margin** of 2.8 % is last quarter's rate. The same measure was about 2.0 % in 2019, which is the bear case.
- **Exit multiple:** 12 before interest equals about 8 times net income, as now. The shares ended the last three years at 7 to 12 times.
- **Operating cash is not used.** Lending to car buyers counts as cash spent, so `margins.json` shows almost nothing for 2025.
- **Shares** are 32.3M, counting October's buybacks and staff awards. **Claims** are for the loan arm.

## Compared with Asbury

| | AutoNation | [Asbury](../ABG-2026-12-24/README.md) |
|---|---|---|
| Change in operating profit, last quarter | −7 % without one-offs | −15 % as reported |
| Change in service gross profit, same dealerships | +1 % | −2 % |
| New-car profit against 2019, share of price | slightly below | well above |
| Debt ÷ market value | 0.8 | 0.9 |
| Base return a year | +7.4 % | +2.6 % |

## What would change the view

**It becomes attractive if** the price is near $130, where even a multiple of 10 earns 10 %. It also does if two quarters show operating profit rising.

**The base case is broken if** any of these happens:
- loan and warranty commissions fall below $2,400 a car;
- service gross profit falls from a year before;
- debt passes 3.5 times yearly earnings, near its lenders' limit of 3.75.

**Next review:** February 2027, with full-year results.

## Limits

- The 2019 comparison is one year. AutoNation's results release does not split profit per car by type, so its mix could matter.
- Heavy debt makes the result very sensitive. A margin 0.2 points lower takes about $20 off the base value.

## Sources

SEC EDGAR, CIK 350698 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001628280-26-068426; 10-Q: 0001628280-26-068579
- Results for 2025: 0001628280-26-005934; for 2019: 0000350698-20-000039
- FRED: light vehicle sales (ALTSALES), new-car prices (CUSR0000SETA01). Share prices: Yahoo closes
