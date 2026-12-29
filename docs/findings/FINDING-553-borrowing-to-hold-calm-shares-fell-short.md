# FINDING-553: borrowing to hold calm companies fell short

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-557](../adr/ADR-557-borrowed-calm.md), frozen in `918239f14` before any result of the two ideas was computed here
- **Results** [result.json](../evidence/FINDING-553/result.json), run once from January 2000 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: neither idea is supported.** Both earned more than US shares, but not by enough to rule out chance, and both fell further in the worst times.

| Idea | Gap to US shares a year, after costs | Larger p, adjusted (needed: 0.05) | First half | Second half, from June 2013 | Return for the risk (shares: 0.47) | Worst fall (shares: -50 %) |
|---|---|---|---|---|---|---|
| Calmest fifth by variance | +2.7 points | 0.59 | +5.3 points | **+0.1 points** | 0.51 | -53 % |
| Lowest fifth by beta | +3.4 points | 0.59 | +4.5 points | +2.4 points | 0.55 | -59 % |

- **The gain faded for the calmest companies.** It was near zero after May 2013, and -6.7 points a year since 2021.
- **Low beta did better and held up in both halves**, but its p-value before any adjustment is still 0.29.
- **The loans were large.** On average the ideas held shares worth 174 % and 167 % of the money. A real investor would need a lender who does not call the loan after a fall of more than half.
- These years were new to this project's own tests of calm shares, but not to research. The best-known papers on the subject used data that reach into the first half, so that half is weaker evidence.

I recomputed the gains, halves and returns for risk with separate code and got the same.
I will not try other limits on borrowing, windows or groups on these years.
