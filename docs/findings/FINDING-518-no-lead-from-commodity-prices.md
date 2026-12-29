# FINDING-518: no lead from commodity prices

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-529](../adr/ADR-529-commodity-price-batch.md), frozen in `e7ac205d8` before any return was compared with this data
- **Results** [result.json](../evidence/FINDING-518/result.json), run once to October 2026

**Answer: none of the three ideas is supported.** Industries that had gained from past moves in energy, metal or farm prices did not go on to beat the market by a useful amount.

| Follows the price of | From | More than the US market, a year | p-value | Adjusted for three ideas | First half | Second half | More than all industries |
|---|---|---|---|---|---|---|---|
| farm goods | 1972 | +0.8 points | 0.29 | 0.86 | −0.3 points | +2.0 points | +0.4 points |
| energy | 1984 | +0.2 points | 0.45 | 0.89 | +0.3 points | +0.1 points | +0.1 points |
| metals and minerals | 1972 | −0.7 points | 0.69 | 0.89 | +0.2 points | −1.6 points | −1.1 points |

- **No result comes close.** Weighted by company size, all three trailed the market by 0.8 to 0.9 points a year.
- **Trading cost about 0.7 points a year.** Each portfolio replaced itself about 3.3 times a year. Without costs, farm goods would have been about 1.5 points ahead.

## Limits

- The rule skips the newest month, because the bank publishes it a few days late. An answer that lasts only a few weeks would be missed.
- The indices use today's weights and revised prices.
- A true ratio of 0.3 would have passed less than half the time. The best ratio here was 0.09.

I will not try other indices, spans or delays on this data. The count is now 145 ideas in 185 settings, with no lead.
