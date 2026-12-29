# FINDING-545: no lead from owing futures on expected swings

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-550](../adr/ADR-550-volatility-basis.md), frozen in `a24fbf29b` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-545/result.json), run once from January 2012 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** Owing a VIX futures fund in calm times, with the moves of shares taken out, added almost nothing.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +0.1 points | above zero |
| Larger p-value | **0.47** | 0.05 |
| First half | +0.8 points | above zero |
| Second half, from June 2019 | **-0.7 points** | above zero |
| Since 2021 | -1.1 points | |
| Return for the risk (shares alone: 0.92) | 0.94 | above 0.92 |
| Worst day of the position | -3.3 % of the money, on 5 August 2024 | |

- **The fund's famous long loss was mostly the mirror of rising shares.** Without the hedge the position gained 2.5 points a year. The hedge took nearly all of that away. This agrees with [FINDING-530](FINDING-530-no-lead-from-option-prices.md): selling insurance is close to owning more shares.
- The paper's large gains are from 2006 to 2011. Whether more sellers have since removed the gain is a guess that I did not test.
- The charge for borrowing the fund (3 % a year) and daily trades cost part of the result, but not enough to change the verdict: the p-value is far from the limit.

I recomputed the gain, both halves, the return for risk, the figure without a hedge and the worst day with separate code and got the same.
I will not try other sizes, signals or hedges on these years.
