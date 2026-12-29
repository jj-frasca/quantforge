# Vipshop (VIPS): 2026-12-24

**View: worth a closer look; very cheap, but it is shrinking and turning less of its profit into cash.** At $11.80 (2026-12-24) the base case returns about +10.0 % a year for three years, against an assumed 8 % for the index.
If shoppers leave for rivals, the loss is about 20 % to 23 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Vipshop sells brand-name clothes at a discount in China, mostly through its phone app. It also runs 23 outlet malls called Shan Shan. The table is in millions of yuan. One dollar was 6.70 yuan at the end of September.

| Yuan, millions | 2023 | 2024 | 2025 | Nine months to September 2026 |
|---|---|---|---|---|
| Revenue | 112,856 | 108,421 | 105,920 | 71,723 |
| Operating profit | 9,104 | 9,173 | 8,136 | 5,327 |
| Net profit | 8,117 | 7,740 | 7,243 | 7,566 |
| Operating cash | 14,415 | 9,129 | 7,454 | not given for nine months |

- **Sales shrink a little each year, and the end of 2026 looks worse.** Revenue fell 4 % last quarter. The company expects a fall of 5 % to 10 % this quarter. Active customers fell from 40.1M to 38.3M in a year.
- **Operating profit is holding up.** It was 5.3 billion yuan in nine months, slightly more than a year earlier.
- **Net profit this year is flattered by a one-off gain** of about 5.8 billion yuan on investments, most of it in the quarter when it moved outlet malls into a listed property fund. A large tax bill came with it.
- **Cash is weaker than profit.** Free cash flow was 3.5 billion yuan over the last twelve months, against 8.8 billion a year before. In both 2024 and 2025, unpaid bills to suppliers fell by about 2.2 billion yuan. A shrinking shop has to pay out more than it takes in.
- **It holds about $4.0B in cash and short-term investments and owes $1.0B.** The whole company is valued at about $5.5B. About nine-tenths of the cash was in yuan at the end of 2025.
- **Much of the profit is paid out.** It is returning about $940M for 2026: $300M of shares bought, a $300M dividend and a special dividend of $0.73 a share. A buyer today is too late for the special dividend.
- **One person decides.** The founder and chief executive, Eric Shen, holds 66.4 % of the votes.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −8 % | −2 % | +2 % |
| Final owner-earnings margin (about 5.9 % today) | 3 % | 5.3 % | 6 % |
| Exit multiple of owner earnings, cash left out | 3.5 | 5 | 7 |
| Taken off the cash, $M | 2,300 | 1,840 | 1,200 |
| Value per share | $7.32 | $15.71 | $24.49 |
| **Return a year from $11.80** | **−14.7 %** | **+10.0 %** | **+27.6 %** |
| Highest price today that earns 10 % a year | $5.50 | $11.80 | $18.40 |

**The trend most likely to break the base case** is that shoppers leave for rivals. Revenue falls 12 % a year and the margin drops to 2 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Shoppers leave for rivals, exit multiple 3.5 | −22.8 % | $4.09 |
| Shoppers leave for rivals, exit multiple 5 | −19.7 % | $4.59 |
| Base business, exit multiple 3.5 | +3.9 % | $9.94 |

They are in `inputs-rivals.json`, written before either file was run.

- **Owner earnings today are about $920M, my estimate.** Operating profit was about $1.23B over the last year, and I take off 23 % tax and a little more. Share pay is already a cost there.
- **The margin decides the result.** In cash, the company kept only 3.6 % of sales in 2025 (`margins.json`). If the final margin is 3.6 % instead of 5.3 %, the base case returns only about +0.5 % a year. I worked this out after seeing the first results.
- **Taken off the cash, base $1,840M:** $502M for outside owners of parts of the outlet business, $338M for the special dividend, and about $1,000M as my allowance for tax on moving money out of China and cash the shop needs.
- **Not counted: about $2.0B of investments** in other companies and funds, at the value in the accounts. That is about $4.20 a share. I cannot tell how quickly they could be sold.
- **Similar companies.** Yearly owner earnings must end about 15 % lower. In the past, 60 % of companies with a similar starting margin did at least that well ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)). Few of them were Chinese shops controlled by one founder.
- **One point on the final multiple is worth about $1.65 a share,** 14 % of today's price.

`ledger.json` lists every item (ADR-512).

## What would change the view

**It becomes attractive if** sales stop falling and free cash flow for a full year is above $700M.

**The base case is broken if** any of these happens:
- revenue falls more than 8 % in 2027;
- the operating margin falls below 6 % for a year. It was 7.7 % in 2025;
- the company cuts what it returns to shareholders below half of its profit;
- new rules stop money leaving China or force the shares off the New York exchange.

**Next review:** March 2027, with full-year results, the dividend and the payout plan.

## Limits

- The 2026 figures come from unaudited releases. The filed data used by the tools ends in December 2025.
- Each New York share stands for one-fifth of an ordinary share. Holders own part of a Cayman company that controls some Chinese units by contract, not by owning them.
- I found no split of the cash between China and abroad.
- A fall in the yuan would cut the dollar value.

## Sources

Annual report (20-F) of April 2026; second-quarter release of August 2026; third-quarter release and call of November 2026.
