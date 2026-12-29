# FINDING-519: no lead from what factories produce

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-530](../adr/ADR-530-output-batch.md), frozen in `c2786fe8e` before any return was compared with this data
- **Results** [result.json](../evidence/FINDING-519/result.json), run once to October 2026

**Answer: none of the three ideas is supported.** Knowing which industries were producing more, or had idle plant, did not help to beat the market by a useful amount.

| Holds the ten industries with | From | More than the US market, a year | p-value | Adjusted for three ideas | First half | Second half | More than the 31 industries |
|---|---|---|---|---|---|---|---|
| the largest rise in output | 1974 | +0.8 points | 0.18 | 0.54 | −0.4 points | +1.9 points | +0.2 points |
| the most idle plant, against their own past | 1977 | 0.0 points | 0.49 | 0.98 | −1.1 points | +1.1 points | −0.4 points |
| output that rose more than the share price | 1974 | −1.8 points | 0.90 | 0.98 | −4.2 points | +0.6 points | −2.3 points |

- **They failed with an advantage.** The Board corrects its figures with later surveys, so the test knew more than an investor did.
- **Share prices were ahead of output.** Buying industries whose output had outrun their shares lost 1.8 points a year. The rule partly buys shares that have lagged, and those tend to keep lagging.
- **The best result came from the group.** All 31 industries held in equal parts beat the market by about 0.5 points a year over the same years.

## Limits

- The capacity file has only 23 groups for the 31 industries.
- A true ratio of 0.3 would have passed less than half the time. The best ratio here was 0.11.

I will not try other spans, pairs or cut-offs on this data. The count is now 148 ideas in 188 settings, with no lead.
