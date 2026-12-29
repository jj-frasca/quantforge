# FINDING-556: no lead from taxes held back from pay

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-560](../adr/ADR-560-growing-pay.md), frozen in `fa019fa46` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-556/result.json), run once from May 2007 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** Holding more shares when pay taxes grew faster than a quarter ago lost 2.0 points a year.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | **-2.0 points** | above zero |
| Larger p-value | 0.96 | 0.05 |
| First half | -2.1 points | above zero |
| Second half, from February 2017 | -1.9 points | above zero |
| Return for the risk (shares alone: 0.64) | 0.47 | above 0.64 |

- **An early figure on incomes is not an early figure on share prices.** Prices may turn before pay does. That would fit the loss, but I did not test it.
- The reverse rule is not a new idea to try. Its sign would come from this result.
- Tax law changes bend the figure in several years, as the plan says. So the test says little about pay itself.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
I will not try other windows, sizes or taxes on these years.
