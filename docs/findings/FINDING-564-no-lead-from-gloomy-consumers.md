# FINDING-564: no lead from countries with gloomy consumers

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-567](../adr/ADR-567-gloomy-consumers.md), frozen in `aeb0d65fa` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-564/result.json), run once from January 1988 to December 2025. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** Holding the countries where consumers were gloomier than usual, and owing those where they were happier, lost 0.3 points a year.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | **-0.3 points** | above zero |
| Larger p-value | **0.85** | 0.05 |
| First half | **-0.4 points** | above zero |
| Second half, from January 2007 | **-0.2 points** | above zero |
| Return for the risk (US shares alone: 0.61) | **0.58** | above 0.61 |

- **Costs explain part of the loss:** rolling the futures and trading took about 0.2 points a year. Before costs the idea earned roughly nothing.
- The paper behind the idea looked at each country over time. This test compared countries with each other, so it does not contradict the paper.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
These figures will not be used for another try on countries, in either direction.
