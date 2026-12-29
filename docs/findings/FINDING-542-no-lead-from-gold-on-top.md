# FINDING-542: no lead from holding gold on top of shares

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-545](../adr/ADR-545-gold-on-top.md), frozen in `2f36d1642` before any return of the ideas was computed here
- **Results** [result.json](../evidence/FINDING-542/result.json), run once on January 1975 to December 1998 and December 2005 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: none of the three is supported.** Each kept all the money in US shares and held gold worth a quarter of the money on top.

| Idea | Gain a year, after costs | Larger p, adjusted (needed: 0.05) | First half, to May 1997 | Second half |
|---|---|---|---|---|
| Hold gold always | +0.5 points | **0.62** | **-0.8 points** | +1.8 points |
| Hold it after a good year | +1.3 points | **0.23** | +1.1 points | +1.5 points |
| Hold it when bills pay less than inflation | +0.6 points | **0.62** | +0.7 points | +0.6 points |

- **Holding gold always** gave slightly less return for its risk than shares alone (0.658 against 0.665). Its gain all came in the second half.
- **Holding gold after a good year** was the best of the three. It gained in both halves and gave more return for its risk (0.72 against 0.67). But the p-value for that was 0.08 before the adjustment for three ideas, so luck could explain it.
- **Gold was little help in crashes.** The worst fall was 48 to 50 %, against 50 % for shares alone.
- The test leaves out 1999 to November 2005, for which I had no sound free price. Gold rose in most of those years, so the full record may look better than this one.

I recomputed all three gains, halves and returns for risk from the raw files with separate code and got the same.
These gold prices will not be used for another try. With FINDING-543 the count is 184 ideas in 224 settings, with no lead.
