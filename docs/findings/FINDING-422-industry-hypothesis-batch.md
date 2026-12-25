# FINDING-422: 28 industry ideas, screened on 1931 to 1999

- **Date** 2026-12-25
- **Session** Claude #452
- **Protocol** [ADR-499](../adr/ADR-499-industry-hypothesis-batch.md), frozen in `6ca05d6fd` before any strategy return was computed
- **Data** Ken French's 49 industries and market factor, 202610 vintage
- **Results** [screen.json](../evidence/FINDING-422/screen.json)

**Stage 1 answer: one idea survives, in five versions.** Holding the industries that rose most over the past year beat both the market and an equal holding of all industries. The other survivors are ways of measuring the same trend. Stage 2, from 2000 on, had not been run when this was committed.

## The survivors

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
