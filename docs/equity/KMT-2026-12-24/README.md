# Kennametal (KMT): 2026-12-24

**View: avoid; the shares are a bet on the price of tungsten.** At $25.33 (2026-12-24) the price is only about five times this year's forecast earnings. Most of those earnings are a one-time gain on old stock.
Without that gain, the base case returns about +9.5 % a year, against an assumed 8 % for the index. If China sells tungsten freely again, shareholders could lose most of their money.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Kennametal makes cutting tools for factories, and wear parts for mining, oil and defence. Tungsten is its main material.

| $M, years to June | 2024 | 2025 | 2026 | Q1 2027 (to September) |
|---|---|---|---|---|
| Revenue | 2,047 | 1,967 | 2,357 | 768 |
| Operating profit | 170 | 143 | 473 | 379 |
| Net income | 109 | 93 | 350 | 272 |
| Cash from operations − capital spending | 170 | 119 | −81 | −212 |

- **Tungsten outside China costs about eight times what it did in 2024.** China limits exports. Kennametal raised its prices at once, but was still using stock bought cheaply.
- **That gap made the profit.** It added $3.14 a share last quarter, out of $3.48. The company expects another $1 this quarter, then losses from the same effect in the spring.
- **The profit has not arrived as cash.** It went into stock, now $1.6B, and advance payments to suppliers. The company expects free cash this year of only about 20 % of adjusted earnings.
- **It borrowed $500M last quarter.** Debt is $1,134M against $273M of cash. Buybacks are paused.
- **Its finance chief puts the underlying profit at about $350M a year** before interest, tax and depreciation. That is about 10 % of sales.
- **Its goal is 16 % to 19 %** after this year, if tungsten stays where it is.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Change in revenue a year | −8 % | +3 % | +5 % |
| Owner earnings margin (5 % today) | 4 % | 7 % | 9.5 % |
| Pensions, partners and supplier finance, $M | 287 | 237 | 237 |
| Price ÷ owner earnings at the end | 9 | 12 | 14 |
| Value per share | $1 | $33 | $63 |
| **Return a year from $25.33** | **−66 %** | **+9.5 %** | **+35.5 %** |
| Highest price today that earns 10 % a year | $1 | $25 | $47 |

**The trend most likely to break the base case** is China. Tungsten costs about a third as much there as in the West. If exports open up, Western prices fall. Revenue falls 13 % a year and the margin falls to 3.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| China sells freely again, exit multiple 9 | −100 % | $0 |
| China sells freely again, exit multiple 12 | −70 % | $1 |
| Base business, exit multiple 9 | −2.8 % | $18 |

They are in `inputs-china.json`. I corrected both files once after the first run: they had left out $137M owed to partners and through supplier finance. That lowered the base case from +11.4 %.

- **Why the loss is so large.** When tungsten falls, old stock loses its value but the debt that paid for it stays.
- **That case may be too harsh.** In ordinary years before 2026, the margin was about 6 % to 8 %. With 6.5 % and a multiple of 12, I work out about $13 a share, a loss of 20 % a year.
- **It leaves out some cash.** Customers' unpaid bills would shrink too, which could return perhaps $2 a share.
- **It also leaves out this year's last timing gains.** I estimate about $170M, or $2 a share, by next June.

## Compared with other factory suppliers

[Timken](../TKR-2026-12-24/README.md) has the table. **Kennametal looks far cheaper, but the range of results is far wider.** The low price ÷ earnings ratio is a trap here.

## What would change the view

**It becomes attractive if** the price is near $13, which even the milder tungsten fall would support. It also does if free cash turns clearly positive while tungsten holds, and debt falls below $800M.

**The base case is broken if** any of these happens:
- the Western tungsten price falls below $1,800 per unit (it is near $2,700);
- free cash is negative in the quarter to March;
- the June quarter's margin before interest, tax and depreciation is below 10 %.

**Next review:** early February 2027, with results to December.

## Limits

- Tungsten price reports disagree with each other, and the Chinese figure depends on the exchange rate used.
- `margins.json` shows a five-year average of 0.7 %. Cash spent on dear stock distorts 2026. The 2022 figure is also unusually low.
- I did not find how much of the stock is sold already at fixed prices.

## Second check

I checked the net income line against the annual reports on 2026-12-25. No input or case changed.

- **The 2026 figure should be $342M, not $350M.** The $350M includes the share that belongs to outside partners. The other years in the row leave that share out.
- The mistake came from the proxy statement, which files the larger figure under the same name. The tool that reads SEC data now prefers annual reports.

## Sources

The 10-Q to September 2026, the 10-K for the year to June 2026, and the results release and call of November 4. Tungsten prices in China and the West are from trade news reports of November and December 2026.
