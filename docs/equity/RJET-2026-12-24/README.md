# Republic Airways (RJET): 2026-12-24

**View: worth watching near $14 to $18; cheap, but the pilots' contract is about to be set.** At $19.86 (2026-12-24) the base case returns about 7.1 % a year for three years, against an assumed 8 % for the index.
If the big airlines cut regional flying, the loss is 28 % to 40 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Republic flies Embraer jets for United (44 % of revenue), American (35 %) and Delta (19 %). They pay a fixed fee and buy the fuel. It merged with Mesa, a smaller rival, in November 2025.

| $M | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue | 1,429 | 1,474 | 1,676 | 2,116 |
| Operating profit | 135 | 137 | 168 | 210 |
| Net income | 55 | 65 | 76 | 98 |

- **Mesa brought most of the growth.** Revenue rose 34 % last quarter, and flying hours rose 26 %.
- **It raised its forecast.** Adjusted earnings for 2026 should be above $3.30 a share.
- **The merger still costs money.** One-time costs were $30M in nine months. They should fade by early 2028.
- **Pilots are the near risk.** If talks failed, an arbitrator was to start setting the terms of a joint contract in mid-December and continue into 2027. I found no news of the outcome.
- **Contracts need renewing.** Those with Delta, for 57 jets, end between November 2027 and June 2030.
- **Debt is falling.** It is $1,025M, against $290M of cash and securities. It plans to repay about $165M this year.
- **26 new jets are on order** for 2028 to 2030.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | 0 % | +3 % | +4.5 % |
| Owner earnings margin (7.6 % today) | 6 % | 8 % | 9.5 % |
| Price ÷ owner earnings at the end | 8 | 9.5 | 11 |
| Value per share | $10 | $24 | $42 |
| **Return a year from $19.86** | **−21.8 %** | **+7.1 %** | **+28.7 %** |
| Highest price today that earns 10 % a year | $7 | $18 | $32 |

**The trend most likely to break the base case** is the big airlines flying fewer small jets. Sales fall 6 % in three years and the margin falls to 5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Airlines cut regional flying, exit multiple 8 | −40.3 % | $3 |
| Airlines cut regional flying, exit multiple 9.5 | −28.1 % | $6 |
| Base business, exit multiple 8 | −2.3 % | $14 |

They are in `inputs-cuts.json`, written before either file was run.

- **Today's 7.6 %** is adjusted operating profit of about $255M, less $35M of revenue that brings in no cash, after full tax.
- **I set aside $250M** in the base case for merger costs and for new jets above yearly depreciation. This is my estimate.
- **It expects to pay little tax in cash until 2028.** I charge full tax, so the first two years are a little cautious.
- **The shares cost 0.65 times book value.** Book value is mostly jets. It gives some protection that these cases ignore, but only at the price the jets would fetch in a slump.

The [SkyWest page](../SKYW-2026-12-24/README.md#compared-with-republic) compares the two.

## What would change the view

**It becomes attractive if** the pilots' contract is settled, the 2027 forecast shows higher profit, and the price is below $18. Near $14, even a multiple of 8 earns 10 %.

**The base case is broken if** any of these happens:
- the pilots' contract adds more than about $25M a year that partners do not pay for;
- Delta does not renew most of the contracts that end in 2027 and 2028;
- the merger is not finished by mid-2028.

**Next review:** when the pilots' contract is settled, or late February to March 2027, with full-year results.

## Limits

- Three customers bring almost all the revenue. Losing one would break every case here.
- One point of exit multiple moves the value by about $3.90 a share.
- Republic's own accounts in this form cover only three years, so I cannot test its margins against a longer record. In `facts.json` and `margins.json`, the years that end in September belong to Mesa, whose filing number Republic took over. `margins.json` therefore gives no five-year average, and its yearly figures must not be read as Republic's record.

## Sources

SEC EDGAR, CIK 810332 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001628280-26-068028; 10-Q: 0001628280-26-068594; 10-K for 2025: 0001628280-26-019614
- Results call, 2026-10-29 (transcript, stockanalysis.com). Share price: Yahoo close
