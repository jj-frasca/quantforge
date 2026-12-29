# FINDING-527: no lead from holding currencies on top of shares

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-538](../adr/ADR-538-currencies-on-top.md), frozen in `ea93430b7` before any currency return was computed here
- **Results** [result.json](../evidence/FINDING-527/result.json), run once from January 1975 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: none of the three ideas is supported.** Following currency trends came closest, but it earned most of its gain before 2001.

Each idea keeps 100 % of the money in US shares. On top it holds or owes the pound, the mark or euro, the yen and the Canadian dollar, worth 100 % of the money together.

| Holds a currency when | Gain a year | p-value, more return | p-value, more return for the risk | Adjusted for three ideas | First half | Second half | Since 2021 |
|---|---|---|---|---|---|---|---|
| its yield is above the US one | +1.4 points | 0.10 | 0.31 | 0.62 | +2.5 points | +0.3 points | +1.6 points |
| it gained over 12 months | +2.4 points | 0.011 | 0.026 | 0.08 | +4.3 points | +0.5 points | −0.3 points |
| yields abroad are higher on average | +1.7 points | 0.09 | 0.36 | 0.62 | +2.2 points | +1.1 points | +3.5 points |

The gain is after costs: 0.1 % of each trade and 0.2 % a year for rolling. The halves meet at the end of November 2000.

- **Trend missed the limit of 0.05.** Even without that miss, a gain that shrank from 4.3 points to 0.5 points a year would be a poor guide to the future. The best-known papers on it used data
  from the years when it paid.
- **Carry and shares fell together.** The two ideas that follow yields made the worst fall deeper: 62 % and 60 %, against 50 % for shares alone.

## Limits

- Government yields stand in for bank rates, and four currencies give few separate bets.
- Shares and currencies together reach 200 % of the money.

I will not try other currencies, lengths or sizes on these rates. The count is now 168 ideas in 208 settings, with no lead.
