# Helen of Troy (HELE): 2026-12-23

**View: watch; the rejected $37 bid is close to what the base case is worth today.** At $34.21 (close of 2026-12-23) the base case returns about 13 % a year for three years, against an assumed 8 % for the index. It needs profit margins to recover. If beauty sales keep shrinking, holders lose
11 % to 22 % a year, because the company owes $677M.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Helen of Troy sells household and personal-care goods under names such as OXO, Osprey, Hydro Flask, Braun and Revlon.

| Year to February | 2024 | 2025 | 2026 | 12 months to August 2026 |
|---|---|---|---|---|
| Revenue, $M | 2,005 | 1,908 | 1,786 | 1,826 |
| Operating profit, $M | 261 | 143 | −782 | 24 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 236 | 62 | 115 | 128 |

- **There is a bid.** Empower Brands, owned by Spectrum Brands and the investment firm Oaktree, offered $37 a share in cash on October 12, 2026. It had offered $34 in August. The board refused both, and Empower went public on November 4. I found no news since mid-November.
- **Sales have stopped falling.** They rose 2 % last quarter. Home and outdoor goods rose 9 %, but beauty and wellness goods fell 5 %.
- **Profit is well below its past.** The company forecasts adjusted profit before depreciation of $203M to $210M this year, including $10M to $14M from tariff refunds.
- **Tariff refunds are being spent.** It expects about $80M back and plans to put 83 % to 88 % into its brands and staff. If sales do not respond, that money is gone.
- **Debt is falling.** It owes $677M, against $786M in February. Most of the fall came from selling a warehouse for $78M.
- **It wrote off $886M last year** for past purchases. That cost no cash, but it shows how much it overpaid.
- **Its own plan is ambitious.** It expects free cash flow of about $10 a share in five years, against roughly $5 this year.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +1.5 % | +3.5 % |
| Final owner-earnings margin (6.3 % today) | 4 % | 7.5 % | 9.5 % |
| Exit multiple of owner earnings | 8 | 11 | 12 |
| Value per share | $0 | $50 | $84 |
| **Return a year from $34.21** | **−82.6 %** | **+13.4 %** | **+34.7 %** |
| Highest price today that earns 10 % a year | $0 | $37 | $63 |

**The trend most likely to break the base case** is beauty and wellness, half of sales. It keeps shrinking, and the money put into brands brings no growth. Revenue falls 2 % a year and the margin drops to 5.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Beauty keeps shrinking, exit multiple 9 | −21.9 % | $12 |
| Beauty keeps shrinking, exit multiple 11 | −11.1 % | $18 |
| Base business, exit multiple 9 | +3.7 % | $29 |

They are in `inputs-beauty.json`, written before either file was run.

**What this says about the bid:** a buyer at $37 would earn about 10 % a year in the base case. So the offer is fair if margins recover partly, and generous if they do not. It is low only if most of the company's plan works.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 38 % of companies with similar margins did as well as this base case over three years, and 38 % did as badly as the
stress case. The base case is therefore somewhat hopeful. The evidence for it is the company's own past margin, which was about twice today's in the year to February 2024.

- **Starting margin** of 6.3 % is about $115M before interest. Forecast profit before depreciation, less stock pay, capital spending, tax and legal costs, gives $100M to $115M. Forecast free cash flow gives more, because it includes refunds and lower stocks of goods.
- **Base multiple** is 11, below the company's own multiple of 13 today, which rests on low profit.
- **Shares** are 24.5M, the company's own estimate for the second half of its year.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $29, or beauty sales grow for two quarters without help from tariff refunds.

**The base case is broken if** any of these happens:
- beauty and wellness sales fall more than 5 % again in either of the next two quarters;
- net debt is above 3 times adjusted profit before depreciation in February 2027 (the company expects 2.7 or less);
- the forecast for the next year shows lower profit once refunds end;
- Empower withdraws and the shares hold their price only on hope of another bid.

**Next review:** third-quarter results in early January 2027, or any news on the bid.

**What to compare, added 2026-12-30:** The 5 % mark means beauty and wellness sales under $269M. The company's own forecast already allows that, so a miss would break this base case but not its plan. See [FINDING-621](../../findings/FINDING-621-what-to-compare-in-january.md).

## Limits

- The price already contains some hope of a deal. The shares were $29.54 the day before the bid became public. If the bid goes away they could fall back quickly; no case shows that.
- Lawsuits over a personal-care business sold in 2021 are not in the claims, because the company gives no estimate.
- One point of margin changes the value by about $10 a share.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked when the debt falls due on 2026-12-24. No input changed.

- **All of the $677M debt must be repaid or replaced by February 2029, inside the forecast.** About $25M a year is due before then. Cash plus today's earnings up to that date would
  repay about $198M ([FINDING-419](../../findings/FINDING-419-debt-due-inside-the-forecast.md)). The
  company must borrow again, sell something, or accept a bid. That makes the next two years of profit more important than the base return suggests.

## Sources

[Spectrum Brands' statement on the offer](https://investor.spectrumbrands.com/news-releases/news-release-details/empower-brands-announces-proposal-acquire-helen-troy-ltd-3700).

SEC EDGAR, CIK 916789 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-08-31 and forecast: 0000916789-26-000137
- 10-Q (debt, refunds, cash flow): 0000916789-26-000138
- Board's rejection of the bid and five-year plan: 0000916789-26-000141
- Board's second statement: 0000916789-26-000148
- 10-K for the year to 2026-02-28: 0000916789-26-000048
