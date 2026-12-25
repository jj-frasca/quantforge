# FINDING-432: a year of partners' gains is supported, but is not a lead

- **Date** 2026-12-25
- **Session** Claude #453
- **Protocol** [ADR-510](../adr/ADR-510-linked-industry-batch.md), frozen in `8ed3d214f` before any return was compared with this data
- **Results** [result.json](../evidence/FINDING-432/result.json), run once on January 1975 to October 2026

**Answer: one of the three ideas met every condition set in advance.** Holding the ten industries whose customers and suppliers rose most over a year beat the US market by 3.5 points a year after costs. It is the first of 138 ideas to be supported.

**I do not trust it yet.** Among 138 ideas, luck alone would give at least one result this good nearly half the time. It may also be plain industry momentum, which failed after 2000 in FINDING-422.

| Holds the ten industries whose | More than the US market, a year | p-value | Adjusted for three ideas | 1975 to 2005 | 2006 to October 2026 | More than all 47 industries |
|---|---|---|---|---|---|---|
| customers and suppliers rose most over a year | +3.5 points | 0.005 | 0.014 | +4.7 points | +1.8 points | +2.7 points |
| suppliers rose most last month | +0.2 points | 0.42 | 0.84 | +0.9 points | −0.8 points | −0.6 points |
| customers rose most last month | −0.1 points | 0.53 | 0.84 | +1.2 points | −2.0 points | −0.9 points |

- **The gain shrank by more than half after 2005,** when the published study's data ended.
- **It does not depend only on small industries.** Weighted by market value, it still beat the market by 2.2 points a year.
- **The one-month ideas failed.** Costs took about 1.7 points a year, because these portfolios replace most of what they hold every month. Even without costs they would have gained about 2 points at most.

## What must happen next

ADR-510 asks for a new record with a stricter test. It should answer four questions, with limits set before any new figure is seen:

1. Does it work in the years before 1975, which this test did not use? Tables for 1947, 1958 and 1963 exist.
2. Do partners add anything to an industry's own rise over a year?
3. Does it beat the S&P 500 total return?
4. Does it survive a count of every idea tried?

**The fourth is already answered: no.** By ADR-499's rule for 178 settings, the idea's ratio of 0.47 becomes −0.30. If all the spread among earlier results were luck, it would be +0.09. The rule stands, so this idea cannot become a lead on past data. [ADR-511](../adr/ADR-511-partners-follow-up.md) asks the first two questions, only to decide whether the idea deserves a test on future months. It leaves out the third, because the answer could no longer change anything.

## Limits

- The returns are today's revised history. French's industries cannot be bought directly.
- The links after 1997 are out of date.
- The pairs of industries are my judgement.

No strategy, paper trade or threshold changes because of this result.
