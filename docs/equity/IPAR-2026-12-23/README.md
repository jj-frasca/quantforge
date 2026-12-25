# Interparfums (IPAR): 2026-12-23

**View: not cheap enough.** At $124.63 (close of 2026-12-21) the base case returns about 0.5 % a year for three years, against an
assumed 8 % for the index. The shares have risen 46 % in a year while sales grew 1 %. Licences behind 47 % of sales end within two
years of the end of this forecast.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Interparfums makes and sells perfumes under other companies' names, such as Jimmy Choo, Coach, Montblanc and GUESS. It has little
debt.

| | 2023 | 2024 | 2025 | Year to September 2026, without tariff refunds |
|---|---|---|---|---|
| Revenue, $M | 1,318 | 1,452 | 1,489 | 1,502 |
| Owner earnings, $M (operating cash + after-tax interest − capital spending − licences and brands bought − stock pay) | 54 | 169 | 170 | 229 |
| About 78 % of that, the shareholders' part, % of revenue | 3.2 | 9.1 | 8.9 | 11.9 |

- **A quarter of the French business belongs to others.** Interparfums owns 74 % of the subsidiary that makes about 70 % of sales. Outside
  owners take about 22 % of all profit. A screen that uses whole-company cash misses this and shows a multiple of 16. The real one
  is about 27.
- **Licences end close together.** Montblanc (15 % of sales) runs to December 2030, Coach (15 %) to June 2031, and Jimmy Choo (17 %) to
  December 2031. Coach was renewed in 2025 for only five years. GUESS was renewed to 2048.
- **Some smaller licences are ending.** The company says a few run out at the end of 2026 and 2027.
- **Sales have stalled.** They were flat in the third quarter and up 1 % in nine months. Without currency and new brands, they fell 1 %.
- **Tariff refunds lift 2026 profit.** They add $0.35 to the $4.85 a share the company expects.
- **The 2027 forecast is better:** sales up 6 % to $1.58 billion, and $5.00 a share.
- **It bought more of the French business,** spending $50M to raise its share from 72.5 %.

## Three cases to late 2029

All figures below are the shareholders' part.

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +5 % | +8 % |
| Final owner-earnings margin (9.7 % at the start) | 6.5 % | 10.3 % | 11.5 % |
| Exit multiple of owner earnings | 13 | 20 | 27.5 |
| Value per share in 2029 | $45.10 | $126.60 | $202.90 |
| **Return a year from $124.63** | **−28.7 %** | **+0.5 %** | **+17.6 %** |
| Highest price today that earns 10 % a year | $33.90 | $95.10 | $152.40 |

**The event most likely to break the base case** is that a large brand leaves or asks for a higher royalty. Sales then stall and the
margin drops to 8 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| A large licence is lost or costs more, exit multiple 16 | −16.8 % | $54.00 |
| Base growth, margin of 9 %, exit multiple 20 | −3.7 % | $83.60 |
| Base business at today's own multiple of 27.5 | +10.5 % | $126.20 |

They are in `inputs-licence.json`, written before either file was run.

- **Starting margin** is what the 2026 profit forecast implies without tariff refunds. It is above 2025's 8.9 %, so one case ends
  near that level.
- **Exit multiple** is below today's because of the index's rule on contracts that end near the end of the forecast. Perfume licences
  are often renewed, so I did not value them as ending. The last row shows that this choice decides the result.
- **Cash and debt** are 78 % of the September balances. The company does not say how much of the cash sits in France.
- **Shares** are 32.2M.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** Montblanc, Coach or Jimmy Choo is renewed for ten years or more on similar
terms. A price near $95 would also do it, since the base case then earns 10 %.

**The view is too harsh if** any of these happens:
- sales grow more than 8 % in 2027;
- the shareholders' margin passes 11 % for a full year without one-off receipts;
- the company buys a large brand outright at a fair price.

**Next review:** early March 2027, with full-year results.

## Limits

- I use one share for outside owners in every case. It changes with the mix of French and US profit.
- Cash moves a lot with stock levels, so a single year says little.
- Many sales are in other currencies. I assume no change in exchange rates.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 822663 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001753926-26-002063; 10-Q: 0001753926-26-002061
- 2027 forecast, 2026-11-18: 0001753926-26-002197
- 10-K for 2025, with the licence table: 0001753926-26-000464
