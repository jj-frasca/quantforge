# Cal-Maine Foods (CALM): 2026-12-23

**View: wait; egg prices are low, and nobody knows for how long.** At $64.14 (close of 2026-12-23) the base case returns about 4 % a year for three years, against an assumed 8 % for the index. If the egg glut lasts into 2028, the shares return between −13 % and 0 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Cal-Maine is the largest US egg company. It also sells specialty eggs, such as cage-free, and prepared egg foods. Its year ends around the end of May.

| Year to May or June | 2024 | 2025 | 2026 | 12 months to August 2026 |
|---|---|---|---|---|
| Revenue, $M | 2,326 | 4,262 | 2,912 | 2,529 |
| Operating profit, $M | 312 | 1,537 | 350 | 19 |
| Operating cash − capital spending, $M | 304 | 1,063 | 329 | −33 |

- **It is losing money now.** It lost $82M before interest and tax last quarter. The price of ordinary eggs fell 59 % from a year earlier.
- **Bird flu drove the good years.** It killed many hens and pushed prices up. Farmers have since rebuilt their flocks.
- **Forecasts do not show a quick recovery.** Press summaries of the US farm department's December outlook put wholesale prices at about 105 cents a dozen in 2027, close to 2026.
- **The mix is getting steadier.** Specialty eggs and prepared foods were 54 % of sales last quarter, up from 37 %. Prepared foods capacity should grow by more than 60 % by late 2027.
- **It has $768M of cash and investments** and no debt.
- **It pays no dividend for now.** Its policy pays a third of profit, and $94.5M of losses must be earned back first.
- **It settled a federal price-fixing case** in June for $1.5M and 30 million eggs, without admitting wrongdoing. Private lawsuits continue.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | 0 % | +5 % | +9 % |
| Final owner-earnings margin (about zero today) | 2 % | 7 % | 11 % |
| Exit multiple of owner earnings | 10 | 12 | 13 |
| Value per share | $29 | $73 | $121 |
| **Return a year from $64.14** | **−23.0 %** | **+4.3 %** | **+23.7 %** |
| Highest price today that earns 10 % a year | $22 | $55 | $91 |

**The trend most likely to break the base case** is the glut. It lasts into 2028, and profits return only to the level of the years before bird flu. Revenue grows 2 % a year and the margin reaches 4 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Glut lasts, exit multiple 10 | −12.9 % | $32 |
| Glut lasts, exit multiple 12 | −10.1 % | $35 |
| Base business, exit multiple 10 | +0.4 % | $49 |

They are in `inputs-glut.json`, written before either file was run.

**Compared with history:** not possible. The records cover companies that start with margins between 2 % and 40 %, and Cal-Maine starts near zero. Its own past is the best guide. After capital spending it used $72M in total over the three years to May 2021, before bird flu, and has averaged over $560M a year in the three years to May 2026.

- **Starting revenue** of $2,300M is a little above last quarter's yearly pace, because that quarter is usually the weakest.
- **Final margin** of 7 % is a guess at a normal year, about $186M. It lies between the years before bird flu and the years with it.
- **Cash** in the model is $862M: the $768M, less $15M spent on shares in September, plus a $109M tax refund it is owed.
- **Other claims** of $50M are an allowance for the lawsuits.
- **Shares** are 47M, including unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $49, or egg prices recover while bird flu stays quiet.

**The base case is broken if** any of these happens:
- it still loses money in the quarter to May 2027;
- specialty eggs earn less than 5 % for two quarters;
- cash and investments fall below $500M without a large purchase;
- a court case costs more than $50M.

**Next review:** results for the November quarter, due in early January 2027.

**What to compare, added 2026-12-30:** Last year this quarter made an operating profit of $124M; the quarter before this one lost $82M. See [FINDING-621](../../findings/FINDING-621-what-to-compare-in-january.md).

## Limits

- **The normal margin decides the answer, and I cannot measure it.** One point of margin changes the value by about $8 a share.
- A new bird flu wave would lift profits quickly. I do not try to predict it.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

- Results for the quarter to 2026-08-29: 0001562762-26-000111
- 10-Q (cash, lawsuits, shares): 0001562762-26-000113
- 10-K (year to May 2026): 0001562762-26-000080
- Egg prices: [US farm department outlook, December 2026](https://www.ers.usda.gov/media/30538/ldp-m-390.pdf), read through press summaries
- Settlement: [CNBC](https://www.cnbc.com/2026/06/30/egg-producers-settle-price-inflation-probe-for-3point3-million.html)
