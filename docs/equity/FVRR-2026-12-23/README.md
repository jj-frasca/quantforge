# Fiverr (FVRR): 2026-12-23

**View: worth a closer look; the whole company costs less than its cash, but its managers decide what happens to that cash.** At $7.09 (last trade of 2026-12-23) the base case returns about 17 % a year for three years, against an assumed 8 %
for the index. If fewer buyers come, the result is about +4 % a year. If $150M of the cash is wasted as well, the shares could lose about a fifth of their value each year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Fiverr runs a website where businesses hire freelancers, and it keeps about 28 % of what they spend. It also sells services such as AutoDS, which helps people run online shops. It is based in Israel.

| | 2023 | 2024 | 2025 | 9 months of 2026 |
|---|---|---|---|---|
| Revenue, $M | 361 | 392 | 431 | 294 |
| Operating profit, $M | −15 | −16 | −1 | 12 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 13 | 8 | 52 | 20 |

- **The marketplace is shrinking fast.** Its revenue fell 25 % last quarter, and yearly buyers fell 26 % to 2.4 million. The company says AI is changing how people search, so fewer of them reach its site.
- **It expects this to continue.** It sees a steeper fall in visitors through 2027 than it did before, and lower adjusted margins in 2027.
- **The other services barely grow.** They rose 3 % last quarter and are now 39 % of revenue.
- **Costs are falling too.** Stock pay was $24M in nine months, down from $42M.
- **It holds $316M in cash, deposits and securities, about $8 a share, and has no loans.** This does not include customers' money. It repaid its $460M of convertible notes in November 2025.
- **It has stopped buying its own shares for now.** It spent $8M on them in nine months and nothing last quarter.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −22 % | −8 % | +2 % |
| Final owner-earnings margin (4.5 % today) | −6 % | 6 % | 12 % |
| Exit multiple of owner earnings | 0 | 6 | 10 |
| Value per share | $7 | $11 | $22 |
| **Return a year from $7.09** | **+0.9 %** | **+16.9 %** | **+45.0 %** |
| Highest price today that earns 10 % a year | $5 | $9 | $16 |

The bear case still returns the money because the cash is assumed to stay in the company. Two stress files test this.

**Fewer buyers** (`inputs-traffic.json`). Sales fall 18 % a year and nothing is earned by 2029:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Fewer buyers, at any exit multiple | +3.7 % | $5.94 |
| Base business, exit multiple 3 | +12.5 % | $7.58 |

**Wasted cash** (`inputs-cash.json`). The company spends $150M on purchases that bring nothing. I wrote this file after seeing the first two results, because they left out this risk:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Bear business | −21.5 % | $2.58 |
| Base business | +1.9 % | $5.63 |
| Bull business | +35.8 % | $13.35 |

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 54 % of companies with similar margins did as well as this base case over three years, and 19 % did as badly as the
stress case. That group was not facing a fall in customers like this one, so I would not lean on these figures.

- **Starting revenue** of $348M is twice the second half of 2026: the third quarter plus the middle of the fourth-quarter forecast. The last 12 months were higher, but sales are falling too fast to use them.
- **Starting margin** of 4.5 % is the same half-year's adjusted profit, less stock pay, tax and capital spending. It leaves out interest on the cash.
- **Base multiple** of 6 is my judgement. The company has no multiple of its own today, because the price is below the cash.
- **Claims** of $20M cover payments still owed to the sellers of companies it bought. This is my estimate.
- **Shares** are 39.0M: 37.0M in November plus an allowance for about 2M unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the company returns a large part of the cash to holders, or yearly buyers stop falling for two quarters. A price below about $5.90 would earn 10 % a year even if buyers keep leaving,
as long as the cash is kept.

**The base case is broken if** any of these happens:
- it spends more than $75M on purchases;
- cash falls for two quarters in a row without buybacks;
- revenue falls more than 20 % in 2027;
- the services arm starts to shrink.

**Next review:** fourth-quarter results and the 2027 forecast in the second half of February 2027.

## Limits

- One point of margin changes the value by only about $0.60 a share. What happens to the cash matters much more.
- The company owes suppliers, staff and others about $60M more than it is owed. If it shrinks, part of that must be paid from the cash.
- I counted no interest on the cash. At 4 % it would add roughly $0.80 a share over three years.
- Fiverr reports to the SEC as a foreign company, so quarterly figures come from its press releases and are not audited. `facts.json` has only yearly figures.
- Growth, margins and multiples are my judgement. Yahoo had not yet published the daily close, so the price is its last trade of the day.

## Sources

SEC EDGAR, CIK 1762301 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and forecast: 0001178913-26-004897
- Share count, annual meeting: 0001178913-26-005343
- 20-F for 2025 (awards, repaid notes): 0001178913-26-000858
