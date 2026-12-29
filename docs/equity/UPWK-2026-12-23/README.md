# Upwork (UPWK): 2026-12-23

**View: not cheap enough for a shrinking business.** At $7.18 (close of 2026-12-21) the base case returns about 4.7 % a
year for three years, against an assumed 8 % for the index. It needs a price near $6 to earn 10 %. Even if revenue
stops falling now, the return is about 8.9 %.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Upwork runs a marketplace where companies hire freelancers, and takes a share of what they spend. The shares were about
$20 a year ago.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 689 | 769 | 788 | 771 |
| Owner earnings, $M (operating cash − capital spending and software − stock pay) | −35 | 71 | 158 | 104 |
| Owner earnings, % of revenue | −5.1 | 9.2 | 20.0 | 13.5 |

- **The marketplace is shrinking, and faster.** Client spending fell 10 % in the third quarter, against 5 % for the nine
  months. Active clients fell 10 %, to 717,000. The filing blames AI replacing some freelance work, changes in search
  engines, and the economy.
- **Higher fees hide part of it.** The marketplace's share of spending rose from 18.9 % to 20.0 %. Revenue still fell 8 %.
- **The fourth quarter looks worse.** The forecast of $169M to $177M is about 13 % below last year, although it
  includes two months of a purchased business.
- **Profit came from cuts.** The company cut about a fifth of its workforce in 2026. Stock pay in the third quarter was
  $9M, half of last year's, which I do not expect to last.
- **Much of the cash is gone.** It repaid $361M of notes in the third quarter and paid $130M for WorkMotion, a German
  employer-of-record business, on 30 October. I count $175M of cash and no debt.
- **The finance chief is leaving** on 1 January 2027. The company says there was no disagreement.
- **Buybacks were expensive.** It bought 8.3M shares at an average of $13.24, and none in the third quarter.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −15 % | −5 % | +3 % |
| Final owner-earnings margin (13 % today, normalised) | 5 % | 13 % | 17 % |
| Exit multiple of owner earnings | 4 | 8.3 | 12 |
| Value per share in 2029 | $3 | $8 | $16 |
| **Return a year from $7.18** | **−25.6 %** | **+4.7 %** | **+30.8 %** |
| Highest price today that earns 10 % a year | $2 | $6 | $12 |

**The trend most likely to break the base case** is client spending continuing to fall 10 % a year:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Revenue falls 10 % a year, margin 10 %, multiple 5 | −12.7 % | $4 |
| The same, multiple stays at 8.3 | −5.4 % | $5 |
| Revenue stops falling, margin 13 % | +8.9 % | $7 |

These cases are in `inputs-volume.json`, written before either file was run.

- **Starting revenue** is $692M: four times the middle of the fourth-quarter forecast.
- **Normalised margin.** The fourth-quarter profit forecast, less depreciation, a normal $14M of stock pay and tax, gives
  about 13 %.
- **Shares** are 128.3M, the diluted average for the third quarter.
- **Base multiple** is the company's own today, after cash.

## What would change the view

**It becomes interesting if** client spending stops falling for two quarters in a row without the purchased business, or
the price drops below about $6 with the decline no worse than 5 % a year.

**The base case is broken if** any of these happens:
- client spending falls more than 10 % in a quarter;
- the marketplace's share of spending falls while client spending is still shrinking;
- the company makes another large purchase.

**Next review:** the fourth-quarter report, expected in February 2027.

## Limits

- I have no figures for WorkMotion's revenue or profit. If it loses money, the margin is too high.
- The $175M of cash is September's balance less the purchase price. It leaves out cash earned since.
- Customers' escrow money, $165M, is not the company's and is not counted.
- Growth, margins and multiples are my judgement. The company was chosen because it scored well in the fundamentals pool
  outside the sealed cohorts. The price is a Yahoo close, and the model leaves out buybacks.

## Sources

SEC EDGAR, CIK 1627475 (`facts.json` holds annual figures with accession numbers):
- 10-Q for the quarter to 2026-09-30: 0001627475-26-000055; results and forecast: 0001627475-26-000053
- Workforce cuts, 2026-05-07: 0001627475-26-000033
- 10-K for 2025: 0001627475-26-000012

## Second check

**I understated the job cuts.** The page says about a fifth of the workforce. The May plan was about 24 %, and on 10 November the company raised it to about 37 %, including cuts at a subsidiary. It should finish in early 2027.

**Bigger cuts can lift profit, but I cannot yet tell by how much.** The company gives no savings figure. If they add 4 points to the final margin and cost another $15M, the base case returns about 11.9 % a year, not 4.7 %. If client spending also keeps revenue falling 10 % a year, it returns 7.2 %.

**The view stays the same.** The cuts could also slow the marketplace further. February's profit forecast for 2027 will be the first real evidence. A price near $6 still earns 10 % without any help from the cuts.

Source: 8-K/A of 2026-11-12, 0001627475-26-000058. No input changed.
