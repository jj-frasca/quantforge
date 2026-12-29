# FINDING-557: no lead from visits to doctors for flu

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-561](../adr/ADR-561-little-flu.md), frozen in `fa019fa46` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-557/result.json), run once from January 2011 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** Holding more shares when flu was no more common than usual added 0.4 points a year, which is no more than chance.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +0.4 points | above zero |
| Larger p-value | **0.40** | 0.05 |
| First half | **-0.7 points** | above zero |
| Second half, from December 2018 | +1.5 points | above zero |
| Return for the risk (shares alone: 0.86) | 0.90 | above 0.86 |

- **The test compares flu with the same week of earlier years,** while the paper used its plain level. So it asks whether unusual flu matters, and leaves winter out.
- The only good half contains March 2020. I knew of that month when I wrote the plan, so I would not lean on the gain even if it were larger.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
I will not try other windows, sizes or regions on these years.
