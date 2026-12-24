# Oxford Industries (OXM): 2026-12-23

**View: worth watching; the price is low only if profits recover.** At $24.40 (close of 2026-12-23) the base case returns about 19 % a year for three years, against an assumed 8 % for the index, but it needs a much better margin than today's. If the
smaller brands keep shrinking, the result is between −32 % and −25 % a year. In the bear case the shares are worth nothing.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Oxford owns the clothing brands Tommy Bahama, Lilly Pulitzer and Johnny Was, and some smaller ones. It sells mostly through its own shops, restaurants and websites. Each business year ends around February 1 of the next calendar year.

| Year | 2023 | 2024 | 2025 | 12 months to October 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,571 | 1,517 | 1,478 | 1,454 |
| Operating profit, $M | 81 | 119 | −31 | 52 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 156 | 43 | −4 | 83 |

- **Tariff refunds make 2026 look better than it is.** Oxford received $42M of refunds and $1M of interest. It expects earnings of $1.89 to $2.09 a share, of which $2.09 is refunds and interest. Its own adjusted forecast is $0.80 to $1.00.
- **One brand grows and two shrink.** Last quarter Tommy Bahama's sales rose 4 %. Lilly Pulitzer's fell 17 % and Johnny Was fell 19 %. Total sales fell 4 %.
- **Write-offs explain the 2025 loss.** They were $61M in the third quarter of 2025, for Johnny Was and Jack Rogers.
- **Less building work is needed.** Capital spending was $134M in 2024 and $108M in 2025, when it was building a new distribution centre in Georgia. It is $57M over the last 12 months.
- **A savings plan has started.** "Project Catalyst" is still working out what to change. The company has given no savings figure.
- **The dividend looks too high.** It pays $2.80 a share, about 11 % of the price and $42M a year. That is about three times the adjusted earnings it expects. A cut would not change my values, because they count all cash the business makes.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −6 % | +0.5 % | +3 % |
| Final owner-earnings margin (2.4 % today) | 0.5 % | 4 % | 6 % |
| Exit multiple of owner earnings | 6 | 10 | 12 |
| Value per share | $0 | $41 | $81 |
| **Return a year from $24.40** | **−100 %** | **+18.7 %** | **+49.0 %** |
| Highest price today that earns 10 % a year | $0 | $31 | $61 |

**The trend most likely to break the base case** is the smaller brands. Lilly Pulitzer and Johnny Was keep shrinking, and Tommy Bahama can only grow with discounts. Sales fall 4 % a year and the margin drops to 1.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Brands keep shrinking, exit multiple 8 | −31.9 % | $5.78 |
| Brands keep shrinking, exit multiple 10 | −25.3 % | $7.64 |
| Base business, exit multiple 8 | +10.8 % | $24.95 |

They are in `inputs-lilly.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): only 35 % of companies with similar margins did as well as this base case over three years, and 30 % did as badly as the
stress case. The base case is therefore on the hopeful side. The evidence for it is that owner earnings averaged about 4.3 % of sales from 2023 to 2025, even with the new distribution centre. The evidence against it is that sales have fallen every year since 2023.

- **Starting margin** of 2.4 % is about $35M before interest: adjusted operating profit of about $25M after tax in the 2026 forecast, plus depreciation, less about $55M of capital spending. The 12-month cash figure, without the refunds, points to about $44M. I used the lower figure because it follows the company's own forecast.
- **Base multiple** is 10, below the company's own multiple of about 14, because today's profit is low and the base case already counts on a recovery.
- **Debt** is $101M, the average of $86M in October 2026 and $116M in January 2026, because it changes with the seasons.
- **Shares** are 15.6M: 15.0M in December plus 0.6M for unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** sales at Lilly Pulitzer stop falling and the 2027 forecast shows an adjusted profit well above $1.00 a share without refunds.

**The base case is broken if** any of these happens:
- Lilly Pulitzer's sales fall more than 10 % again in the first half of 2027;
- Tommy Bahama's sales fall for two quarters;
- the savings plan has no published target by the middle of 2027;
- debt at the end of January 2027 is above $140M.

**Next review:** fourth-quarter results and the 2027 forecast around the end of March 2027.

## Limits

- One point of margin changes the value by about $11 a share, almost half the price. Small changes in profit decide the result.
- After the first run I corrected the wording of two reasons in `inputs.json`, which misstated past margins. The numbers and results did not change.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 75288 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-31 and 2026 forecast: 0000075288-26-000106
- 10-Q (tariff refunds, write-offs, awards, savings plan): 0000075288-26-000108
- Loan agreement extended to 2031: 0000075288-26-000103
