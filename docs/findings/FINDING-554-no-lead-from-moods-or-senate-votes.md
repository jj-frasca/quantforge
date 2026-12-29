# FINDING-554: no lead from full moons, magnetic storms or Senate votes

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-558](../adr/ADR-558-moods-and-votes.md), frozen in `014db94d7` before any result of the ideas was computed here
- **Results** [result.json](../evidence/FINDING-554/result.json), run once from January 2005 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: none of the three is supported.** No idea came close once its risk is counted.

| Idea | Gap to US shares a year, after costs | Larger p, before adjusting | First half | Second half, from December 2015 | Return for the risk (shares: 0.64) | Shares held on average |
|---|---|---|---|---|---|---|
| Away from full moons | -0.4 points | 0.87 | +1.6 points | -2.4 points | 0.55 | 99 % |
| No recent magnetic storm | +4.0 points | 0.61 | +5.5 points | +2.5 points | 0.62 | 135 % |
| Weeks without Senate votes | -0.2 points | 0.54 | -1.4 points | +1.1 points | 0.66 | 82 % |

All three p-values are 1.00 after adjusting for three ideas; 0.05 was needed.

- **The storm idea gained only by borrowing.** Storms are rare, so it held 135 % on average, earned less for its risk than shares alone, and at worst fell 69 %. The plan named this trap in advance.
- **The moon effect did not show up in these years.** The paper's data ended in 2001.
- **Weeks without votes earned about the same as others.** Votes are my own stand-in for "Congress in session", so this does not settle the paper's claim for its own years.

I recomputed all gains, halves and returns for risk with separate code, with full moons from a different formula, and got the same.
I will not try other windows, storm limits or sizes on these years.
