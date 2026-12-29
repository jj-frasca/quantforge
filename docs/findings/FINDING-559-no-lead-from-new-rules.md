# FINDING-559: no lead from industries with few new rules

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-562](../adr/ADR-562-new-rules.md), frozen on master before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-559/result.json), run once from January 2001 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** The ten industries whose own regulators had fallen quietest earned 0.7 points a year more than US shares, which is no more than chance. They earned less than all 29 regulated industries held equally.

| | Result | Needed |
|---|---|---|
| Gain a year over US shares, after costs | +0.7 points | above zero |
| Larger p-value | **0.48** | 0.05 |
| First half | +3.9 points | above zero |
| Second half, from December 2013 | **-2.5 points** | above zero |
| Return for the risk (US shares: 0.54) | 0.55 | above 0.54 |
| Gain a year over all 29 industries | **-0.6 points** | above zero |

- **The small gain came from holding industries in equal parts,** not from the rules. All 29 together beat US shares by 1.3 points a year.
- **A count of rules is a rough measure of their cost.** FINDING-558, on regulators whose duties moved, shows two ways it goes wrong: a rule can only pass duties from one agency to another, and one rule can be counted for two agencies. The table also leaves out the thrift supervisor that was abolished in 2011, so the three banking agencies look busier from then on.

I recomputed the gains, both halves, the return for risk and the trading with separate code and got the same.
I will not try other windows, numbers of industries or pairs of agencies on these years.
