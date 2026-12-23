# NerdWallet (NRDS): 2026-12-23

**View: watch closely, and wait for the February results.** At $8.09 (close of 2026-12-21) the base case returns about
11.0 % a year for three years, against an assumed 8 % for the index. That holds only if profit margins do. If the
margin settles at the level implied by the company's own fourth-quarter forecast, the return is about −3 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

NerdWallet publishes free financial advice and is paid when readers sign up with banks, lenders and insurers.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 599 | 688 | 837 | 884 |
| Owner earnings, $M (operating cash − capital spending and software − stock pay) | 4 | 13 | 85 | 100 |
| Owner earnings, % of revenue | 0.6 | 1.9 | 10.1 | 11.3 |

- **The last year flatters earnings.** Cash was helped by unpaid bills and by low cash taxes. Management's own profit
  measure for 2026, after stock pay and software costs, is $85M to $91M before tax. After normal tax and a one-off
  stock charge that is about 7.5 % of revenue, which is what I use.
- **Free visitors are being replaced by paid ones.** Performance advertising took 57 % of revenue in the first nine
  months, up from 48 % a year earlier. The chief executive says search traffic is "a fraction of what it was"
  because Google now shows AI summaries.
- **The next quarter is weak.** Management forecasts fourth-quarter revenue of $191M to $203M, down 13 %. Car-insurance
  revenue fell $17M in the third quarter, and management does not expect to fix that in the fourth.
- **One customer was 26 % of 2025 revenue.** The filing does not name it.
- **Student loans hid some of the weakness.** They added $25M in the third quarter, helped by new federal borrowing
  limits, the summer peak and a purchased business.
- **Buybacks cut the share count.** The company bought 9.8M shares for $99.7M in nine months, at about $10.20. It has
  $74M of cash and almost no debt.
- **The founder controls the company.** Tim Chen held about 89 % of the votes at the end of 2025.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −10 % | 0 % | +6 % |
| Final owner-earnings margin (7.5 % today, normalised) | 2 % | 7.5 % | 11 % |
| Exit multiple of owner earnings | 4 | 7.1 | 10 |
| Value per share in 2029 | $3 | $11 | $23 |
| **Return a year from $8.09** | **−27.3 %** | **+11.0 %** | **+41.3 %** |
| Highest price today that earns 10 % a year | $2 | $8 | $17 |

**The trend most likely to break the base case** is advertising taking a larger share of revenue:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Margin slips to 4.5 %, multiple stays at 7.1 | −2.6 % | $6 |
| Margin slips to 4.5 %, multiple falls to 5 | −8.4 % | $5 |
| Revenue also falls 6 % a year | −12.2 % | $4 |

These cases are in `inputs-traffic.json`, written before either file was run.

- **Starting revenue** is $856M: nine months reported plus the middle of the fourth-quarter forecast.
- **The 4.5 % margin** is what the middle of the fourth-quarter forecast implies after normal tax.
- **Base multiple** is the company's own today, after cash.

## What would change the view

**It becomes attractive if** 2027 guidance shows growth in revenue with profit at or above 2026's, and advertising
stops taking a larger share of revenue.

**The base case is broken if** any of these happens:
- 2027 profit guidance, on management's measure, is below about $70M;
- performance advertising goes above 60 % of revenue for a full year;
- the largest customer cuts its spending sharply.

**Next review:** the fourth-quarter report, expected in February 2027.

## Limits

- Quotes from the earnings call come from a third-party transcript. I could not read the shareholder letter.
- Management plans to spend more in 2027 on brokerage and AI projects that take over a year to pay back. I did not
  adjust for it.
- The model leaves out buybacks. At this multiple they would raise the base return, and waste money in the bear case.
- Growth, margins and multiples are my judgement. The company was chosen because it scored first in the fundamentals
  pool outside the sealed cohorts. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1625278 (`facts.json` holds annual figures with accession numbers):
- 10-Q for the quarter to 2026-09-30: 0001625278-26-000068; results and forecast: 0001625278-26-000069
- 10-K for 2025: 0001625278-26-000014

Earnings call, 2026-11-05: [transcript](https://stockanalysis.com/stocks/nrds/transcripts/726653-q3-2026/)
