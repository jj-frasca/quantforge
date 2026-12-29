# FINDING-560: no lead from goods in stock or order books

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-563](../adr/ADR-563-lean-stocks.md), frozen in `e400b0c6f` before any result of the ideas was computed here
- **Results** [result.json](../evidence/FINDING-560/result.json), run once from July 1993 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: neither idea is supported.** Both earned more than US shares in both halves and more than their own industries held equally. But the gain for each unit of risk is no more than chance.

| | Lean stocks | Full order books | Needed |
|---|---|---|---|
| Gain a year over US shares, after costs | +1.9 points | +3.2 points | above zero |
| p-value for more return | 0.13 | 0.02 | |
| p-value for more return for the risk | 0.22 | 0.37 | |
| Larger p-value, adjusted for two ideas | **0.43** | **0.43** | 0.05 |
| First half | +2.9 points | +4.8 points | above zero |
| Second half, from March 2010 | +1.0 points | +1.6 points | above zero |
| Return for the risk (US shares: 0.60) | 0.69 | 0.63 | above 0.60 |
| Gain a year over its own industries | +1.1 points | +0.6 points | above zero |
| Deepest fall (US shares: -50 %) | -50 % | -57 % | |

- **Most of the order books' gain has nothing to do with orders.** The 12 makers of lasting goods, held equally, beat US shares by 2.6 points a year. Choosing four of them by their orders added 0.6.
- **Lean stocks came nearer to a real effect:** more than half of its gain is over its own 30 industries. But a gain of that size would need well over a century of data to pass this test.
- **The figures are today's corrected ones,** so an investor at the time would probably have done a little worse.

I recomputed every gain, both halves, the returns for risk and the trading with separate code and got the same.
I will not try other windows, numbers of industries or matches on these years.
