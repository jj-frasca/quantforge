# FINDING-568: industries hurt by scarce workers gained, but not enough to count

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-570](../adr/ADR-570-scarce-workers.md), frozen in `314fac153` before any result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-568/result.json), run once from March 2004 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: not supported.** The idea earned 2.4 points a year more than US shares, with a better return for the risk. The gain is too uneven to rule out luck.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +2.4 points | above zero |
| Larger p-value | **0.28** | 0.05 |
| First half | +2.6 points | above zero |
| Second half, from July 2015 | +2.1 points | above zero |
| Return for the risk (US shares alone: 0.65) | 0.71 | above 0.65 |
| Against all 49 industries held equally | +2.3 points | above zero |

- **Everything but the proof points the right way.** The p-value for more return alone is 0.09. This was one of three ideas frozen on the same industries that day, so both p-values should be read as larger still.
- **The gain comes from the paper's own years.** From January 2013, after the paper's data ends, the idea lost 0.1 points a year. The two halves hide this, because the bad stretch from 2013 to mid-2015 falls into the first half. I computed this split after seeing the result.
- **Costs do not decide it.** Trading took about 0.4 points a year.
- The worst fall was 52 %, against 50 % for US shares.

I recomputed the gain, both halves, returns for risk and turnover with separate code and got the same.
These figures will not be used for another try with other windows, caps or labour data. The rule and its code are fixed in git, so later months could be judged without any new choice. At this size the gain would need decades to prove.
