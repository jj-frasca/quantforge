# FirstCash (FCFS): 2026-12-24

**View: wait for a lower price, near $155; the strongest pawn lender, at a full price after a record year for gold.** At $178.61 (close of 2026-12-24) the base case returns about 5.1 % a year for three years, against an assumed 8 % for the index.
If gold falls to $2,500 an ounce, the loss is 9 % to 18 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

FirstCash lends small sums against jewelry and other goods in 3,352 stores: 1,839 in Latin America, 1,215 in the United States and 298 in the United Kingdom. A smaller business, American First Finance, leases furniture and other goods to shoppers.

| | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|
| Revenue, $M | 3,389 | 3,661 | 4,286 |
| Profit before tax, $M | 343 | 448 | 554 |
| Profit from melted gold, before store costs, $M | 23 | 54 | 125 |
| Net income, $M | 259 | 330 | 406 |

- **Lending is growing.** Pawn loans reached a record $908M, up 15 % in a year. In US stores open in both years they rose 12 %, the thirteenth quarter in a row above 10 %.
- **Much of the extra profit came from gold.** In the first nine months of 2026, profit from melted gold rose $71M. Profit before tax rose $106M.
- **The lease business is shrinking.** Its profit fell to $33M last quarter from $46M, after some of the shops that it served went bankrupt. New leases and loans fell 15 %.
- **Cash is real.** The company counts $393M of free cash flow in 12 months, after the money lent to customers. That is about 5 % of its market value.
- **Debt is moderate.** It owes about $2.5B, or 2.7 times cash profit by its own count. $500M falls due in 2028.
- **It bought back shares at higher prices:** $250M in nine months, at about $207 each.

**A UK purchase is in doubt.** FirstCash agreed to buy Ramsdens, a pawn lender, for about £232M. In December the UK competition regulator said that the deal may harm competition. The two companies have until December 31 to offer a remedy, or a longer inquiry starts. The cases leave Ramsdens out.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −2 % | +6 % | +9 % |
| Final margin after tax, before interest (12.7 % today) | 9.5 % | 13 % | 14.5 % |
| Exit multiple of that profit | 12 | 15 | 18 |
| Claims, $M | 150 | 550 | 800 |
| Value per share | $76 | $208 | $317 |
| **Return a year from $178.61** | **−24.9 %** | **+5.1 %** | **+21.0 %** |
| Highest price today that earns 10 % a year | $57 | $156 | $238 |

**The trend most likely to break the base case** is that gold keeps falling, to about its price of late 2024:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Gold at $2,500, exit multiple 12 | −17.6 % | $75 |
| Gold at $2,500, exit multiple 15 | −9.3 % | $100 |
| Base business, exit multiple 12 | −3.6 % | $120 |

They are in `inputs-gold.json`, written before either file was run.

- **Starting revenue** of $4,405M is last quarter's, for a full year.
- **Starting margin** adds back interest and the yearly cost of past purchases, both after tax.
- **Base margin** is a little above today's. Pawn lending earns more than the shrinking lease business, which makes up for less profit from gold.
- **Base multiple** of 15 is below today's 18, because today's profit includes unusual gold gains.
- **Claims** are the money that growth ties up in loans, stock and shops.

## Compared with EZCORP

| | FirstCash | [EZCORP](../EZPW-2026-12-24/README.md) |
|---|---|---|
| Growth in loans, same stores, United States | 12 % | 13 % |
| Price ÷ net income, last 12 months | 19 | 11 |
| Gold sales agreed in advance | 57,500 ounces at $4,147 | none found |
| Votes for ordinary holders | yes | no |
| Base case, a year | +5.1 % | +7.9 % |
| Gold at $2,500, a year | −17.6 % to −9.3 % | −11.5 % to −6.9 % |

**FirstCash is the better business, and EZCORP the better price.** Neither beats the index by my base case. The advance sales protect some of the profit on melted gold until December 2027, and gold is now near $3,650.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is near $155, or two quarters show rising profit with gold below $3,800.

**The base case is broken if** any of these happens:
- US loans in the same stores grow less than 5 %;
- the lease business makes less than $20M in a quarter;
- debt passes 3.5 times cash profit, the limit in its bank agreement;
- a large market caps pawn fees.

**Next review:** early February 2027, with results for the year.

## Limits

- **I cannot measure the effect of gold exactly.** Higher gold also raises the size of loans, and the company does not split that out.
- Growth, margins and multiples are my judgement. Gold and share prices are Yahoo closes.
- A weaker Mexican peso would lower profit. Only the bear case allows for it.

## Sources

SEC EDGAR, CIK 840489 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0000840489-26-000097; 10-Q (gold contracts): 0000840489-26-000099
- 10-K for 2025: 0000840489-26-000032; Ramsdens extension: 0000840489-26-000108
- UK regulator: [summary of its decision](https://assets.publishing.service.gov.uk/media/6b295d25151adcdc01d0cbd7/FirstCash_Ramsdens_-_summary_of_phase_1_decision.pdf); price and deadline from [City AM](https://cityam.com/ramsdens-232m-takeover-could-substantially-lessen-competition-says-regulator)
- Gold: Yahoo, front contract (GC=F)
