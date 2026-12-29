# FINDING-546: closed-end funds gained in most Januaries, but too little to count

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-551](../adr/ADR-551-funds-in-january.md), frozen in `2ebae9200` before any January result was computed here
- **Results** [result.json](../evidence/FINDING-546/result.json), run once on the Januaries 2013 to 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported, but the nearest miss of this group.** The idea bought the funds that had lost most by November at the end of December, sold them a month later, and took out the moves of shares and bonds.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +0.4 points | above zero |
| p-value, more return | 0.035 | 0.05 |
| p-value, more return for the risk | **0.14** | 0.05 |
| First half | +0.5 points | above zero |
| Second half, from July 2019 | +0.4 points | above zero |
| Januaries that gained | 10 of 14 | 10 |

- **It met every condition except one.** Half the money for one month a year adds so little that chance could explain the better return for the risk.
- **On the money in the position it earned 0.9 % per January after costs.** The papers found about 2 % before costs in municipal funds.
- **Choosing the losers added little:** 0.25 points per January more than holding all funds. So most of the gain belongs to closed-end funds in general, not to those with the largest losses. That fits the tax story less well.
- Januaries 2016, 2018, 2021 and 2022 lost.

## What comes next

Nothing on these years: I will not try other groups, dates or sizes on them. The plan set January 2027 as a check only for a pass, so no forward record starts either.
Only funds that still exist are included.

I recomputed every January, the gain and the return for risk with separate code and got the same.
