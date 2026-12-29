# FINDING-532: notes at the month's end just missed

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-543](../adr/ADR-543-month-end-notes.md), frozen in `358a93d86` before the idea's result was computed here
- **Results** [result.json](../evidence/FINDING-532/result.json), run once from January 2019 to October 2026, all after the paper's data. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported, by a small margin.** A ten-year note fund held on top of US shares for each month's last five trading days earned 2.2 points a year more than shares alone. The larger p-value was
0.069, and the limit was 0.05.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +2.2 points | |
| p-value, more return | 0.031 | 0.05 |
| p-value, more return for the risk | **0.069** | 0.05 |
| First half, to November 2022 | +2.7 points | above zero |
| Second half | +1.7 points | above zero |
| Since January 2021 | +1.5 points | |

- **On all other days the same fund lost 4.4 points a year against bills.** These were bad years for notes, and the last five days still gained. That is the pattern the paper described.
- **It rests on cheap trades.** At 0.1 % a trade instead of 0.02 %, the gain would be 0.3 points a year.
- **The plan warned about this.** With 94 months, the chance of a pass was about 60 % even at the paper's full strength. The miss is not proof that the effect is gone, and it is not a pass either.
- I recomputed the gain and the return per unit of risk from the price table with separate code and got the same.

I will not try other windows or funds on these years. The cause, index funds that must buy longer bonds at each month's end, should also work in other countries. The paper did not look there. That would be a new idea with its own plan and its
own count.

With FINDING-531 the count is now 176 ideas in 216 settings, with no lead.
