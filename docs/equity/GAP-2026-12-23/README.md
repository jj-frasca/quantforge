# Gap (GAP): 2026-12-23

**View: watch closely.** At $18.98 (close of 2026-12-21) the base case returns about 11.9 % a year for three years, against an
assumed 8 % for the index. Cash is about twice the debt, so a bad outcome costs less here than at Bath & Body Works. But
Old Navy, more than half of sales, has stopped growing. If it weakens further, the return is about −5 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Gap owns Old Navy, Gap, Banana Republic and Athleta, with about 2,480 stores of its own. Fiscal years end around the end of January
of the following year.

| | FY2023 | FY2024 | FY2025 | Year to October 2026, without one-off receipts |
|---|---|---|---|---|
| Sales, $M | 14,889 | 15,086 | 15,366 | 15,395 |
| Owner earnings before interest, $M (operating cash + after-tax interest − capital spending − stock pay) | 1,087 | 960 | 708 | about 630 |
| Owner earnings before interest, % of sales | 7.3 | 6.4 | 4.6 | 4.1 |

- **One-off receipts hide weaker cash.** This year the company received $536M in tariff refunds and interest, and $313M from a
  card-fee settlement. It gave $50M of that to charity. A screen that counts them shows cash twice as strong as it is.
- **Higher investment explains much of the drop.** Capital spending rises to about $650M this year from $470M. Profit is steadier:
  the company forecasts an adjusted operating margin of 7.2 %, against 7.3 % last year.
- **The company just lowered its forecast.** Sales should be flat for the year, not up 1 % to 1.5 %. Demand was weak in October and early
  November.
- **The brands are moving in different directions.** In the third quarter, sales at existing stores and online rose 9 % at Gap,
  were flat at Old Navy, and fell 3 % at Banana Republic and 15 % at Athleta. A year earlier Old Navy grew 6 %.
- **Tariffs are still a cost.** New tariffs replaced the ones the Supreme Court struck down. The company assumes they rise from about 10 %
  to the high teens for the rest of the fiscal year.
- **The balance sheet is strong.** It holds $2,972M of cash and short-term investments, about $8 a share, against $1,500M of
  notes at under 4 %, due in 2029 and 2031. It also spent $601M this year on buybacks.
- **Old Navy has a new head.** Michael Francis, a marketing executive, replaced Haio Barbeito on November 2, 2026, just before the
  holidays. Old Navy is the brand my stress case worries about.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −3 % | +1 % | +2.5 % |
| Final owner-earnings margin before interest (4.6 % today) | 2.5 % | 5 % | 6.5 % |
| Exit multiple of owner earnings | 5 | 7.6 | 9 |
| Value per share in 2029 | $12 | $27 | $38 |
| **Return a year from $18.98** | **−13.5 %** | **+11.9 %** | **+26.4 %** |
| Highest price today that earns 10 % a year | $9 | $20 | $29 |

**The trend most likely to break the base case** is that Old Navy starts to shrink. Total sales then fall 1.5 % a year and the margin
drops to 3.3 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Old Navy weakens, exit multiple 6 | −5.0 % | $12 |
| Old Navy weakens, exit multiple 7.6 | −1.0 % | $14 |
| Base growth, margin stays at 4.6 % | +9.5 % | $19 |
| Base business, exit multiple 6 | +6.8 % | $17 |
| Base growth, margin stays at last year's 4.1 % in cash (added after the first run) | +6.0 % | $17 |

The first four are in `inputs-old-navy.json`, written before either file was run. The last is in `inputs-cash-margin.json`.

- **The 4.6 % starting margin** is last year's. It also matches this year's profit forecast after tax, with depreciation added back and
  capital spending taken off. Cash for the last twelve months is half a point lower.
- **The base margin gain** counts half of the cash saved if capital spending falls back to the level of depreciation.
- **Base multiple** is the company's own today, after debt and cash.
- **Claims** of $70M in each case are the after-tax cost of $95M that the company has promised to suppliers from its refunds.
- **Shares** are 360M: the company's own count including unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the March report shows Old Navy growing over the holidays, 2027 capital
spending at or below $550M, and an adjusted operating margin forecast of at least 7 %. A price near $14 would also do it, since the
weaker business then earns 10 % if the multiple holds.

**The base case is broken if** any of these happens:
- Old Navy's sales at existing stores fall for two quarters in a row;
- the adjusted operating margin for fiscal 2027 is forecast below 6.5 %;
- capital spending stays above $650M without faster sales;
- the company uses its cash for a large purchase.

**Next review:** March 2027, with holiday results.

## Limits

- Store leases are not counted as debt. The rent is already taken out of operating cash.
- The figures without one-off receipts are mine, with an assumed 25 % tax rate. The company does not publish free cash flow that way.
- One point of margin changes the 2029 value by about $4 a share.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

Added 2026-12-24. No input changed.

- **$303M of its supplier bills sit in a programme that lets a bank pay the supplier early,** about the same as a year ago. If all of it counts as debt, the base case returns 10.7 % a year, not
  11.9 %, and the worst stress case −6.7 % ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)).
- **I had missed a tax reserve of about $381M** from the 2025 annual report. It is money set aside in case tax offices reject positions Gap has taken. The one dispute the report describes,
  over research credits for 2009 to 2013, is about $41M and is in Tax Court. Nobody can say when or how much Gap will pay. If it pays all of it, the base case returns
  10.4 % a year. With those supplier bills counted as debt too, it returns 9.2 %, below my 10 % mark, and the worst stress case −8.9 %.
- **Gap's US sales grow more slowly than US clothing stores as a whole.** They were flat in nine months to October 2026 and rose 1 % in the last quarter. Over the same nine months, sales rose about 6 % at all US clothing stores
  and 10 % at family clothing stores, a group that includes discounters. Data: series MRTSSM4481USN and MRTSSM44814USN from the [Federal Reserve Bank of St. Louis](https://fred.stlouisfed.org/series/MRTSSM44814USN).
- **Corrected 2026-12-24: this does not show that Gap lost market share.** My first version said that Census figures contradict Gap's claim to have gained share. They do not test it. Gap uses Circana data for the
  US over 12 months, by product category, and says that it has not verified that data. Dot found this.

## Sources

SEC EDGAR, CIK 39911 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-31: 0001628280-26-075088; 10-Q: 0001628280-26-075650
- 10-K for the year to 2026-01-31 (tax reserve): 0001628280-26-018573
