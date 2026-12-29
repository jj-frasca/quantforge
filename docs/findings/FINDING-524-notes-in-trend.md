# FINDING-524: holding Treasury notes in an uptrend on top of shares passed its first test

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-535](../adr/ADR-535-bonds-on-top.md), frozen in `5a7cb9e3b` before any return of these notes was computed here
- **Results** [result.json](../evidence/FINDING-524/result.json), run once from July 1962 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: one of the three ideas is supported. It is not a lead.** Keeping all the money in US shares, and adding five-year Treasury notes after they had beaten bills
for 12 months, earned 1.8 points a year more than the market.

| Holds notes on top | Part of the time | Gain a year | p-value, more return | p-value, more return for the risk | Adjusted for three ideas | First half | Second half | Since 2021 |
|---|---|---|---|---|---|---|---|---|
| always | 100 % | +1.3 points | 0.07 | 0.32 | 0.32 | +1.0 points | +1.6 points | −3.8 points |
| when long yields are higher | 78 % | +1.4 points | 0.03 | 0.11 | 0.23 | +1.2 points | +1.5 points | −2.0 points |
| **in a 12-month uptrend** | 59 % | **+1.8 points** | 0.004 | 0.012 | **0.03** | +1.8 points | +1.7 points | −1.4 points |

- **The gain is after costs:** the bill rate plus 0.5 % a year for borrowing, and 0.1 % for each change. The idea changed 65 times in 64 years.
- **The worst fall was no deeper:** 47 %, against 50 % for the market alone.
- **I recomputed the winning line from the raw files with separate code.** It gave the same gain, halves and time held.

## Why this is not a lead

- **It was one try among many.** This batch brings the count to 161 ideas. The best of 161 worthless ideas would often have a p-value below 0.012. A bar for all of them would be about 0.0003.
- **I knew the broad history of yields.** Following trends in bonds is also a published idea (Moskowitz, Ooi and Pedersen 2012), and their data covers part of this span.
- **It has lost since 2021:** 1.4 points a year. That is short, but it is the newest evidence.
- **The notes are not real trades.** The yields come from a fitted curve, and note futures did not exist before the 1980s.
- **It needs borrowing.** Shares and notes together reach 200 % of the money.

## What comes next

ADR-535 already says what a pass must face: another country's notes, real futures prices, and a test against the S&P 500 that counts every idea tried.
The rule stays unchanged. I will not try other lengths, trends or sizes on US notes. The count is now 161 ideas in 201 settings, with no lead.
