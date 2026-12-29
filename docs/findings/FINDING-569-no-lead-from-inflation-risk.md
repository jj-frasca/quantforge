# FINDING-569: no lead from industries that do badly when inflation rises

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-571](../adr/ADR-571-hurt-by-inflation.md), frozen in `6853626b5` before any result of the idea was computed here, and amended in `2e4590bac` after one was seen
- **Results** [result.json](../evidence/FINDING-569/result.json), for September 1931 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: not supported.** The idea earned 0.7 points a year more than US shares over 95 years, but it lost money in the second half and did worse than all industries held equally.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +0.7 points | above zero |
| Larger p-value | **0.71** | 0.05 |
| First half | +2.0 points | above zero |
| Second half, from April 1979 | **-0.6 points** | above zero |
| Return for the risk (US shares alone: 0.48) | **0.45** | above 0.48 |
| Against all industries held equally | **-0.5 points** | above zero |

| Part, computed after seeing the result | Gain a year |
|---|---|
| Before the paper's data, to June 1967 | +2.3 points |
| July 1967 to December 2001, when the paper finds the pay | +1.0 points |
| From January 2002, when the paper finds the opposite | -1.9 points |

- **The pattern follows the paper.** The gain was there before 2002 and turned into a loss after it. That includes 36 early years the paper did not have.
- **It is no use as a rule.** All industries held equally earned 1.2 points more than US shares, more than this idea did. And nobody knows which sign the next years will have.

## The run did not go cleanly

The first registered run stopped without a result. Rubber had no listed company in July 1943, and the comparison with all industries had no return for it. My separate recalculation, started in the same command, printed the idea's result all the same. So I knew it when I made the fix.

The fix touches only the comparison with all industries, because the idea did not hold rubber. The second, complete run gave the same gain, halves and return for risk as that first printout, and the comparison moved by 0.02 points. The idea fails with or without the fix.

The same gap had stopped another test on 2026-12-25. From now on I rehearse each test on made-up returns that have the real table's gaps, before the freeze.

These figures will not be used for another try with other windows, price figures or rules for changing sides.
