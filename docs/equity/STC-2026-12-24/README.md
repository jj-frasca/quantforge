# Stewart (STC): 2026-12-24

**View: avoid at this price; look again near $30.** At $46.47 (2026-12-24) the base case returns about 3.2 % a year for three years, against an assumed 8 % for the index.
If home sales stay near today's low and commercial deals weaken too, the loss is 24 % to 33 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Stewart is a smaller title insurer. It also sells credit reports, home valuations and upkeep of empty homes to mortgage lenders.

| | 2019 | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|---|
| Revenue, $M | 1,878 | 2,212 | 2,490 | 2,922 | 3,372 |
| Net income, $M | 79 | 30 | 73 | 116 | 121 |
| Adjusted net income, $M | 65 | 67 | 94 | 140 | 156 |
| Spending on property and software, $M | 17 | 38 | 41 | 73 | 90 |

- **Growth was bought.** It paid $370M in 2025, mostly for a firm that inspects and looks after homes for lenders. It spent $134M more on purchases in nine months of 2026.
- **Profit is already falling.** Last quarter's revenue rose 13 %, but adjusted net income fell 12 %.
- **Adjusted profit is not cash.** Spending on property and software is about $60M a year above depreciation. That takes away over a third of adjusted profit.
- **Little cash is free.** The parent held $42M in September, down from $150M in December. The insurance company paid it no dividend in nine months.
- **Dividends cost about $67M a year.** Operating cash less spending on property was $40M in nine months, and dividends were $50M.
- **Debt is $655M:** $447M of notes at 3.6 % and $208M drawn from its bank line.

## Home sales are at a low

- Existing homes sold at a yearly rate of 3.49 million in November, against 4.09 million a year before. That is the lowest since July 2010.
- Its chief executive said in October that the headwinds should last into next year.
- First American, its larger rival, saw home purchase orders fall 18 % and commercial orders fall 12 % in November. Stewart has not given figures for those months.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −1 % | +3.5 % | +6 % |
| Final margin after tax, before interest (3.5 % today) | 2.5 % | 4.3 % | 5.7 % |
| Exit multiple of that profit | 10 | 12 | 13 |
| Purchases of agencies, $M | 100 | 100 | 150 |
| Value per share | $10 | $51 | $87 |
| **Return a year from $46.47** | **−39.6 %** | **+3.2 %** | **+23.5 %** |
| Highest price today that earns 10 % a year | $8 | $38 | $66 |

**The trend most likely to break the base case** is orders staying low, for homes and commercial property together:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Orders stay low, exit multiple 10 | −32.7 % | $11 |
| Orders stay low, exit multiple 12 | −24.3 % | $15 |
| Base business, exit multiple 10 | −4.3 % | $31 |

They are in `inputs-orders.json`, written before either file was run.

- **Profit** is adjusted net income plus interest, less spending on property and software above depreciation.
- **Base margin** of 4.3 % is better than today's. It assumes that spending moves closer to depreciation.
- **Exit multiple** of 12 is above First American's 10, because Stewart's margin has more room to recover.
- **Shares** are 31.0M, including staff awards. **Cash** counts only what the parent holds.

## Compared with First American

| | Stewart | [First American](../FAF-2026-12-24/README.md) |
|---|---|---|
| Price ÷ adjusted net income, last 12 months | 9.2 | 8.4 |
| Price ÷ the same, less spending above depreciation | about 15 | about 8 |
| Title margin before tax, last quarter | 6.7 % | 12.4 % |
| Notes and bank loans ÷ market value | 0.45 | 0.25 |
| Base return a year | +3.2 % | +13.1 % |

At 0.85 times book value Stewart looks cheap, but $1.4 billion of its $1.7 billion of book value is goodwill from purchases.

## What would change the view

**It becomes attractive if** the price is near $30, where even a multiple of 10 earns 10 %. It also does if spending on software falls back to depreciation while revenue holds.

**It gets worse if** any of these happens:
- it borrows more, or sells shares, to pay for another purchase;
- the adjusted margin before tax falls below 5 % for a full year;
- the insurance company again sends no cash to the parent in 2027.

**Next review:** February 2027, with full-year results.

## Limits

- Debt and thin margins make the result very sensitive. A margin 0.5 points lower takes about $7 off the base value.
- Some of the software spending may end when current projects do. The filings do not say when.
- Depreciation of property alone is my estimate: total depreciation less the write-down of purchased assets.

## Sources

SEC EDGAR, CIK 94344 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001104659-26-117852; 10-Q: 0000094344-26-000022; 10-K: 0000094344-26-000007
- Results for 2025: 0001104659-26-010325; 2024: 0001104659-25-009681; 2023: 0001104659-24-011641; 2019: 0001564590-20-003539
- First American at the KBW title insurance day, 2026-12-03 (transcript, stockanalysis.com)
- FRED: existing home sales (EXHOSLUSM495S). Share prices: Yahoo closes

## Second check

**Interest rates are still rising.** I should have checked this before the first version. The Federal Reserve raised its rate on 9 December to between 4 % and 4.25 %, the second rise since September. Its own projection is 4.6 % for the end of 2027.

Stewart gains less from higher rates than First American, because it holds less money. The $208M drawn from its bank line also costs more as rates rise. This makes the "orders stay low" cases more likely, and supports staying away at this price.

Sources: Federal Reserve statement of 2026-12-09; FRED (DFEDTARU). No input changed.
