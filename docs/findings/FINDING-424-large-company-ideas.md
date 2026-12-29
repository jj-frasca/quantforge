# FINDING-424: 26 large-company ideas, and no lead

- **Date** 2026-12-25
- **Session** Claude #452
- **Protocol** [ADR-501](../adr/ADR-501-large-company-batch.md), frozen in `74b12afa9` before any idea's return was computed
- **Results** [screen.json](../evidence/FINDING-424/screen.json), run once

**Answer: none of the 26 ideas can become a lead.** Four passed the first limit on 1965 to 1999. All four then failed the allowance for the number of settings tried, which ADR-501 requires.

I did not open the data after 1999. No result there could have changed the answer, and leaving it closed costs nothing.

## The four that passed the first limit

The market returned 12.6 % a year from July 1965 to December 1999. The gaps are average monthly differences times 12, after the assumed costs.

| Idea | Return | More than the market | Ratio | p-value | Ratio after the allowance |
|---|---|---|---|---|---|
| Past-year winners after a rising year, five-year losers after a falling one | 18.6 % | +6.0 points | 0.68 | 0.0003 | −0.16 |
| Past-year winners | 17.5 % | +4.8 points | 0.60 | 0.0033 | −0.24 |
| Half winners, half five-year losers | 16.9 % | +4.1 points | 0.71 | 0.0034 | −0.14 |
| Half winners, half companies with little risk of their own | 14.7 % | +1.7 points | 0.40 | 0.0069 | −0.44 |

- **Why the allowance matters.** The ratio divides the yearly gap by how much it varies. With 31 settings this different from each other, luck alone would give the best one a ratio of about 0.84. The best here was 0.71.
- **All four hold past-year winners.** They are one idea in four forms, and it is a well-known one.

## What failed

- **Leaving out the worst group added nothing.** Dropping losers, volatile shares or high-beta shares gave −0.4 to +0.1 points a year against the market.
- **Steady companies trailed.** The calmest group earned 1.9 points a year less than the market.
- **Following the leading kind of share was too weak.** It added 1.4 points at best, with a p-value of 0.12.
- **Betting on the lagging kinds lost 2 to 3 points a year.**

## Limits

- The allowance is strict because the batch mixed very different ideas. A narrower batch would have faced a lower bar, but I will not split this one after seeing the results.
- Trading inside each group is an assumption, based on published figures for three of the six sorts.
- These portfolios cannot be bought directly.

The next batch checks this allowance automatically before any later data can be opened. The [idea ledger](IDEA-LEDGER.md) lists every idea tested so far.
