# FINDING-549: countries in the news for danger did not pay more

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-554](../adr/ADR-554-countries-in-danger.md), frozen in `0a87d4989` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-549/result.json), run once from March 1991 to December 2025. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** Shares of countries where news of danger rose most earned less than those of quiet countries, not more.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | **-0.6 points** | above zero |
| Larger p-value | **0.97** | 0.05 |
| First half | **-1.0 points** | above zero |
| Second half, from August 2008 | **-0.2 points** | above zero |
| Return for the risk (shares alone: 0.61) | **0.55** | above 0.61 |

- With [FINDING-548](FINDING-548-no-lead-from-newspaper-counts.md) this is the second test against the idea that investors are paid for holding shares in dangerous times, at least when danger is measured by newspaper articles.
- **The opposite rule is not a finding.** Its gain would be small, and I will not test it on data that suggested it.
- All 16 are rich countries. Places where danger hit hardest, such as Russia, are not in the data.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
I will not try other windows or groups with these counts and countries. The count is now 195 ideas in 235 settings, with no lead.
