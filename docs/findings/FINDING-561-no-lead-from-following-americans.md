# FINDING-561: no lead from the countries whose shares Americans buy

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-564](../adr/ADR-564-follow-americans.md), frozen in `50a518f99` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-561/result.json), run once from January 1981 to April 2023. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** Holding the countries Americans bought, and owing those they sold, added 0.2 points a year. That is no more than chance.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +0.2 points | above zero |
| Larger p-value | **0.48** | 0.05 |
| First half | +0.6 points | above zero |
| Second half, from March 2002 | **-0.3 points** | above zero |
| Return for the risk (US shares alone: 0.516) | 0.516 | above 0.516 |

- **This does not contradict the paper behind the idea.** It measured what Americans owned, and this test measures what they traded. The survey also books a trade where the other side sits, often London.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
These trades will not be used for another try on countries, in either direction.
