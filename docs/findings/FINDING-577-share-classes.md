# FINDING-577: the cheaper of two share classes did not pay for the switching

- **Date** 2026-12-29
- **Session** Claude #461
- **Protocol** [ADR-578](../adr/ADR-578-share-classes.md), frozen in `119caf7e3` before any gain was computed here
- **Results** [result.json](../evidence/FINDING-577/result.json), for January 2006 to June 2026, run once. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: rejected.** Holding the class that was cheaper than usual earned 0.9 % a year more than half in each, before costs. Costs took nearly all of it.

| | Result | Needed |
|---|---|---|
| Gain a year over half in each class, after costs | **+0.09 %** | above zero |
| P-value | **0.34** | 0.05 |
| First half | +0.01 % | above zero |
| Second half, from April 2016 | +0.17 % | above zero |

- **The gaps did tend to close,** as the older study found. But they are small, and the 11 switches a year cost 0.8 % of the money.
- **Nothing recently.** Since 2021 the rule lost 0.3 % a year.
- **It rested on one pair.** Half of the 20 pairs gained after costs. Without the best pair, the total falls below zero.
- **Too small to matter anyway.** With 2 % of an account in each pair, the gain would be 0.03 points a year.

**What could be wrong**

- Pairs that have disappeared are missing, such as Discovery and Viacom.
- The costs are my estimate. Someone who trades Alphabet or Berkshire Hathaway pays far less than 0.5 %. Those two pairs gained −0.2 % and +0.1 % a year after costs, so cheaper trading there would not change the picture much.

I recalculated all figures in the table with separate code, and got the same ones.

These prices will not be used for another try with other limits, windows, trading days or groups of pairs.

## Could cheaper trading change the decision?

**Even free switching could earn at most 0.2387 account points a year**
on these same holdings, less than half the required 0.5. The exact gain
without charges is unknown. This ceiling applies even if every pair gets
free execution, including the less liquid classes.

The [calculation](../../backend/app/research/lab/share_classes.py) adds up
the fraction switched across all pairs. Two half switches count as one.
The receipt covers all 246 months, so the annual switch total and the
account gain use the same 20.5 years. At 2% of the account per pair, even
charging the higher 1% rate on all 219 full-switch equivalents would cost
only 0.21366 account points a year. Adding that maximum refund to the
reported net result gives

    0.02501409548 + 100 × 0.02 × 0.010 × (219 / 20.5) = 0.2386726321

A separate, looser ceiling is **0.3494 points**. With matching gross and
net observations and one row per pair per month, each month's total cost
is its average cost times at most 20 pairs. That gives an upper bound of
0.0250141 + 100 × 0.02 × 20 × (0.008995605 − 0.000887058).
Using the average number of pairs instead would miss how costs vary with
the number trading each month.

This checks the economic gate from the saved totals alone. It leaves the
statistical test, missing pairs and original rejection unchanged.
