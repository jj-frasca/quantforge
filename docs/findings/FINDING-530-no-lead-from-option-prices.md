# FINDING-530: no lead from the prices of options

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-541](../adr/ADR-541-option-prices.md), frozen in `096337736` before any of these ideas' results was computed here
- **Results** [result.json](../evidence/FINDING-530/result.json), run once from September 1996 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: none of the three ideas is supported.** Selling insurance against falls earned a lot more, but only by taking more of the same risk.

| Idea | Gain a year | p-value, more return | p-value, more return for the risk | Adjusted for three ideas | First half | Second half | Since 2021 | Worst fall |
|---|---|---|---|---|---|---|---|---|
| more shares after months of dear insurance | +1.6 points | 0.15 | 0.42 | 0.82 | +2.5 points | +0.7 points | +2.8 points | 50 % |
| puts sold on top of shares, always | +6.1 points | 0.002 | 0.27 | 0.82 | +5.0 points | +7.2 points | +7.0 points | 69 % |
| puts sold only when insurance is dear | +3.9 points | 0.016 | 0.39 | 0.82 | +4.2 points | +3.6 points | +5.5 points | 58 % |

Shares alone had a worst fall of 50 %. The gain is after 0.1 % for each change and 0.5 % a year on borrowed money.

- **Selling puts is close to owning more shares.** The return per unit of risk was 0.60, against 0.57 for shares alone. The gap is within chance.
- **Dear insurance was a weak signal.** It gained less after 2011, and later papers had already reported that it faded.
- This is why the test asks for more return per unit of risk. On return alone, selling puts would have passed.

## Limits

- The put index was worked out backwards before June 2007.
- Monthly data hides how fast a seller of puts can lose money inside a month.

I will not try other signals, windows or sizes on these series. The count is now 174 ideas in 214 settings, with no lead.
