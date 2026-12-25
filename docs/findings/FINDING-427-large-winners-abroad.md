# FINDING-427: large winners did not beat their markets outside the US

- **Date** 2026-12-25
- **Session** Claude #452
- **Protocol** [ADR-504](../adr/ADR-504-large-winners-abroad.md), frozen in `614b4dc98` before any foreign return was computed
- **Results** [result.json](../evidence/FINDING-427/result.json), run once on November 1990 to October 2026

**Answer: not supported.** Holding the large companies that rose most over the past year beat their regional markets by 0.6 points a year after costs. That is too small to tell from luck. Since 2012 they have trailed by 0.6 points a year.

| | More than the regional market, a year | p-value | Since January 2012 | More than all large companies |
|---|---|---|---|---|
| **All three regions, the only test** | **+0.6 points** | **0.30** | **−0.6 points** | **+0.7 points** (p 0.29) |
| Europe | +1.4 points | 0.13 | +0.6 points | +1.4 points |
| Japan | −0.5 points | 0.60 | −0.4 points | −0.2 points |
| Asia-Pacific without Japan | +0.9 points | 0.31 | −2.0 points | +0.8 points |

Gaps are average monthly differences times 12, in dollars.

- **Both conditions failed.** The p-value had to be 0.05 or less, and the gap since 2012 had to be positive.
- **Against the US market the rule trailed by 3.4 points a year.** All of it comes from the US market rising more than the others.
- **Europe was the best region.** Its figure decides nothing, and choosing it now would be picking a winner afterwards.

## What this means for the idea

This was the idea that kept passing the first stage on US data to 1999. New markets do not confirm it at the size and cost of a rule that only buys. It is no longer a priority, and ADR-501's US data after 1999 stays unread.

## Limits

- The assumed costs take up to 1.7 points a year. Someone who trades more cheaply would have kept part of that.
- A true ratio of 0.3 would have passed only about half the time. The ratio here was 0.08.
- The test buys the top fifth of large companies, weighted by their value. Studies that also bet against past losers, or that use small companies, ask a different question.
