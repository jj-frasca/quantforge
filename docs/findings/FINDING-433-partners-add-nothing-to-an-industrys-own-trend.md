# FINDING-433: partners add nothing to an industry's own trend

- **Date** 2026-12-25
- **Session** Claude #453
- **Protocol** [ADR-511](../adr/ADR-511-partners-follow-up.md), frozen in `dfe635ef6` and amended in `c68f06a63`, both before any result
- **Results** [result.json](../evidence/FINDING-433/result.json), run once on July 1927 to October 2026

**Answer: the first supported idea fails its stricter test, and ends here.** On earlier years it did not clearly beat the market. An industry's own rise over the year explains what little it gained.

| | July 1927 to December 1974 | January 1975 to October 2026 |
|---|---|---|
| Industries whose partners rose most, more than the US market a year | +1.4 points (p 0.15) | +3.5 points (p 0.005) |
| Industries that rose most themselves, more than the US market a year | +5.6 points | +4.1 points |
| **What partners add to an industry's own rise** | **−0.2 points (p 0.56)** | **+1.3 points (p 0.07)** |

ADR-511 asked for three things. The idea met only the last:

1. Beat the market from 1927 to 1974, with a p-value of 0.05 or less: **no.**
2. Add something from 1927 to 1974, with a p-value of 0.05 or less: **no.**
3. Add something of any size from 1975 to 2026: yes.

- **FINDING-432 was probably luck, or industry momentum under another name.** That is what 138 tries can produce.
- **Holding the industries that rose most was better in both spans.** This is not a new lead. FINDING-422 tested that family: it did well to 1999, and the rules that went on to later data failed there.

## Limits

- **The two tests are related.** Earlier batches used these same industries before 1975. Only their use with links was new.
- The 1947 table stood in for all years to 1964, and links may have differed in 1927. That could hide a small effect.
- The first run stopped with an error and showed no figure. The amendment changed one industry in one year. It uses the next month's company count from today's file, which may not have been known at the time.
- **The "what partners add" row only describes the data.** It fits the link to own trend on the same years it tests, and its p-value ignores that. Nobody could have held it as an investment.
- The returns are today's revised history.

I will not test other spans, weights or mixtures of partners and own trend on this data. No forward test is set up. The count stays at 138 ideas in 178 settings, with no lead.
