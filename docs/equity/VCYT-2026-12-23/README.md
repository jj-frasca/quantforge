# Veracyte (VCYT): 2026-12-23

**View: watch; good tests, but the price still needs fast growth.** At $36.37 (close of 2026-12-21) the base case returns about 12 % a year for
three years, against an assumed 8 % for the index. That needs a multiple of 38 to last. At 24 the base case earns nothing, and if prostate testing
stops growing as well the return is about −12 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Veracyte sells gene tests that help doctors decide how to treat prostate cancer (Decipher) and thyroid lumps (Afirma).

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 361 | 446 | 517 | 582 |
| Operating profit, $M | −86 | 16 | 58 | 99 |
| Cash before normal tax, $M (operating cash − capital spending − stock pay) | 1 | 28 | 83 | 110 |
| Same, % of revenue | 0.3 | 6.2 | 16.1 | 19.0 |

- **I start from 11.5 %, not 19 %.** Past losses mean it pays almost no tax ($4M in the last year), and this cash includes interest income.
  I tax the 2026 forecast at 25 % and leave the interest out.
- **The past losses are worth something.** It had $562M of federal losses to use. I count them as $90M of cash.
- **Prostate testing is slowing.** Decipher volume grew 27 % in 2025, then 24 %, 17 % and 12 % in the three quarters of 2026. The company said
  the third quarter fell short of its expectations.
- **Management blames several things.** Treatment guidelines changed for low-risk patients, more of them choose to wait without more tests, and
  image-based tests are drawing attention.
- **2027 will be a slower year.** On the call the company guided to about 10 % more tests, mid-single-digit revenue growth and a margin of
  about 22 % (adjusted EBITDA), against more than 26 % in 2026. It is adding sales staff.
- **Medicare's 2027 prices look safe.** Medicare brings 33 % of revenue. In its preliminary 2027 tables it left Decipher at $3,873 and Afirma at $3,600,
  although it proposed cuts for many other lab tests. I found no final table.
- **It has $370M of cash and short-term investments and no debt,** after paying $150M in September for a bladder-cancer test that it plans to sell from late 2028.
- **It may buy back $100M of stock** over twelve months.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | +3 % | +8 % | +12 % |
| Final owner-earnings margin after normal tax (11.5 % today) | 8 % | 12.5 % | 18 % |
| Exit multiple of owner earnings | 15 | 38.5 | 38 |
| Value per share in 2029 | $16 | $51 | $77 |
| **Return a year from $36.37** | **−23.2 %** | **+11.8 %** | **+28.5 %** |
| Highest price today that earns 10 % a year | $12 | $38 | $58 |

**The trend most likely to break the base case** is that prostate test volume stops growing. Revenue then rises 4 % a year and the margin falls to 9 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Prostate stalls, exit multiple 24 | −12.3 % | $18 |
| Prostate stalls, exit multiple 38.5 | −1.4 % | $26 |
| Base business, exit multiple 24 | −1.5 % | $26 |

They are in `inputs-prostate.json`, written before either file was run.

- **Starting revenue** of $592M is the middle of the company's 2026 forecast.
- **Base multiple** is the company's own today, after cash and tax losses. It is the weakest part of the base case.
- **Cash** of $436M is September's $370M, less $24M still owed for the purchase, plus $90M for the tax losses.
- **Shares** are 84.0M: October's 80.7M plus my allowance for options and unvested stock.
- **Few similar companies did as well as the base case.** It needs yearly owner earnings to reach 1.4 times today's figure in three years. In the past, 32 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).

## What would change the view

**It earns a fresh valuation, and may be attractive, if** Decipher volume grows by at least 12 % for two more quarters while the margin holds, or the
price falls to about $26. At that price the base business earns 10 % a year at a multiple of 24.

**The base case is broken if** any of these happens:
- Decipher volume grows by less than 8 % in any quarter of 2027;
- final Medicare prices for either main test are cut;
- the 2027 margin (adjusted EBITDA) falls below 20 %;
- a treatment guideline ranks an image-based test level with Decipher.

**Next review:** late February 2027, with fourth-quarter results. A jury trial over its thyroid patents is also due in the first quarter. No case includes a win.

## Limits

- One point of margin changes the 2029 value by about $3.60 a share.
- The 2027 guidance comes from a published call transcript, part of which was a summary. I did not hear the call.
- The value of the tax losses is my estimate.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1384101 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001384101-26-000053; 10-Q: 0001384101-26-000055
- Earlier 2026 results: 0001384101-26-000029 and 0001384101-26-000042; purchase of Convergent Genomics: 0001384101-26-000049
- 10-K for 2025: 0001384101-26-000010

Medicare: [reporting page](https://www.cms.gov/medicare/payment/fee-schedules/clinical-laboratory-fee-schedule/clfs-pama-reporting-resources), file
"preliminary medians" dated 2026-09-21, codes 81542 and 81546. Call: [transcript](https://www.tradingkey.com/news/transcripts/262289246-).
