# Timken (TKR): 2026-12-24

**View: improving, but the price already counts on it; wait for about $67 to $93.** At $110.19 (2026-12-24) the base case returns about +3.8 % a year for three years, against an assumed 8 % for the index.
If factories cut orders, the loss is 23 % to 33 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Timken makes bearings, and drives, gears and lubrication systems for machines.

| $M | 2024 | 2025 | Jan–Sep 2025 | Jan–Sep 2026 |
|---|---|---|---|---|
| Revenue | 4,573 | 4,582 | 3,471 | 3,704 |
| Operating profit | 611 | 541 | 431 | 419 |
| Net income for shareholders | 353 | 288 | 226 | 221 |
| Cash from operations − capital spending | 306 | 406 | 265 | 302 |

- **Profit is rising again.** It expects adjusted earnings of $6.35 to $6.50 a share for 2026, up from $5.33. Tariff refunds gave $0.13 of that.
- **The adjusted figure leaves out a lot.** By normal accounting rules it expects $4.05 to $4.20. The gap is mostly the cost of past purchases and the loss on its belts business.
- **It sold the belts business to [Gates](../GTES-2026-12-23/README.md)** in September. It had $105M of sales in 2025, at low margins.
- **Its 2028 goals are large**: sales of $5.0B to $5.2B, and earnings of about $8.50 a share. Profit before interest, tax and depreciation would be 21 % to 23 % of sales, from 17.4 % in 2025.
- **The leaders are new.** The chief executive joined in 2025, and the chief operating officer in September 2026.
- **Debt** is $1,935M against $410M of cash. About $523M falls due in the second year from now.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | 0 % | +4.5 % | +6 % |
| Owner earnings margin (9.9 % today) | 8.5 % | 11 % | 13 % |
| Pensions and other claims, $M | 220 | 180 | 170 |
| Price ÷ owner earnings at the end | 11 | 15 | 17 |
| Value per share | $53 | $123 | $178 |
| **Return a year from $110.19** | **−21.6 %** | **+3.8 %** | **+17.4 %** |
| Highest price today that earns 10 % a year | $40 | $93 | $134 |

**The trend most likely to break the base case** is an ordinary factory slump. Revenue falls 4 % a year and the margin falls to 7 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Factory slump, exit multiple 11 | −33.1 % | $25 |
| Factory slump, exit multiple 15 | −23.3 % | $37 |
| Base business, exit multiple 11 | −6.7 % | $67 |

They are in `inputs-slump.json`, written before either file was run.

- **Today's 9.9 %** is about $466M. It is cash over the last 12 months, less capital spending, share pay and partners' profit, plus interest after tax.
- **That is a good year, not a normal one.** On the margin check's own measure, the five-year average is 6.4 % and the best recent year was 12.3 %, in 2020 (`margins.json`).
- **Meeting every 2028 goal returns about 17 % a year.** Missing most of them returns less than the index.

## Compared with other factory suppliers

| | Timken | [Kennametal](../KMT-2026-12-24/README.md) | [Gates](../GTES-2026-12-23/README.md) | [Kadant](../KAI-2026-12-23/README.md) |
|---|---|---|---|---|
| Main products | bearings, drives | cutting tools | belts, hoses | paper mill machines, parts |
| Price | $110.19 | $25.33 | $23.15 | $274.96 |
| Base case return | +3.8 % | +9.5 % | +8.5 % | +8.8 % |
| Loss if the main trend goes wrong | −33 % to −23 % | −100 % to −70 % | −11 % to +0.3 % | −9 % to 0 % |

**Gates and Kadant are better choices than either.** Their base cases return more than Timken's, and they lose far less when things go wrong. The stress tests differ, so compare them loosely.

## What would change the view

**It becomes attractive if** the price is near $67, where even a multiple of 11 earns 10 %. It also does near $93 if the 2027 forecast shows a margin of 20 % before interest, tax and depreciation.

**The base case is broken if** any of these happens:
- sales without purchases fall in any quarter of 2027;
- the 2027 forecast is below $7.00 a share;
- it makes a purchase above $500M.

**Next review:** early February 2027, with full-year results and the 2027 forecast.

## Limits

- The margin check shows impossible figures for 2012 and 2013. The feed has only a part of sales for those years, so ignore them.
- The slump case is milder on sales than 2009 was, but it lasts all three years.

## Sources

The 10-Q to September 2026, the 10-K for 2025, and the results release and call of November 4. The 2028 goals are from the company's investor day release of May 20, 2026.
