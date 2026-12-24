# Koppers Holdings (KOP): 2026-12-23

**View: wait for proof that 2027 prices and savings raise profit.** At $31.30 (close of 2026-12-21) the base case returns about 13.6 % a
year for three years, against an assumed 8 % for the index. It needs profit to recover to 2025's level. If the savings are used up by
higher costs, the return is −6.7 % a year, or −23 % if investors also pay less for the debt.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Koppers treats wooden railway ties and utility poles, sells the chemicals that preserve outdoor lumber, and distils coal tar.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 2,154 | 2,092 | 1,879 | 1,907 |
| Owner earnings, $M (operating cash + after-tax interest − capital spending − stock pay) | 57 | 76 | 98 | 149 |
| Owner earnings, % of revenue | 2.7 | 3.6 | 5.2 | 7.8 |

- **A screen shows a multiple of 9. I get 14.** The last year's cash gained about $17M from stock and bills, and cash taxes were only $9M
  in 2025 against $28M the year before. At this year's forecast profit and a normal tax bill, owner earnings are about $110M, or 5.8 % of
  revenue.
- **Profit is falling.** Management cut its 2026 forecast for adjusted EBITDA (profit before interest, tax and depreciation) twice, from
  $250M–$270M in February to $220M–$225M in November. Last quarter it fell 18 %.
- **Costs are rising faster than prices.** Raw materials cost the coal-tar business $9M more last quarter, and tie prices fell for the
  large railroads.
- **It is closing its Illinois tar plant** and shipping from Denmark instead. An investor presentation puts the benefit at $15M to $20M a
  year. Most of the $57M to $67M cash cost is still to be paid: $1M had gone out by September.
- **Debt is heavy:** $896M, or 3.5 times profit after cash. The bank limit is 4.75 times. Most of it falls due in 2030.
- **It still bought back $51M of stock** in nine months, while debt fell by $31M.
- **Preservatives are growing.** Volume rose 10 % last quarter as it won customers, helped by customers refilling their stock.
- **Coal tar supply is shrinking** as steelmakers close blast furnaces. Creosote, which protects the ties, comes from it.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −2 % | +2 % | +3.5 % |
| Final owner-earnings margin before interest (5.8 % today) | 4.5 % | 7.0 % | 8.2 % |
| Exit multiple of owner earnings | 9 | 11 | 12 |
| Closure, clean-up and retiree bills after tax, $M | 110 | 65 | 50 |
| Value per share in 2029 | $0 | $45.90 | $76.40 |
| **Return a year from $31.30** | **−100 %** | **+13.6 %** | **+34.6 %** |
| Highest price today that earns 10 % a year | $0 | $34.50 | $57.40 |

**The trend most likely to break the base case** is that lower tie prices and dearer materials use up the savings:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Flat sales, margin stays at 5.8 %, exit multiple 11 | −6.7 % | $19.10 |
| Flat sales, margin stays at 5.8 %, exit multiple 13.9 | +10.1 % | $31.40 |
| Base business, exit multiple 13.9 | +28.8 % | $50.20 |

They are in `inputs-savings.json`, written before either file was run. I added three more after the first run, in
`inputs-multiple.json`, because the debt makes small changes matter:

| Added after the first run | Return a year | Price that earns 10 % |
|---|---|---|
| Flat sales, margin stays at 5.8 %, exit multiple 9 | −23.2 % | $10.70 |
| Flat sales, margin slips to 5 %, exit multiple 11 | −21.1 % | $11.50 |
| Base business, exit multiple 9 | +0.2 % | $23.70 |

- **Base margin** of 7 % is an EBITDA margin of about 13 %, close to 2025's 13.7 %. Management aims for more than 15 % by 2028.
- **Base multiple** is 11, not today's 14, because today's profit is depressed and the base case already assumes a recovery.
- **A zero in the bear case** means the business is worth less than its debts in the model. By my estimate debt would then be about
  4.4 times profit, near the bank limit.
- **Shares** are 19.6M: October's 18.8M plus my allowance for unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the February forecast for 2027 shows adjusted EBITDA of at least $245M, tie
prices stop falling, and debt falls below 3.3 times profit. A price near $19 would also do it, since flat profit then earns 10 % at a multiple of 11.

**The base case is broken if** any of these happens:
- the 2027 forecast is below $230M;
- debt rises above 4 times profit;
- a large railroad moves its tie contract;
- the plant closure costs more than $67M in cash.

**Next review:** late February 2027, with fourth-quarter results and the 2027 forecast.

## Limits

- One point of margin changes the 2029 value by about $13 a share.
- The company has open claims over contaminated sites. A former owner covers many of them. I include only what is already set aside.
- The state of Illinois is suing over air emissions at the closing plant. The company has set money aside but gives no figure.
- I took the plant benefit and the 2028 aim from search summaries of investor presentations, not from a filing.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1315257 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001315257-26-000056; 10-Q: 0001315257-26-000058
- First-quarter results, with the plant closure: 0001315257-26-000036
- Fourth-quarter results: 0001315257-26-000010; 10-K for 2025: 0001315257-26-000012

Aims for 2028: [summary of an investor presentation](https://quartr.com/events/koppers-holdings-inc-kop-investor-presentation_o08YdJiR).
