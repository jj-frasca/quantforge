# Etsy (ETSY): 2026-12-23

**View: closer look; the site is growing again and the price is not high, but a seller revolt over AI is new.** At $74.41 (last trade of 2026-12-23) the base case returns about 13 % a year for three years, against an assumed 8 % for the index. It needs growth to continue at a slower pace than now. If
the site shrinks again, the shares return between −11 % and +1 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Etsy runs an online market for handmade and unusual goods. It takes about 26 % of each sale in fees and seller advertising. It sold its instrument site Reverb in June 2025 and its clothing site Depop, for $1.4B, in July 2026.

| Etsy site only, nine months to September | 2025 | 2026 | Change |
|---|---|---|---|
| Goods sold on the site, $M | 7,168 | 7,690 | +7.3 % |
| Revenue, $M | 1,822 | 1,992 | +9.3 % |
| Adjusted profit before interest, tax and depreciation, $M | 522 | 590 | +13.1 % |

- **Growth is back and speeding up.** Goods sold fell 4 % in 2025, then rose 8.8 % in the last quarter. The company expects 5 % to 7 % in the holiday quarter, against a harder comparison.
- **The number of buyers rose** for the first time in two years, by 1 %, to about 88 million.
- **Etsy cut 12 % of its staff in August 2026**, about 220 people, at a cost of $34M.
- **Most cash goes to buying shares.** It spent $789M in nine months, and the count fell from 97 million to 86 million by late October. A further $2B is approved.
- **Stock pay is large:** $150M in nine months, about 8 % of revenue. It is treated as a cost here.
- **Almost no tax was paid this year:** $1M in nine months. A normal rate is charged here.
- **Debt is cheap but comes due.** After repaying $649M in October, it owes $650M in September 2027 and $1B in June 2028, both at 0.25 % or less, and $700M in 2030. Cash and investments were about $1.7B after the repayment and October's share purchases.

**Sellers are protesting.** New terms let Etsy use listings and photos to train AI. Some sellers have closed their shops, and Etsy has promised to reword the terms. The shares fell about 8 % on December 10. The finance chief leaves in March 2027.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +4 % | +8 % |
| Final owner-earnings margin (16.5 % today) | 14 % | 17.5 % | 20 % |
| Exit multiple of owner earnings | 10 | 16 | 19 |
| Value per share | $44 | $107 | $162 |
| **Return a year from $74.41** | **−15.9 %** | **+13.0 %** | **+29.6 %** |
| Highest price today that earns 10 % a year | $33 | $81 | $122 |

**The trend most likely to break the base case** is goods sold on the site. Sellers leave over the AI terms and copied goods, and shoppers follow. Revenue falls 2 % a year and the margin drops to 14.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Site shrinks, exit multiple 11 | −11.3 % | $39 |
| Site shrinks, exit multiple 16 | −0.5 % | $55 |
| Base business, exit multiple 11 | +0.9 % | $57 |

They are in `inputs-sellers.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 38 % of companies with similar margins did as well as this base case over three years, and 36 % did as badly as the stress case. So the base case is on the demanding side. For it: revenue is growing 9 % to 11 %, more than
twice what the base case needs. Against it: goods sold fell in 2024 and 2025, and one good year may be a rebound.

- **Starting margin** of 16.5 % is about $465M: adjusted profit of $840M, less $220M of stock pay and its taxes, $35M of spending on software and equipment, and tax at 21 %.
- **Yearly revenue for the site alone is an estimate.** Etsy has not published the fourth quarter of 2025 without Depop. I took Depop's share out using its goods sold, which gives $2,820M.
- **Base multiple** is 16, the company's own multiple today.
- **Shares** are 90M: 86.2M in October plus an allowance for 6.8M unvested awards.
- **The 2030 debt turns into 8M shares** above $85.79. The base and bull values ignore this. It would take about $2 off the base value and $6 off the bull value.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $57, or goods sold grow at least 5 % in the first half of 2027 with active sellers still rising.

**The base case is broken if** any of these happens:
- goods sold grow less than 3 % in any quarter;
- active sellers fall from the quarter before;
- the adjusted margin falls below 28 %;
- marketing rises above 32 % of revenue for a full year.

**Next review:** fourth-quarter results in February 2027.

## Limits

- Yearly cash figures in `facts.json` include Depop, and Reverb until its sale, so they do not match the table.
- The share-count fall is not in the return: spare cash is added at the end instead.
- The seller protest and the December 10 fall come from news reports ([Unusual Whales](https://unusualwhales.com/news/why-is-etsy-stock-down-on-pace-for-biggest-drop-since-february-2026-12-10)), not filings.
- I reworded two reasons in the input files after a first run, because the filings show falling sales only for 2024 and 2025. No number changed.
- Growth, margins and multiples are my judgement. The price is a Yahoo last trade.

## Sources

- Results for the quarter to 2026-09-30 and forecast: 0001370637-26-000090
- 10-Q (debt, cash flow, shares, job cuts): 0001370637-26-000092
- Sale of Depop: 0001370637-26-000071
- 10-K for 2025: 0001370637-26-000019
