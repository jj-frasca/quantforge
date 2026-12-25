# FINDING-429: no lead from industry employment data

- **Date** 2026-12-25
- **Session** Claude #453
- **Protocol** [ADR-506](../adr/ADR-506-labour-batch.md), frozen in `a419dcbe9` before any return was compared with this data
- **Results** [result.json](../evidence/FINDING-429/result.json), run once on May 1991 to October 2026

**Answer: none of the three ideas is supported.** Two beat the US market after costs, but by too little to tell from luck.

| Holds the ten industries with | More than the US market, a year | p-value | Adjusted for three ideas | To January 2009 | After |
|---|---|---|---|---|---|
| the slowest hiring | +1.9 points | 0.12 | 0.24 | +0.7 points | +3.1 points |
| the slowest pay growth | +1.5 points | 0.08 | 0.23 | +2.5 points | +0.4 points |
| the fastest growth in hours | −0.6 points | 0.76 | 0.76 | −0.1 points | −1.1 points |

- **Slow hiring and slow pay growth were ahead in both halves.** That is the right direction, but each idea needed an adjusted p-value of 0.05.
- **Holding the same industries in equal parts changes the picture.** Against all industries held equally, slow hiring was 1.1 points ahead and slow pay growth was 0.3 points behind. So the gain from slow pay growth depends on how the industries are weighted.

## Limits

- The employment figures include later revisions, and the returns are today's revised history. An investor had neither. Both could flatter these results.
- A true ratio of 0.3 would have passed only about four times in ten. The best ratio here was 0.21.
- The pairing of industries with employment data is mine, and four of the 49 industries have no match.

I will not combine the two better ideas or try other windows on this data, because the result would suggest the choice. Only new months can add evidence for them.
