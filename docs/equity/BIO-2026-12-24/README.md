# Bio-Rad (BIO): 2026-12-24

**View: wait for about $294 to $328; over half of the value is shares in another company.** At $353.23 (2026-12-24) the base case returns about +7.3 % a year for three years, against an assumed 8 % for the index.
Buying Bio-Rad is largely a bet on Sartorius, a German supplier to drug makers.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Bio-Rad sells instruments and supplies to research labs, and blood and diabetes tests to hospitals. It also owns about 38 % of the voting shares and 28 % of the preference shares of Sartorius.

| $M | 2024 | 2025 | Jul–Sep 2025 | Jul–Sep 2026 |
|---|---|---|---|---|
| Revenue | 2,567 | 2,583 | 653 | 656 |
| Operating profit | 269 | 47 | 65 | −50 |
| Net income | −1,844 | 760 | −342 | 459 |
| Cash from operations | 455 | 532 | 121 | 96 |

- **Ignore net income.** It moves with the price of the Sartorius shares. They added $583M last quarter.
- **The business itself is flat.** Sales grew 0.7 % last quarter without currency changes, the first rise this year. Hospital tests grew 2.8 %. Research products fell 2.4 %.
- **Last quarter's operating loss includes one-time costs:** job cuts, and $50M written off from a bought product line. Without these the operating margin was 12.8 %.
- **Management says margins above 20 % are possible.** It has not given a date.
- **It has $1.66B in cash and short-term investments, and owes $1.2B.** $400M of that is due in 2027.
- **The Schwartz family controls the votes.** Asked about selling the Sartorius shares, the finance chief said the view has not changed: it would sell if a deal made sense.

## Where the value is today

| | $M | Per share |
|---|---|---|
| Sartorius shares at the December 24 price | 6,484 | $240 |
| Tax if they are sold, my estimate | −1,090 | −$40 |
| Cash less debt | 460 | $17 |
| **Left for the business itself, at the present price** | **3,683** | **$136** |

The business therefore costs about 17 times owner earnings.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | 0 % | +2.5 % | +4.5 % |
| Owner earnings margin (8.5 % today) | 8 % | 11 % | 14.5 % |
| Sartorius shares | −35 % | no change | +30 % |
| Price ÷ owner earnings at the end | 13 | 17 | 19 |
| Value per share | $272 | $436 | $608 |
| **Return a year from $353.23** | **−8.4 %** | **+7.3 %** | **+19.8 %** |
| Highest price today that earns 10 % a year | $204 | $328 | $457 |

**The trend most likely to break the base case** is weak spending on science. Governments cut research budgets and drug makers buy less equipment, which hurts both Bio-Rad and Sartorius. Revenue falls 1 % a year, the margin falls to 7.5 % and Sartorius falls 35 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Research cuts and Sartorius falls, exit multiple 13 | −9.6 % | $196 |
| Research cuts and Sartorius falls, exit multiple 17 | −6.5 % | $217 |
| Base business, exit multiple 13 | +3.4 % | $294 |

They are in `inputs-science.json`, written before either file was run.

- **How the files hold the Sartorius shares.** `cash` in the inputs is $8,540M: real cash, plus the shares at a price 30 % higher, after tax. `claims` then takes off $1,480M in the base case and $3,220M in the bear case.
- **Today's 8.5 %** is an operating margin of about 11.5 %, less tax at 22 %, less a little for job cuts. The free cash flow forecast of $290M to $340M, less share pay, gives a slightly higher figure.
- **The base case holds the Sartorius price still for three years.** If it rose 5 % a year, the return would be nearly 10 %.

## Compared with a similar company

| | Bio-Rad | [Dentsply Sirona](../XRAY-2026-12-24/README.md) |
|---|---|---|
| Buys from it | labs and hospitals | dentists |
| Sales last quarter, without currency | +0.7 % | −7.0 % |
| Owner earnings margin today | 8.5 % | 5 % |
| Net debt, $M | −460, before Sartorius | 2,005 |
| Base case return a year | +7.3 % | +2.9 % |
| Bear case return a year | −8.4 % | −100 % |

**Both are trying to repair their margins. Bio-Rad can wait, and Dentsply's debt gives it little time.**

## What would change the view

**It becomes attractive if** the price is near $294, or if Bio-Rad sells the Sartorius shares and gives the money to shareholders.

**The base case is broken if** any of these happens:
- the operating margin for 2027 is forecast below 12 %, leaving out one-time costs;
- sales fall again in 2027;
- it spends the cash on a large purchase.

**Next review:** mid-February 2027, with yearly results and the 2027 forecast.

## Limits

- A block of shares this large could sell for less than the market price.
- The tax on a sale is my estimate from the balance sheet, which shows $1,089M of deferred tax in all.
- The cash earns interest, which I leave out. That makes the result slightly cautious.

## Second check

I went back on 2026-12-25 to filings that my first search had skipped. No input changed.

- **The chief executive may sell shares.** On December 8 the company said that Norman Schwartz may sell or transfer class A shares, partly to pay tax on a family estate. Schwartz controls 3.2M of them, or 14.8 % of that class.
- **The family says it will keep voting control**, so a takeover looks no more likely than before. Large sales could hold the price down for a time.

## Sources

The 10-Q to September 30, 2026, the 10-K for 2025, and the results release and call of November 4. Sartorius prices and the exchange rate are from Yahoo Finance.
