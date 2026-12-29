# FINDING-544: no lead from closed-end funds below the value they own

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-549](../adr/ADR-549-closed-end-fund-discounts.md), frozen in `e1bbb0591` before any return of the ideas was computed here
- **Results** [result.json](../evidence/FINDING-544/result.json), run once from March 2012 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: none of the three is supported.** All three trailed US shares in both halves. The result covers only funds that still exist.

| Idea | Gap to US shares a year, after costs | Larger p, adjusted (needed: 0.05) | First half | Second half, from July 2019 | Against all funds it could choose from |
|---|---|---|---|---|---|
| Share funds with the widest discounts | **-2.0 points** | 1.00 | -2.5 points | -1.5 points | +2.9 points |
| Share funds wider than their own usual | **-2.8 points** | 1.00 | -2.6 points | -2.9 points | +2.1 points |
| All funds wider than usual, hedged, on top | **-0.6 points** | 1.00 | -0.5 points | -0.6 points | +1.3 points |

- **Choosing by discount seems to help, but the funds themselves are a poor place to be.** The chosen funds earned 1.3 to 2.9 points a year more than all funds held equally. That was not enough, because the funds as a group trailed the market by more. Their charges, foreign shares and sold options are likely reasons; I did not test them.
- **The comparison with all funds decides nothing.** The plan fixed it as a side figure, and no p-value was computed for it.
- **The hedged idea is the cleanest check** of whether discounts pay by themselves. It lost 0.6 points a year with only half the money. So even the chosen funds did not earn enough to pay for the hedge, the borrowing and the trades.

## Limits

- **All funds that closed or merged are missing.** [FINDING-541](FINDING-541-closed-end-fund-exits.md) shows why their last quote would not be enough. Many ended at full value, which would have helped a buyer of discounts, so this does not close the idea for a list with all funds.
- I will not try other cut-offs, windows or hedges on these years.
- **A gap in the code changed nothing here.** Codex's FINDING-550 shows that the code did not check for 12 months of discounts in two of the places where the plan asks for it. I counted afterwards, from the frozen tables and without computing a return: all 36,861 eligible months of all funds had the full 12 months, and the chosen funds are the same in all 176 months.

I recomputed all gains, halves and returns for risk from the tables with separate code and got the same.
With FINDING-545 to FINDING-549 the count is 195 ideas in 235 settings, with no lead.
