# PRA Group (PRAA): 2026-12-24

**View: avoid until collections beat the forecast in the United States again.** At $11.19 (2026-12-24) the base case returns about +12.4 % a year for three years, against an assumed 8 % for the index.
The shares cost less than half of the company's stated capital. But profit is thin, debt is heavy, and if collections miss the forecast little may be left for shareholders.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

PRA buys unpaid debts from banks in the United States, Europe and a few other countries, for a small part of what is owed. It then collects what it can.

| $M | 2023 | 2024 | 2025 |
|---|---|---|---|
| Revenue | 803 | 1,115 | 1,202 |
| Operating profit | 100 | 340 | −30 |
| Net income | −83 | 71 | −305 |
| Cash from operations | −98 | −95 | −86 |

- **The shares fell 37 % on November 6,** the day after its results. Net income was $15M, and US collections were lower than a year before.
- **Extra profit from raised forecasts has shrunk.** It was $14M last quarter, against $51M a year earlier. Management expects less of it in future.
- **Its American debts from 2021 to 2023 disappoint.** It cut their forecasts again last quarter. Europe did better than forecast.
- **It wrote off $413M in 2025.** That was goodwill, the extra it once paid for other companies.
- **Costs are falling.** They were $200M last quarter, 6 % less than a year ago without the write-off. Court costs should drop in 2027, after heavy spending on debts bought in 2024.
- **Borrowing is dear.** It owes $3.7B, about 3.5 times its own capital. In October it sold $400M of notes at 8.5 %.
- **It has stopped buying its own shares for now.** It bought none last quarter, though it may still buy $150M.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | −1 % | +2 % | +4 % |
| Profit after tax and interest (4 % of revenue today) | 1 % | 5 % | 8 % |
| Claims ahead of shareholders, $M | 50 | 50 | 100 |
| Price ÷ yearly profit at the end | 5 | 7 | 8 |
| Value per share | $2.30 | $16 | $28 |
| **Return a year from $11.19** | **−41.3 %** | **+12.4 %** | **+36.6 %** |
| Highest price today that earns 10 % a year | $1.70 | $12 | $21 |

For a company like this, interest is a cost of doing business. So I use profit after interest, and leave debt out of the sums.

**The trend most likely to break the base case** is that people pay less than forecast. Revenue falls 2 % a year and profit disappears:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Collections miss the forecast, exit multiple 5 | −100 % | $0 |
| Collections miss the forecast, exit multiple 7 | −100 % | $0 |
| Base business, exit multiple 5 | +3.3 % | $9.30 |

They are in `inputs-shortfall.json`, written before either file was run.

- **−100 % is what the sums give when there is no profit.** They ignore the company's capital, which was $28 a share in September. That capital is its own estimate of debts not yet collected, less what it owes.
- **A small miss matters a lot.** Collections still to come are $8.8B, and the shares are worth about $0.4B. A cut of 5 % in that forecast is about as large as the value of the shares, before tax and the time it takes to collect.
- **I count $50M of profit today.** That is last quarter's profit for a full year, less part of the gain from raised forecasts.
- **Do not use `margins.json` here.** It shows 7 % for 2025. It is measured before interest, and leaves out the debts that must be bought to stay in business.
- **One point on the final multiple is worth about $1.80 a share,** 16 % of today's price.

## Compared with a similar company

[Encore](../ECPG-2026-12-24/README.md) has the table. **The two cost about the same for each dollar of profit, and Encore collects better.** PRA offers more only if its repair works.

## What would change the view

**It becomes attractive if** US collections beat the forecast for two quarters, and the price is still below about $12.

**The base case is broken if** any of these happens:
- it cuts its forecast for debts bought in 2024 or 2025;
- court costs do not fall in 2027;
- it comes close to the limits in its loan terms.

**Next review:** late February or early March 2027, with the 2026 results.

## Limits

- I do not know which part of the November results worried investors most.
- PRA lets partners own part of some businesses. Their share, $8M in nine months, is already taken out of profit.

## Sources

The 10-K for 2025, the 10-Q to September 30, 2026, the results release and call of November 5, and the 8-Ks of September 29 and October 8, 2026.
