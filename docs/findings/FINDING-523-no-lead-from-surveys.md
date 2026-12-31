# FINDING-523: no lead from what forecasters and banks say

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-534](../adr/ADR-534-survey-timing.md), frozen in `e3cd22855` before any survey answer was compared with a return
- **Results** [result.json](../evidence/FINDING-523/result.json), run once to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: none of the four ideas is supported.** Doubting forecasters' share-price forecasts did best, but its gain came mostly before 1995.

Each idea holds 150 % of the money in US shares when its condition is true, and 50 % otherwise. It is compared with holding its own average share all the time.

| Holds more when | From | Gain a year | p-value | Adjusted for four ideas | First half | Second half | Since 2004 |
|---|---|---|---|---|---|---|---|
| forecasters expect weak output | 1957 | +0.2 points | 0.43 | 1.0 | −0.2 points | +0.6 points | +0.2 points |
| forecasters expect little from shares | 1962 | +1.4 points | 0.12 | 0.50 | +2.4 points | +0.4 points | −0.9 points |
| forecasters disagree about output | 1957 | −0.5 points | 0.96 | 1.0 | −0.4 points | −0.7 points | +0.1 points |
| more banks ease than tighten loans | 1990 | +0.4 points | 0.48 | 1.0 | +1.8 points | −1.0 points | −0.2 points |

The p-value is the larger of two: against the market, and against the matched share. The gain is after trading costs.

- **Weak forecasts did not pay,** although a paper reported that they did in data to 2003. My rule only used what was known at the time.
- **Loan standards helped to 2008** and hurt after it.
- **Few separate bets:** the choices changed only 22 to 46 times.

## Limits

- The share forecasts before June 1990 were for the S&P industrial index, and the Philadelphia Fed no longer checks them.
- A real effect of one point a year could be missed even over 60 years.

I will not try other questions, spans or shares on these surveys. The count is now 158 ideas in 198 settings, with no lead.

**Correction, 2026-12-31:** contrary to ADR-534, this bank survey series was revised in 2019 for surveys before 1997 ([Federal Reserve Board](https://www.federalreserve.gov/feeds/sloos.html)); the effect on this test is unknown and it was not run again.
