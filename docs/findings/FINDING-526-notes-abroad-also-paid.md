# FINDING-526: notes on top of shares also paid in four other countries, but the trend was not why

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-537](../adr/ADR-537-foreign-notes.md), frozen in `bc0baab6d` before any return of these notes was computed here
- **Results** [result.json](../evidence/FINDING-526/result.json), run once from January 1974 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: the rule passed all four conditions set in advance. It is still not a lead.** US shares, with British, German, Japanese and Canadian notes on top after a
12-month uptrend, earned 1.6 points a year more than US shares alone.

| Condition | Result | Met |
|---|---|---|
| The larger p-value is at or below 0.05 | 0.004 (0.002 for more return) | yes |
| Both halves gain | +2.0 points to May 2000, +1.2 points after | yes |
| At least three of the four countries gain | four of four | yes |
| The trend beats the same average amount held all the time | +0.25 points a year | yes, barely |

| Country | From | Part of the time | Gain a year | Gain a year if always held |
|---|---|---|---|---|
| UK | 1974 | 65 % | +1.0 points | +1.9 points |
| Germany | 1974 | 72 % | +2.3 points | +1.9 points |
| Japan | September 1981 | 82 % | +1.8 points | +1.8 points |
| Canada | February 1987 | 69 % | +1.6 points | +1.7 points |

The gains are after costs. Return for the risk rose from 0.52 to 0.61, and the worst fall was 46 %, against 50 % for shares alone. I recomputed every figure from the raw files with separate code
and got the same.

## What it means

- **The notes paid, not the trend.** Always holding the notes earned slightly more than waiting for an uptrend, in three of the four countries and for the four together (0.3 points a year, well within chance).
  The trend gave a similar gain with fewer notes. That is a weaker claim than the one that passed in ADR-535.
- **It is partly the same event.** The monthly gains had a correlation of 0.54 with those of the US rule. The part that the US rule does not explain was 0.8 points a year (t = 2.5). I computed this
  after the result, so it only describes it.
- **It has lost since 2021:** 1.0 point a year, as in the US. By decade, the gain was 3.1 points from 1984 and 0.6 points from 2014.
- **Yields fell for most of this span.** They cannot fall as far again from today's levels, so I would not expect the same gain ahead.
- **It needs borrowing** worth 100 % of the money, at the bill rate plus 0.5 % a year. Each country's bill rate is an estimate.

## Added later on 2026-12-29: the cost of keeping notes at five years

As in [FINDING-524](FINDING-524-notes-in-trend.md), the test does not count the monthly sale and purchase that keeps the notes at five years. The 0.5 % a year for borrowing covers rolling futures.
With real notes the gain would be about +1.3 points a year at 0.02 % for each trade, and about −0.1 points at 0.1 %. These are sums on the published figures, not a new run. So the gain abroad rests on trading cheaply.

## What comes next

Real prices against the S&P 500, with a bar that counts every idea tried, as ADR-535 said. The rule stays unchanged, and these yields will not be used for another try.
The count stays at 165 ideas in 205 settings, with no lead.
