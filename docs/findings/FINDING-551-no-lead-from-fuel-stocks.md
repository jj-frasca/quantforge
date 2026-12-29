# FINDING-551: no lead from low and high stocks of fuel

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-555](../adr/ADR-555-scarce-fuels.md), frozen in `6dd3cfbfb` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-551/result.json), run once from January 2011 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** Holding fuel funds when stocks were low, and owing them when stocks were high, lost money on top of US shares.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | **-3.2 points** | above zero |
| Larger p-value | 0.97 | 0.05 |
| First half | -2.6 points | above zero |
| Second half, from November 2018 | -3.7 points | above zero |
| Since 2021 | +4.0 points | |
| Return for the risk (shares alone: 0.86) | 0.55 | above 0.86 |

- **Costs do not explain it.** They took 1.5 points a year. Before costs the idea still lost 1.7.
- **Both sides lost.** Funds held after low stocks lost 1.0 point a year before costs, and funds owed after high stocks lost 0.7. Only owing natural gas gained clearly (+1.4), and holding it after low stocks lost as much (-1.5). I looked at this split after the result, so it is a description.
- The paper covered 31 commodities to 2010, and this test three fuels after it. So the result does not say that the paper was wrong. It says that these three funds are no way to earn from it.
- The gain since 2021 is one stretch of a losing record, and the plan gives it no weight.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
I will not try other windows, sizes or fuels with these funds on these years.
