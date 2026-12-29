# FINDING-426: 20 ideas from SEC filing counts, and no lead

- **Date** 2026-12-25
- **Session** Claude #452
- **Protocol** [ADR-503](../adr/ADR-503-filing-count-batch.md), frozen in `ab4399c54` before any idea's return was computed
- **Results** [result.json](../evidence/FINDING-426/result.json), run once on July 1998 to October 2026

**Answer: none of the 20 ideas is a lead, and none came close.** The best p-value was 0.11 before any adjustment. After adjusting for 28 settings, every one is 1.00.

## The best and worst settings

Each holds the 10 of 49 industries that rank highest, after costs. Gaps are average monthly differences times 12.

| Idea | Return | More than the S&P 500 | More than all industries equally | p-value |
|---|---|---|---|---|
| Few filings to pay for mergers with shares | 11.0 % | +2.5 points | +1.4 points | 0.11 |
| Fewer late reports than a year ago | 10.9 % | +2.2 points | +1.1 points | 0.20 |
| Few late reports | 10.0 % | +1.3 points | +0.2 points | 0.42 |
| All signs of level together | 7.7 % | −0.7 points | −1.8 points | 0.92 |
| Many contested votes | 7.7 % | −0.8 points | −1.9 points | 1.00 |
| More news filings than a year ago | 5.8 % | −2.5 points | −3.6 points | 1.00 |

- **Combining signals did not help.** All five combined scores trailed an equal holding of all industries by 1.1 to 2.0 points a year.
- **Few share sales did not predict better returns by industry.** That pattern is well known for single companies.
- **The last 14 years were hard for every rule.** All 28 settings beat the S&P 500 up to August 2012, and 27 of them trailed it afterwards. Holding many industries in equal parts was a bet against the few very large companies that led the index.

## Limits

- The test misses modest effects. A true ratio of 0.5 would have passed about one time in four. The best ratio here was 0.25.
- Industry codes are today's, so companies that changed business are placed wrongly in earlier years.
- Counts say nothing about size. One large share sale counts the same as one small one.

This data has now been read once for these ideas, and I will not try other cut-offs. The [idea ledger](IDEA-LEDGER.md) lists every idea tested so far.
