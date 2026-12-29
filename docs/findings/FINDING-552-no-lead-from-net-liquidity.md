# FINDING-552: no lead from "net liquidity"

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-556](../adr/ADR-556-fed-money.md), frozen in `52e2fa570` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-552/result.json), run once from January 2009 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** Holding more shares after the Federal Reserve's net liquidity had risen gained 2.5 points a year, but chance could easily explain that.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +2.5 points | above zero |
| Larger p-value | **0.46** | 0.05 |
| First half | +1.8 points | above zero |
| Second half, from December 2017 | +3.1 points | above zero |
| Return for the risk (shares alone: 0.89) | 0.91 | clearly above 0.89 |
| Worst fall (shares alone: -24.8 %) | **-29.7 %** | |

- **Most of the gain came with more risk.** The return for each unit of risk rose by only 0.02, and the worst fall was deeper than that of shares alone.
- **The record is short.** It holds 214 months and 53 changes of position. The figure became popular because it seemed to follow shares in these same years, so even a pass would have been weak evidence.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
I will not try other windows, sizes or parts of the balance sheet on these years.
