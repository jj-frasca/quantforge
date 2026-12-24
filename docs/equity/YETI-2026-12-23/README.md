# YETI (YETI): 2026-12-23

**View: watch closely, and wait for proof in cash.** At $32.61 (close of 2026-12-21) the base case returns about
13.3 % a year for three years, against an assumed 8 % for the index. It needs an 8 % to 8.5 % owner-earnings margin. Without
tariff refunds, the last year produced only 5.4 %. If the margin stays there, the return is about −2.5 % a year. It is about
−3 % if demand in the United States stalls.

*Changed the same day: this first said "nearest to attractive so far". A review of the cash figures
([FINDING-408](../../findings/FINDING-408-yeti-cash-margin.md)) showed that the starting margin is not yet proven.*

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

YETI designs premium coolers and drinkware, made by contractors in Asia, Mexico and Poland, and sells them through shops,
its own websites and Amazon.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Sales, $M | 1,659 | 1,830 | 1,869 | 1,957 |
| Owner earnings, $M (operating cash − capital spending − purchased intangibles − stock pay) | 183 | 125 | 105 | 164 |
| Owner earnings, % of sales | 11.0 | 6.9 | 5.6 | 8.4 |

- **The last year includes a windfall.** The Supreme Court struck down one set of import tariffs, and YETI received
  $61M of refunds in cash. Without them, owner earnings would be close to 2025's.
- **A screen misses one regular cost.** The company pays to acquire and defend patents and trademarks every year: $135M
  over 2023 to 2025. Its own "free cash flow" leaves this out.
- **Growth is real but uneven.** Third-quarter sales rose 6 % without recall effects. International sales rose 19 %.
  United States sales rose 3 % on the same basis.
- **Shops are filling the gap.** Sales to retailers rose 19 %, while sales on YETI's own channels fell 6 %, or 3 % without
  recall effects, mainly on its US website and US Amazon. Retail orders can include restocking, which does not repeat.
- **The forecast was cut.** Management now expects 6 % growth in 2026, down from 7 % to 8 %, and says shoppers are more
  selective. Inventory was 22 % higher than a year ago.
- **The 2023 recall is still costing money.** The company recorded about $21M of extra cost for it this year, and now leaves
  that out of its adjusted figures.
- **The balance sheet is sound.** Cash of $74M covers $70M of debt. It bought back $150M of shares in nine months.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −3 % | +5 % | +8 % |
| Final owner-earnings margin before interest (8 % today, normalised) | 5 % | 8.5 % | 10.5 % |
| Exit multiple of owner earnings | 10 | 15.3 | 18 |
| Value per share in 2029 | $17 | $47 | $73 |
| **Return a year from $32.61** | **−20.1 %** | **+13.3 %** | **+30.5 %** |
| Highest price today that earns 10 % a year | $12 | $36 | $54 |

**The trend most likely to break the base case** is stalling demand in the United States:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Sales grow 2 %, margin 7 %, multiple 12 | −3.0 % | $22 |
| The same, multiple stays at 15.3 | +3.7 % | $27 |
| Base case, but the margin stays at 8 % | +11.2 % | $34 |

These cases are in `inputs-demand.json`, written before either file was run.

**The starting margin matters as much.** These cases begin at last year's 5.4 % instead of 8 %, with sales growing 5 % and the
multiple at 15.3:

| Margin in 2029 | Return a year | Price that earns 10 % |
|---|---|---|
| Stays at 5.4 % | −2.5 % | $23 |
| Recovers to 7 % | +5.9 % | $29 |
| Recovers to 8.5 %, as in the base case | +12.7 % | $35 |

They are in `inputs-cash-margin.json`, added after the review.

- **Starting sales** are $1,980M: 2025's sales plus the 6 % growth management forecasts.
- **Normalised margin.** Management's 14.9 % adjusted profit margin, less stock pay, tax and the spending on intangibles,
  gives about 8.5 %. The 2023 to 2025 cash average is 7.7 % with every purchase of patents and trademarks counted, and 9.0 %
  without two large ones. I used 8 %. Last year's 5.4 % was held down by stock-building, which may reverse.
- **Base multiple** is the company's own today, after debt and cash.

## What would change the view

**It becomes attractive if** cash earnings for 2026, without refunds, support a margin near 8 %, the February
report guides to at least 5 % growth in 2027, sales on its own channels stop falling, and inventory grows no faster than sales. A price near $27 would also do it, since the weaker case then earns 10 %
if the multiple holds.

**The base case is broken if** any of these happens:
- United States sales fall for two quarters in a row;
- 2027 profit guidance is below a 14 % adjusted margin;
- new tariffs cost more than price rises recover;
- the recall reserve is raised by another $10M or more.

**Next review:** the fourth-quarter report, expected in February 2027.

## Limits

- September is the low point for cash each year, so the balance used is on the cautious side.
- The base case has the multiple holding at 15.3. A maker of durable goods in a downturn often gets less.
- The model leaves out buybacks.
- Growth, margins and multiples are my judgement. The company was chosen because it scored well in the fundamentals
  pool outside the sealed cohorts and had fallen. The price is a Yahoo close.

## Second check

I read the latest quarterly and annual reports again on 2026-12-24. No input changed.

- **$67M of its supplier bills sit in a programme that lets a bank pay the supplier early**, up from $54M in January and nearly 3 % of market value. If that counts as debt, the base case returns
  12.6 % a year, not 13.3 %, and the weakest stress case −3.9 %, not −3.0 %.
- **Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 44 % of companies with similar margins did as badly as the weakest stress case over three years.

## Sources

SEC EDGAR, CIK 1670592 (`facts.json` holds annual figures with accession numbers):
- 10-Q for the quarter to 2026-10-03: 0001670592-26-000044; results and outlook: 0001670592-26-000043
- 10-K for 2025: 0001670592-26-000013
