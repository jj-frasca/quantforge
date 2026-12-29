# Harley-Davidson (HOG): 2026-12-23

**View: not attractive at this price; most of a recovery is already paid for.** At $29.53 (close of 2026-12-23) the base case returns about 4 % a year for three years, against an assumed 8 % for the index. That base case already assumes the company about reaches its own profit
target. If demand stops growing and only half the profit arrives, the result is between −9 % and −7 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Harley-Davidson makes motorcycles and lends to dealers and riders. It sold 9.8 % of the lending business and most of its loans to KKR and PIMCO in 2025. It also controls LiveWire, which makes electric motorcycles.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Motorcycle and related revenue, $M | 4,883 | 4,148 | 3,604 | 3,536 |
| Operating profit, $M | 779 | 417 | 387 | −224 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 465 | 818 | 384 | 281 |

These cash figures include the lending business, so they do not show what motorcycles earn.

- **Motorcycles earn almost nothing today.** Their operating profit was $661M in 2023 and $278M in 2024. In 2025 they lost $29M. The 2026 forecast is a profit of $25M to $55M.
- **Even that includes a refund.** Harley received back €35M of old European tariffs in February 2026. It also got back $34M of recent tariffs.
- **Retail sales are growing again.** Riders bought 5 % more new bikes last quarter, and 9 % more in North America. Dealers hold 26 % fewer bikes than a year ago. Harley shipped 8 % fewer to get there, so shipments can now follow sales.
- **A new plan sets targets.** "Back to the Bricks" aims for at least $150M of lower yearly costs by the end of 2027 and more than $350M of motorcycle profit before depreciation in 2027.
- **LiveWire is bankrupt.** It filed for protection on December 9, 2026. It lost $53M in nine months. Harley offered to buy some of its assets and does not expect to give it much more money.
- **It has plenty of cash.** The company without its lending business holds $1.4B and owes $0.3B. It has bought back many shares: 101M remain, against an average of 121M in 2025.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +2 % | +5 % |
| Final owner-earnings margin (about 1 % today) | 0.5 % | 4.5 % | 7 % |
| Exit multiple of owner earnings | 6 | 10 | 12 |
| Value per share | $15 | $33 | $52 |
| **Return a year from $29.53** | **−19.9 %** | **+4.2 %** | **+21.1 %** |
| Highest price today that earns 10 % a year | $11 | $25 | $39 |

**The trend most likely to break the base case** is demand. Sales to riders stop growing once dealers have cleared old bikes. Revenue falls 2 % a year and the margin reaches only 2.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Weak demand, exit multiple 8 | −9.3 % | $16.53 |
| Weak demand, exit multiple 10 | −7.2 % | $17.73 |
| Base business, exit multiple 8 | +0.7 % | $22.69 |

They are in `inputs-demand.json`, written before either file was run.

**Compared with history:** the usual comparison ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)) does not cover companies with margins this thin. Harley's own past is the only guide. Its motorcycle operating margin was 14 % in 2023 and 7 % in 2024, so 4.5 % after tax and
capital spending has been normal before. But motorcycle sales in 2023 were about 38 % higher than now.

- **Starting margin** of 1 % is about $35M: the 2026 motorcycle forecast plus restructuring costs and depreciation, less capital spending of about $150M and the European refund.
- **Base margin** of 4.5 % is about $169M. The company's target of more than $350M before depreciation, less about $150M of capital spending and $45M of tax, gives about $155M.
- **Cash** of $1,800M is $1,350M held outside the lending business plus $450M for Harley's share of that business. Its book value is $381M. KKR and PIMCO paid about 1.75 times book; I used about 1.3 times.
- **Claims** of $50M cover the end of LiveWire.
- **Base multiple** is 10. The company's own multiple of about 46 means nothing while profit is so low.
- **Shares** are 104M: 101M on October 30 plus an allowance of 3M for awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the 2027 forecast shows more than $350M of motorcycle profit before depreciation with shipments no higher than sales to riders, or the price falls to about $23. At that price the base business earns 10 % a year at a multiple of 8.

**The base case is broken if** any of these happens:
- retail sales in North America fall for two quarters;
- dealer stocks rise faster than retail sales;
- the 2027 forecast for motorcycle operating profit is below $150M;
- unpaid loans force the lending business to need cash from Harley.

**Next review:** fourth-quarter results and the 2027 forecast in February 2027.

## Limits

- The value of the lending business is my estimate, and $100M more or less changes the value by about $1 a share.
- One point of margin changes the value by about $4 a share.
- The pension fund holds more than it owes. I gave no value to that.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

The profit target for 2027 also appears in the company's [May 2026 plan](https://finviz.com/news/350534/harley-davidson-announces-back-to-the-bricks-strategic-plan-to-restore-performance-and-deliver-profitable-growth).

SEC EDGAR, CIK 793952 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and 2026 forecast: 0000793952-26-000065
- 10-Q (lending business, tariffs, cost plan, share count): 0000793952-26-000070
- LiveWire bankruptcy: 0001104659-26-136089
- 10-K for 2025 (motorcycle profit by year, sale to KKR and PIMCO): 0000793952-26-000011
