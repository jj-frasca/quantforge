# FINDING-539: no lead from holding other countries' shares on top

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-546](../adr/ADR-546-countries-on-top.md), frozen in `b0df34e1b` before any return of the ideas was computed here
- **Results** [result.json](../evidence/FINDING-539/result.json), run once from February 1976 to December 2025. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: none of the three is supported.** All three earned more than US shares alone, but none met every condition.

| Idea | Gain a year, after costs | Larger p, adjusted (needed: 0.05) | First half | Second half, from 2001 |
|---|---|---|---|---|
| Hold strong countries, owe weak ones | +1.2 points | 0.043 | +2.4 points | **-0.04 points** |
| Follow each country's own trend | +2.3 points | **0.14** | +3.3 points | +1.3 points |
| Follow the US with a month's delay | +2.3 points | **0.14** | +3.7 points | +1.0 points |

- **Strong against weak countries** passed on its p-value but earned nothing after 2000. The papers that found it used data up to 1994, so the gain was in the years they saw.
- **Each country's own trend** earned more in both halves, but mostly by adding risk: the p-value for return per unit of risk was 0.07 before the adjustment.
- **The delay behind the US** has lost 3.7 points a year since 2021. News now crosses borders within a day.
- Before about 1990 there were no futures for most of these countries, so the best years could not have been earned this way.

I recomputed all three gains and halves from the raw files with separate code and got the same.
These country returns will not be used for another try on the same causes. The count is now 180 ideas in 220 settings, with no lead.
