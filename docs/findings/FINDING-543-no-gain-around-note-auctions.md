# FINDING-543: no gain from ten-year notes around their auctions

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-548](../adr/ADR-548-notes-around-auctions.md), frozen in `89d9a663d` before the idea's result was computed here
- **Results** [result.json](../evidence/FINDING-543/result.json), run once from January 2011 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: not supported.** The idea owed a ten-year note fund for the five trading days up to each auction and held it for the five days after, on top of US shares.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | **-0.1 points** | above zero |
| Larger p-value | **0.88** | 0.05 |
| First half | **-0.4 points** | above zero |
| Second half, from November 2018 | +0.2 points | above zero |
| Return for the risk (shares alone: 0.86) | **0.79** | above 0.86 |
| Worst fall (shares alone: 25 %) | 27 % | |

- The paper that found the pattern used data to 2008, and a later one to 2010. At the paper's strength the plan expected about 3 points a year after costs. Nothing like that is left in this fund.
- Costs and borrowing charges took part of the result. The test cannot say whether a dealer with lower costs would still gain a little.
- The fund holds notes of seven to ten years, so a small effect in the newest ten-year note alone could be missed.

I recomputed the gain, both halves and the return for risk from the raw files with separate code and got the same.
I will not try other windows or maturities on these auctions. With FINDING-542 the count is 184 ideas in 224 settings, with no lead.
