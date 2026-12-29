# FINDING-528: the note rule also gained at real prices, but it is not a lead

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-539](../adr/ADR-539-real-note-fund.md), frozen in `a6ac900ad` before the rule's result on this fund was computed
- **Results** [result.json](../evidence/FINDING-528/result.json), run once from November 1992 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: yes, the gain survives real prices. No, it is not a lead.** The S&P 500, with a real Treasury fund on top after a 12-month uptrend, earned 1.7 points a year more than the
S&P 500 alone.

| | Result | Needed | Met |
|---|---|---|---|
| Gain a year, after costs | +1.7 points | | |
| Larger p-value | 0.013 | 0.05 for real prices | yes |
| First half, to October 2009 | +2.5 points | above zero | yes |
| Second half | +0.8 points | above zero | yes |
| Larger p-value, counting all 168 ideas | 0.013 | 0.0003 for a lead | **no** |

- Return for the risk rose from 0.62 to 0.74. The worst fall was 45 %, against 51 % for the S&P 500 alone.
- The fund was held 64 % of the time, with 31 changes in 34 years.
- I recomputed the result from the price table with separate code and got the same.

## What it means

- **The plan said before the run that a lead was unlikely:** about a 4 % chance, even if the gain is real. So the "no" is not evidence against the idea. It says that 34 years cannot settle it.
- **The real fund confirms the prices, not the idea.** These are years that FINDING-524 had already covered.
- **The trend added little again.** Holding the fund all the time gained 1.5 points a year.
- **The recent record is poor.** The gain was 4.9 points a year from 2007 to 2011, about 1 point from 2012 to 2021, and −1.5 points since January 2021.
- **It needs borrowing** worth up to 100 % of the money, at the bill rate plus 0.5 % a year.

**My reading:** the gain looks like the pay for holding government notes, more than a reward for timing them. That is an old idea in portfolio theory. It is not proven here either: always holding
notes did not pass FINDING-524 (0.32 for the return per unit of risk). It should pay when notes yield clearly more than bills. It is a way to take a second risk, not a sign of skill.

## What comes next

- **Nothing more on past US data,** as ADR-539 says. The rule, costs and code are fixed in git, so every month from November 2026 is new evidence without further work.
- **New months will be slow to decide.** At the past rate it would take about 23 years to reach a t-value of 2. A look before the end of 2031 could only describe.
- No paper trade, book or threshold changes. The count stays at 168 ideas in 208 settings, with no lead.
