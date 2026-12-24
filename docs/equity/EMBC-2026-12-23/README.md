# Embecta (EMBC): 2026-12-23

**View: avoid at this price; large debt on a shrinking product.** At $7.46 (close of 2026-12-23) the base case returns about 3 % a year for three years, against an assumed 8 % for the index. If US sales keep falling as they did in 2026, the shares lose at least 29 % a year and may be worth nothing.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Embecta makes pen needles and syringes for injecting insulin. It was part of Becton Dickinson until 2022. Its year ends in September.

| Year to September | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|
| Revenue, $M | 1,123 | 1,080 | 1,053 |
| Operating profit, $M | 167 | 242 | 238 |
| Operating cash − capital spending, $M | 20 | 182 | 113 |

- **Its main product is shrinking.** Pen needle sales fell 9 % to $711M in the year. US sales fell 14 %.
- **It owes $1,432M** and has $188M of cash. All the shares are worth about $440M, so small changes in the business move them a lot.
- **It bought Owen Mumford**, a maker of injection devices, in May with $180M of new debt. Of its $310M bank line, $100M ends in March 2027 and the rest in December 2028. It owes $637M on a loan due in March 2029 and $700M of notes due in February 2030.
- **The forecast for 2027** is revenue of $1,070M to $1,090M, helped by a full year of Owen Mumford. Without it and currency, press reports of the results call say sales fall 2 % to 4 %. The adjusted margin falls to about 22 %.
- **Weight-loss drugs help and hurt.** Their makers buy needles for some of them. But weekly drugs and pills also replace daily insulin.
- **Its accounting controls have a material weakness**, the company says.
- **The shares have moved** between $2.77 and $13.44 this year.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −8 % | −1.5 % | +2 % |
| Final owner-earnings margin (16 % today) | 12 % | 16 % | 18 % |
| Exit multiple of owner earnings | 6 | 9 | 11 |
| Value per share | $0 | $8 | $23 |
| **Return a year from $7.46** | **−100 %** | **+3.2 %** | **+45.0 %** |
| Highest price today that earns 10 % a year | $0 | $6 | $17 |

**The trend most likely to break the base case** is US needle sales. Volumes and prices keep falling as they did in 2026. Revenue falls 5 % a year and the margin slips to 14.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| US sales keep falling, exit multiple 7 | −100 % | $0 |
| US sales keep falling, exit multiple 9 | −31.0 % | $2 |
| Base business, exit multiple 7 | −29.3 % | $2 |

They are in `inputs-needles.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 55 % of companies with similar margins did as well as this base case over three years, and 33 % did as badly as the stress case. For the base case: sales outside the US grew 11 % in the year, some of it bought. Against it: sales have fallen for two years, and most of those companies did not owe eight times their yearly owner earnings.

- **Starting revenue** is $1,080M, the middle of the forecast, because it includes a full year of Owen Mumford.
- **Starting margin** of 16 % is about $173M: the $113M in the table, less $21M of stock pay, plus about $69M of interest after tax and about $12M because the purchase costs of the year will not repeat.
- **Base multiple** is 9, below the company's own multiple of 10.0 today, because the main product is shrinking.
- **Other claims** of $51M are finance leases and later payments for Owen Mumford.
- **Shares** are 59.5M, including 4.0M unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** US sales stop falling for a full year and debt drops below $1.2B.

**The base case is broken if** any of these happens:
- sales without purchases and currency fall more than 4 % in 2027;
- the adjusted margin drops below 21 %;
- it repays less than $75M of debt in 2027;
- it cannot replace the 2029 loan at a similar cost by early 2028.

**Next review:** results for the December quarter in early February 2027.

## Limits

- **Debt magnifies every error.** One point of margin changes the value by about $2 a share, more than a quarter of the price.
- My first run left out $20M of later payments for Owen Mumford. I added them and ran the files again. The base return fell from 4.6 % to 3.2 %. No other assumption changed.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

- Results for the year to 2026-09-30 and forecast: 0001872789-26-000037
- 10-K (sales by product, debt, shares): 0001872789-26-000041
- Results call summary: [MarketBeat](https://www.marketbeat.com/instant-alerts/transcript-embecta-q4-earnings-call-highlights-2026-11-24/)
