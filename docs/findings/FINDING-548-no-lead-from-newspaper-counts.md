# FINDING-548: no lead from a century of newspaper counts

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-553](../adr/ADR-553-news-timing.md), frozen in `3a7521042` before any return of the ideas was computed here
- **Results** [result.json](../evidence/FINDING-548/result.json), run once from August 1926 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: neither idea is supported.** Holding more shares after months full of worrying news did not pay for its risk.

| Idea | Gain a year, after costs | Larger p, adjusted (needed: 0.05) | First half, to August 1976 | Second half | Return for the risk (shares alone: 0.45) |
|---|---|---|---|---|---|
| More shares after news of danger | **-0.1 points** | 1.00 | +0.3 points | **-0.5 points** | 0.38 |
| More shares after news of policy doubt | +0.7 points | **1.00** | **-0.2 points** | +1.6 points | 0.39 |

- **This test had more data than any other here on news:** 1,203 months. A strong link between worry and later returns would have shown.
- **Policy doubt gained 1.6 points a year after 1976.** That fits the paper that found it in recent decades. The half before 1976 shows the opposite, and even the whole span has a lower return for its risk than shares alone.
- **More worry came with more risk but not with enough more pay.** Both ideas deepened the worst fall, from 84 % to 87 and 89 %.
- Both indexes were built looking back, which should have made them look better, not worse.

I recomputed both gains, all halves and the returns for risk with separate code and got the same.
I will not try other windows, sizes or parts of these indexes on US shares.
