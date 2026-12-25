# FINDING-421: The daily hunts repeat old tests

- **Date** 2026-12-25
- **Session** Claude #452
- **Data** The nine daily hunts from December 9 to 24 and the panel hunts of December 20 and 23, read from their commits. Receipts are in [evidence/FINDING-421](../evidence/FINDING-421/).
- **To rebuild** `scripts/research_throughput.py COMMIT` (ADR-498)

**Answer: the hunts test no new ideas.** Each daily run reports 595 new experiments. All 595 repeat a search already on record for the same symbol, with one or a few more days of prices.

## What one run contains

Daily hunt of December 24, commit `b95a53699`:

| Count | Value |
|---|---|
| Strategy families | 34 |
| Families the pool had not seen | **0** |
| Experiments, one for each symbol | 595 |
| Experiments that repeat a known search | **595** |
| Best settings, one for each family and symbol, plus refinements | 20,790 |
| Best settings already seen for that symbol | 20,718 (99.7 %) |
| Settings tested, all added to the trial count | 118,712 |
| Rejected | 594 |
| Graduates | 1, a repeat |
| Symbols requested without a result | 16 of 611 |

The other eight daily runs look the same: no new family, 595 repeats, and at least 99.5 % of best settings seen before. Each panel hunt tests the same 16 strategies and 135 settings on the same 51 stocks.

- **No new strategy has been added since August 20.** That is the last change to the strategy catalog.
- **No new graduate has appeared since August 30.** The pool holds 305 graduate rows, but only 44 different pairs of symbol and strategy.
- **The one daily graduate is already closed.** It is Cooper Companies with `williams_r`. The paper book closed that position on December 8 because its edge had faded. The hunt graduates it again every day.

## Why results fail

Most fail more than one check. On December 24, of 595:

| Check failed | Symbols |
|---|---|
| Deflated Sharpe | 585 |
| Record long enough for the number of trials | 559 |
| Beats holding the same stock | 525 |
| Stable settings | 339 |
| Holdout above zero | 174 |
| Chance of overfitting | 30 |

**Repeating a test also raises the bar.** Every repeat adds to the trial count, and the first two checks get harder as it grows. ADR-062 chose this on purpose, because too high a bar is safer than too low. The cost is that a daily repeat makes a pass less likely without testing anything new. I do not propose lowering any threshold.

## The paper book stopped on December 10

The last scored bar is December 10, although every daily job since then shows as passed. The job skips itself when it starts before 16:15 in New York. GitHub has started it between 01:43 and 15:42, so it has skipped every time.

PR #128 already fixes this by scoring up to the last finished session. I replayed the 13 real start times since December 9 against its rule. It would have scored every session from December 10 to December 24, including the early close on December 24 and the holiday. This checks dates only, not live prices. **It is not merged:** merging restarts automatic paper orders, which is Dot's decision.

## What this means

- More runs of the current catalog will not find anything. The next gain has to come from new hypotheses or new data.
- "Experiments a day" is not a measure of progress. "New families" and "settings not seen before" are.

## Limits

- "Seen before" covers only runs the pool still keeps, about five for each symbol. The true share of repeats can only be higher.
- The records do not hold broker fills, a comparison with the S&P 500, or the reason a symbol gave no result.
- Returns are after a cost of 0.1 % of the amount traded.
