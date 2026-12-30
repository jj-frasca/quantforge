# AZZ (AZZ): 2026-12-23

**View: watch closely; a good business at a full price.** At $126.71 (close of 2026-12-21) the base case returns about 12 % a year for three years,
against an assumed 8 % for the index. If construction stalls and the multiple falls to 14, the return is about −10 % a year. Results are due in early January.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

AZZ dips fabricated steel in molten zinc to stop rust, and paints coils of steel and aluminium. It mostly coats metal that customers own. Its years end in February.

| Year to February | 2024 | 2025 | 2026 | 12 months to August 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,538 | 1,578 | 1,650 | 1,746 |
| Operating profit, $M | 222 | 236 | 265 | 287 |
| Owner earnings, $M (operating cash without joint-venture payouts + after-tax interest − capital spending − stock pay) | 210 | 165 | 189 | 225 |
| Owner earnings, % of revenue | 13.7 | 10.5 | 11.4 | 12.9 |

- **I start from 12.5 %.** AZZ plans $80M to $100M of capital spending this year, against $78M in the last twelve months.
- **A one-off payout is removed.** A joint venture sold its main business and paid AZZ $273M in fiscal 2026. Tax on that gain is still in the 2026
  figure, so 2026 is a little too low.
- **Galvanizing is growing on volume.** Its sales rose 23 % last quarter, with $34.5M of the $43.5M increase from more steel and $6.5M from price.
- **Coil coating is not, yet.** Over six months its volume fell and higher prices did the work. Volume rose in the latest quarter, helped by a new plant in Missouri.
- **The Missouri plant has a safety net.** A customer must pay for about 75 % of its output whether or not it takes it. The plant coats aluminium, including for food and drink cans.
- **Construction brings 58 % of sales.** The company says high interest rates are hurting coil-coating volume.
- **Debt is now small.** It was $500M in August, or 1.3 times profit (EBITDA), down from 3.6 times in fiscal 2022.
- **AZZ raised its forecast in October** to sales of $1,825M to $1,875M for the year to February 2027.
- **It paid more for its own shares.** It bought $20M in the August quarter at $146.71.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +5 % | +8 % |
| Final owner-earnings margin before interest (12.5 % today) | 9.5 % | 13 % | 14.5 % |
| Exit multiple of owner earnings | 12 | 19.2 | 20 |
| Value per share in 2029 | $61 | $179 | $228 |
| **Return a year from $126.71** | **−21.5 %** | **+12.2 %** | **+21.6 %** |
| Highest price today that earns 10 % a year | $46 | $134 | $171 |

**The trend most likely to break the base case** is that construction stalls. Sales then stay flat and the margin falls to 11 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Construction stalls, exit multiple 14 | −9.5 % | $71 |
| Construction stalls, exit multiple 19.2 | +0.3 % | $96 |
| Base business, exit multiple 14 | +1.4 % | $99 |

They are in `inputs-construction.json`, written before either file was run.

- **Starting revenue** of $1,800M is my estimate for calendar 2026, between the last twelve months and the forecast.
- **Base multiple** is the company's own today, after debt and cash. The base return depends on keeping it.
- **Cash** of $13M is $2M plus the $11M book value of what is left in the joint venture.
- **Shares** are 30.3M: August's 29.9M plus my allowance for unvested stock.
- **Interest** is my estimate on the full debt after tax, without the yearly write-off of loan fees, which is not cash.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** coil-coating volume grows for two more quarters and the shares trade near $99. At that price
the base business earns 10 % a year even at a multiple of 14.

**The base case is broken if** any of these happens:
- galvanizing volume falls for two quarters;
- galvanizing profit margin (adjusted EBITDA) drops below 28 %, against 30.7 % last quarter;
- the Missouri plant loses that contract or stays part empty;
- AZZ borrows heavily for another large purchase, as it did in 2022.

**Next review:** early January 2027, with results for the quarter to November. Last year they came on January 7.

**What to compare, added 2026-12-30:** Compare the galvanizing margin with 30.3 % a year ago. It does not dip in winter. See [FINDING-621](../../findings/FINDING-621-what-to-compare-in-january.md).

## Limits

- One point of margin changes the 2029 value by about $15 a share.
- The filings I read give no share of sales from data centres, though the company names them as a driver.
- A 2025 tax law lets AZZ defer tax on new plant. That helps cash now and fades later. I did not remove it.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked this page against the August report and the October filings on 2026-12-24. The figures match, and no input changed.

- Cash, debt and the share count come from the same quarter.
- The company still expects $80M to $100M of capital spending, as this page assumes.
- **The margin is above its past.** I assume 13 %, against a five-year average of 10.8 % without the joint-venture payout. If the margin ends
  halfway back, the base case returns 7.9 % a year ([FINDING-416](../../findings/FINDING-416-margins-return-to-average.md)).
- **Construction has already been weak, and AZZ grew through it.** US spending on nonresidential building fell 2 % in the year to August 2026, while AZZ's sales rose 9 %. That spending has been rising again since July, by 2.4 % in
  October. So a mild fall in building need not cause my stress case. The two have only moved together loosely since 2011 (correlation 0.49), partly because AZZ bought and sold businesses, so this is weak support. Data: series TLNRESCONS
  from the [Federal Reserve Bank of St. Louis](https://fred.stlouisfed.org/series/TLNRESCONS), which is not adjusted for prices.

## Sources

SEC EDGAR, CIK 8947 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-08-31: 0000008947-26-000188; 10-Q: 0000008947-26-000187
- 10-K for the year to 2026-02-28: 0000008947-26-000068
- Investor presentation filed 2026-10-26: 0000008947-26-000200
