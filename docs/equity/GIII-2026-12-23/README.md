# G-III Apparel (GIII): 2026-12-23

**View: worth watching; cheap if its own brands can replace two big licences.** At $26.21 (close of 2026-12-23) the base case returns about 14 % a year for three years, against an assumed 8 % for the index. If the replacement brands grow too slowly, the
result is between −15 % and −10 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

G-III sells clothing to department stores and online. It owns DKNY, Donna Karan and Karl Lagerfeld, and makes clothes under licence for others. Each business year ends on January 31 of the next calendar year.

| Year | 2023 | 2024 | 2025 | 12 months to October 2026 |
|---|---|---|---|---|
| Revenue, $M | 3,098 | 3,181 | 2,957 | 2,794 |
| Operating profit, $M | 283 | 293 | 108 | 142 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 546 | 246 | 240 | 210 |

- **It is losing two big licences.** Calvin Klein and Tommy Hilfiger were 28 % of sales in 2025. Their owner, PVH, is taking them back. The last ones end on December 31, 2026, so about $360M of this year's sales will be gone next year.
- **Its other brands are growing.** Without Marc Jacobs and the two licences, sales rose by "low double digits" last quarter. Total sales fell 6 %.
- **It bought Marc Jacobs.** On September 1, 2026 it paid $46M for the business and $431M for half of the company that owns the brand; $36M of that has come back. In its first two months Marc Jacobs sold $64M of goods and lost $21M, including costs of the purchase.
- **A tariff refund lifts 2026.** G-III received $130M of refunds. It expects earnings of $3.40 to $3.50 a share, but $2.05 to $2.15 on its own adjusted measure.
- **It has become more careful.** In December it warned of weak demand for cold-weather clothes.
- **It is in court with PVH.** Each side says the other broke the licence contracts. No amount is known.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −6 % | +2 % | +6 % |
| Final owner-earnings margin (3.3 % today) | 1 % | 4.5 % | 6.5 % |
| Exit multiple of owner earnings | 6 | 10 | 11 |
| Value per share | $6 | $38 | $66 |
| **Return a year from $26.21** | **−39.8 %** | **+13.5 %** | **+36.1 %** |
| Highest price today that earns 10 % a year | $4 | $29 | $50 |

**The trend most likely to break the base case** is weak replacement sales. Department stores order less, own brands grow too slowly and Marc Jacobs only breaks even. Revenue falls 3 % a year and the margin drops to 2.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Weak replacement, exit multiple 8 | −14.8 % | $12.17 |
| Weak replacement, exit multiple 10 | −10.0 % | $14.37 |
| Base business, exit multiple 8 | +7.1 % | $24.21 |

They are in `inputs-licences.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 42 % of companies with similar margins did as well as this base case over three years, and 35 % did as badly as the
stress case.

- **Starting margin** of 3.3 % is about $92M, the middle of the adjusted profit forecast for this year. Interest is small, and capital spending is close to depreciation. The refund is left out.
- **Base growth** starts by losing about $360M of licence sales and gaining roughly $220M from a full year of Marc Jacobs. Other brands must then grow by about 5 to 8 % a year.
- **Base multiple** is 10, below the company's own multiple of about 12.5 today, because the base case already counts on better margins.
- **Cash** of $270M and debt of $285M are my estimate of an average month. Cash was $407M in January, $529M in July and $171M in October, after the Marc Jacobs purchase and before the holiday money came in.
- **Shares** are 43.5M: 41.7M in December plus an allowance for unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the forecast for next year shows adjusted profit at least as high as this year's without the two licences, or the price falls to about $24. At that price the base business earns 10 % a year at a multiple of 8.

**The base case is broken if** any of these happens:
- total sales forecast for next year is below $2.6B;
- Marc Jacobs loses money for the whole of next year;
- sales of the other brands grow less than 5 % for two quarters;
- a court makes G-III pay PVH a large sum.

**Next review:** fourth-quarter results and the forecast for next year, expected in March 2027.

## Limits

- One point of margin changes the value by about $8 a share, and margins here are thin.
- No single quarter shows what Marc Jacobs earns yet. I assumed it makes about the same margin as the rest by 2029.
- The refund still has to be taxed and may be checked by US customs. I did not take off an amount for that.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.
- Corrected 2026-12-24: operating profit for the 12 months to October was shown as $179M, which was the figure to July. It is
  $142M. The cases start from cash, so they do not change.

## Second check

Added 2026-12-24. No input changed.

- **$158M of its supplier bills sit in a programme that lets a bank pay the supplier early,** up from $131M a year ago. That is 14 % of the company's market value. If all of it counts as debt,
  the base case returns 9.8 % a year, not 13.5 % ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)).

## Sources

The $360M licence figure comes from a [report on the March 2026 results](https://finance.yahoo.com/news/g-iii-apparel-group-q4-135331999.html).

SEC EDGAR, CIK 821002 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-31 and forecast: 0001104659-26-135408
- 10-Q (Marc Jacobs, tariff refund, licences, PVH lawsuits): 0001104659-26-136291
