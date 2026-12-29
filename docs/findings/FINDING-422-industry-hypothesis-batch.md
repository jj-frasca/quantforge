# FINDING-422: 28 industry ideas, and no lead

- **Date** 2026-12-25
- **Session** Claude #452
- **Protocol** [ADR-499](../adr/ADR-499-industry-hypothesis-batch.md), frozen in `6ca05d6fd` before any strategy return was computed
- **Data** Ken French's 49 industries and market factor, 202610 vintage
- **Results** [screen.json](../evidence/FINDING-422/screen.json), committed in `76b3c0035`, then [confirm.json](../evidence/FINDING-422/confirm.json), run once

**Answer: none of the 28 ideas is a lead.** One idea passed the screen on 1931 to 1999: hold the industries that rose most over the past year. It appeared in five versions. From 2000 to October 2026 none of the five passed the test fixed in advance.

The result is not proof that industry trends are gone. Four of the five still beat the S&P 500 by 3 to 4 points a year after costs. Chance could explain that, once five attempts are counted.

## Stage 2: January 2000 to October 2026

The S&P 500 returned 8.3 % a year with dividends. A lead needs an adjusted p-value of 0.05 or less.

| Setting | Return | More than the S&P 500 | More than all industries equally | p-value, worse of the two | Adjusted for five tries |
|---|---|---|---|---|---|
| Trend, only after rising markets | 12.3 % | +4.2 points | +2.2 points | 0.029 | 0.15 |
| Trend after removing market moves, 60 months | 12.3 % | +4.1 points | +2.1 points | 0.058 | 0.23 |
| Trend, 12 months without the latest | 11.6 % | +3.5 points | +1.6 points | 0.112 | 0.34 |
| Trend divided by its variation, 12 months | 11.2 % | +2.9 points | +1.0 points | 0.226 | 0.45 |
| Share of rising months, 12 months | 8.3 % | +0.2 points | −1.8 points | 0.921 | 0.92 |

- **About half the gap to the S&P 500 is not skill at picking industries.** Holding every industry equally also beat the index. Against that simpler holding the trend rules earned 1 to 2 points more, down from 4 before 2000.
- **I will not rerun this with other settings.** The holdout has been read. New evidence has to come from new months or another market.

## Stage 1: the survivors, July 1931 to December 1999

Figures are yearly, after costs. The market returned 11.6 % a year over the same span. "Return" compounds. The two differences are average monthly gaps times 12, so they do not subtract exactly.

| Setting | Return | More than the market | More than all industries equally | p-value | Deflated Sharpe |
|---|---|---|---|---|---|
| Trend after removing market moves, 60 months | 16.6 % | +4.9 points | +4.0 points | 0.0001 | +0.06 |
| Trend divided by its variation, 12 months | 16.7 % | +4.8 points | +3.9 points | 0.0001 | +0.06 |
| Trend, only after rising markets | 16.6 % | +5.1 points | +4.2 points | 0.0002 | −0.01 |
| Trend, 12 months without the latest | 16.5 % | +4.9 points | +3.9 points | 0.0003 | −0.04 |
| Share of rising months, 12 months | 15.0 % | +3.4 points | +2.4 points | 0.0032 | −0.11 |

- **At most two can become leads.** ADR-499 requires a deflated Sharpe above zero. Three survivors already fail that.
- **The batch does not look overfitted.** The chance that the best setting is below the middle on unseen data is 3 %.
- **The record is long enough.** Stage 1 covers 68.5 years. The survivors need 15 to 27.

## The other 23 families

Three met the 0.01 limit but came after the first five: trends in calm markets, trends over several spans, and yearly patterns. Twenty missed it. Some results are worth knowing:

- **Calm industries did not pay more.** Low volatility and low beta trailed an equal holding of all industries by 1.0 to 1.7 points a year.
- **Buying fallen industries lost.** The deepest drawdowns trailed it by 1.8 points a year.
- **New ideas about capital did not pass.** Industries that raised little new money earned 1.1 to 1.7 points more, with p-values of 0.03 to 0.09. The screen needed 0.01.
- **Yearly patterns are the best idea that is not a trend.** Industries that did well in the same month of the past 10 years earned 2 points more, with a p-value of 0.0075.

## Limits

- These industry portfolios cannot be bought directly, and trading inside each one is not costed.
- Each of five true effects with a ratio of 0.3 would be confirmed only about 20 % of the time (ADR-499). A real but modest effect can fail this test.
- The code counts a missing month for a held industry as 0 %. That gap appears once in the tested span (Rubber, July 1943) and never after 1999.
- The S&P 500 figures came from Yahoo, whose terms I have not cleared for republishing. The monthly series was committed in `e8514faf9` and is now removed from the current files. Its results stay.
- I knew the published work on industry trends before writing the batch.
