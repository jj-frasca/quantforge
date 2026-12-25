# FINDING-430: no lead from producer prices

- **Date** 2026-12-25
- **Session** Claude #453
- **Protocol** [ADR-508](../adr/ADR-508-producer-price-batch.md), frozen in `30e69b722` before any return was compared with this data
- **Results** [result.json](../evidence/FINDING-430/result.json), run once on January 1964 to October 2026

**Answer: none of the three ideas is supported.** The best one beat the US market by 1.6 points a year after costs, over 63 years. That is still too little to tell from luck.

| Holds the ten industries with | More than the US market, a year | p-value | Adjusted for three ideas | To May 1995 | After | More than all 26 industries |
|---|---|---|---|---|---|---|
| selling prices that most outran material costs | +1.6 points | 0.06 | 0.19 | +2.1 points | +1.1 points | +0.9 points |
| the largest rise in selling prices | +0.8 points | 0.28 | 0.56 | +2.0 points | −0.4 points | +0.1 points |
| the weakest prices over five years | +0.4 points | 0.35 | 0.56 | +0.8 points | 0.0 points | −0.3 points |

- **Wider margins came closest.** It was ahead in both halves and ahead of the other makers of goods. It missed the limit for the p-value.
- **About half of its gain came from the group.** All 26 industries held in equal parts beat the market by 0.7 points a year.
- **Rising selling prices alone added nothing** over the group. If anything matters here, it is price less cost.

## Limits

- The returns are today's revised history, and the prices are the final figures. An investor had neither.
- One material stands for all of an industry's costs. A better measure of costs might show more, but I chose this one before the test and will not try others on this data.
- A true ratio of 0.3 would have passed only about half the time, by simulation. ADR-508 said three times in five, which was too high. The best ratio here was 0.22.

I will not try other spans, pairs or combinations on this data. Only new months, or returns this project has never used, can add evidence for wider margins.
