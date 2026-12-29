# FINDING-525: no lead from who owns shares

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-536](../adr/ADR-536-share-owners.md), frozen in `ee1323f5a` before any of this data was compared with a return
- **Results** [result.json](../evidence/FINDING-525/result.json), run once from April 1963 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: none of the four ideas is supported.** Each gained in one half of the span and lost in the other.

Each idea holds 150 % of the money in US shares when its measure is low against its own last ten years, and 50 % otherwise. It is compared with holding its own
average share all the time.

| Holds more when | Gain a year | p-value | Adjusted for four ideas | First half | Second half | Since 2004 |
|---|---|---|---|---|---|---|
| little household money is in shares | +0.6 points | 0.62 | 1.0 | +1.4 points | −0.2 points | −0.2 points |
| households have bought little | −1.4 points | 0.93 | 1.0 | +1.0 points | −3.8 points | −5.0 points |
| companies have sold few new shares | −0.4 points | 0.64 | 1.0 | +0.9 points | −1.6 points | −1.5 points |
| brokers have lent little against shares | +1.1 points | 0.20 | 0.81 | −1.2 points | +3.4 points | +4.3 points |

The p-value is the larger of two: against the market, and against the matched share. The gain is after trading costs.

- **Crowded households are not a sell signal here.** Household money in shares has been high for years while shares rose.
- **Low margin loans did best since 2004.** That is one half of one idea in four. It lost before 1995, so I give it no weight.

## Limits

- The figures are today's revised ones.
- All four move with share prices, and they changed only 18 to 34 times.

I will not try other levels, spans or shares on these series. The count is now 165 ideas in 205 settings, with no lead.
