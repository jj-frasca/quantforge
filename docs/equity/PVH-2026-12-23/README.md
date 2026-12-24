# PVH (PVH): 2026-12-23

**View: worth watching; a fair price if sales stop falling and the savings last.** At $89.01 (close of 2026-12-23) the base case returns about 17 % a year for three years, against an assumed 8 % for the index. If Europe keeps shrinking, the
result is between −9 % and +8 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

PVH owns the Calvin Klein and Tommy Hilfiger clothing brands. Europe, the Middle East and Africa brought in 46 % of sales last quarter. Each business year ends around February 1 of the next calendar year.

| Year | 2023 | 2024 | 2025 | 12 months to November 2026 |
|---|---|---|---|---|
| Revenue, $M | 9,218 | 8,653 | 8,950 | 8,900 |
| Operating profit, $M | 929 | 772 | 231 | 359 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 673 | 528 | 494 | 624 |

- **The low operating profit comes from write-offs.** They were $480M in 2025 and $439M in 2026, for past purchases. They cost no cash.
- **A tariff refund of $107M lifts 2026.** The company expects an adjusted operating margin of about 8.8 % this year. Without the refund it would be about 7.6 %.
- **Europe is shrinking.** Sales there fell 4 % last quarter without currency effects. The Americas grew 5 %, helped by shipments that moved from earlier in the year and by products it used to license out.
- **It is cutting costs again.** It is removing about 4 % of its jobs. It expects savings of at least $100M in 2027 and $150M a year from 2028. It says the 2027 savings will only replace the missing refund.
- **China could still punish it.** China put PVH on a list of "unreliable" companies in February 2025 and has taken no action since. China brought in 6 % of sales and 20 % of profit in 2025.
- **It buys back many shares.** It plans $300M in 2026, about 8 % of its value. Net debt is modest at about $1.5B.
- **The finance chief is new.** Alexis Rollier, from Sephora, was due to start in early September 2026. An interim had covered the role since January.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +0.5 % | +3 % |
| Final owner-earnings margin (6.2 % today) | 4.2 % | 7 % | 8.5 % |
| Exit multiple of owner earnings | 7 | 10.2 | 12 |
| Value per share | $35 | $142 | $229 |
| **Return a year from $89.01** | **−26.9 %** | **+16.9 %** | **+37.1 %** |
| Highest price today that earns 10 % a year | $26 | $107 | $172 |

**The trend most likely to break the base case** is Europe. Total sales fall 2.5 % a year, discounts use up the savings and the margin drops to 5.3 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Europe keeps shrinking, exit multiple 8 | −9.3 % | $49.97 |
| Europe keeps shrinking, exit multiple 10.2 | −0.3 % | $66.32 |
| Base business, exit multiple 8 | +7.5 % | $83.19 |

They are in `inputs-europe.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 44 % of companies with similar margins did as well as this base case over three years, and 37 % did as badly as the
stress case.

- **Starting margin** of 6.2 % is about $552M before interest: expected 2026 adjusted operating profit without the refund, after a 22.5 % tax, plus depreciation, less capital spending. Cash flow without the refund points to about $610M.
- **Job cuts:** I took off $100M for their cost. The company has not published an amount, so this is my estimate.
- **Base multiple** is about the company's own today, after debt.
- **Shares** are 44.2M: 43.7M on November 30, less the rest of the planned buyback, plus an allowance for 1.7M unvested awards. The cash figure is reduced by $150M for that buyback.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** sales in Europe stop falling for two quarters without more discounts, or the price falls to about $83. At that price the base business earns 10 % a year at a multiple of 8.

**The base case is broken if** any of these happens:
- sales in Europe fall more than 3 % in 2027;
- the 2027 forecast for the adjusted operating margin is below 7.5 %;
- China limits its trade or its stores;
- inventory grows faster than sales for two more quarters. It grew 4 % last quarter while sales fell 1 %.

**Next review:** fourth-quarter results and the 2027 forecast around the end of March 2027.

## Limits

- One point of margin changes the value by about $25 a share. A clothing company with thin margins and few shares is very sensitive to this.
- Cash is high after the summer and low before it; I used the November figure.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked debt and the share count against the November report on 2026-12-24. No input changed.

- **A large loan falls due soon.** PVH must repay $681M in its 2027 business year, mostly €600M of notes that cost 3.1 % a year.
  Replacing them at 5 % would cost about $10M more a year after tax, against about $552M of owner earnings. That is small, but it is not in the cases.
- **$409M of its supplier bills sit in a programme that lets a bank pay the supplier early,** up from $363M a year ago. PVH usually has up to 90 days to pay. If all of it counts as debt, the
  base case returns 14.3 % a year and the worst stress case −13.7 % ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)).

## Sources

SEC EDGAR, CIK 78239 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-11-01 and 2026 forecast: 0000078239-26-000063
- 10-Q (cash flow, China, share count): 0000078239-26-000069
- Job cuts and savings plan: 0001213900-26-118427
