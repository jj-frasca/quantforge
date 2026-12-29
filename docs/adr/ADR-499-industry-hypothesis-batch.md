# ADR-499 — Pre-register a batch of industry ideas on a century of returns

- **Status** Accepted; frozen before any strategy return was computed
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25
- **Relates to** FINDING-376, FINDING-401, FINDING-421, ADR-498

## Context

FINDING-421 shows that the daily hunts repeat old tests. FINDING-376 shows that
searching thousands of settings hides effects of realistic size. New ideas
therefore need long histories, few settings, and a holdout that is opened once.

Industry returns have never been used in this project. They start in 1926 and
cover every listed company, including those that later failed.

## Options considered

1. Add families to the daily hunt. They would share its huge trial count and
   its holdout, which is read again every day.
2. Test each idea alone. Slow, and it hides how many were tried.
3. Fix one batch of ideas in advance, screen it on old data, and test the few
   survivors once on later data. Chosen.

## Data

- Ken French's 49 industry portfolios and market factor, monthly, 202610 vintage.
  Only returns, firm counts and average firm size are read. The book-value
  sections are not read, because ADR-454 and ADR-480 are still pending.
- S&P 500 total return index (`^SP500TR`), month-end closes.
- SHA-256 of the industry zip `13935b0f…8c1522e`, of the factor zip
  `f1a8f8fb…fa029ba`. Before freezing I looked only at section titles,
  shapes, gaps and the first month each rule can rank. I computed no strategy return.

## The batch

`SETTINGS` in `backend/app/research/lab/industry_batch.py` is the full list: 28
ideas with 46 settings. `REASONS` says why each might work. Nothing may be added after this commit. A new
idea goes into a new batch with its own record.

Each month, a rule ranks the industries on data up to that month's end. It holds
the top 10 of 49 in equal parts for the next month. With fewer than 20 ranked
industries it holds all of them equally. Six settings need so much history that
they start this way, the longest until 1946. Trades cost 0.1 % of the amount traded.

## Stage 1: screen, July 1931 to December 1999

For each setting, take the monthly return after costs, less a comparator. The two
comparators are the market, and all live industries held equally with the same
costs. The second one shows whether the ranking helps, or only the equal weights.

- The test is a one-sided Newey-West t with lag `ceil(1.3 * sqrt(T))`. Its p-value
  comes from simulating the same statistic on 20,000 random normal series
  (FINDING-401's choice of test).
- A setting's p-value is the larger of its two.
- Each family is represented by its setting with the smallest p-value.
- Families at or below 0.01 go through, at most five, smallest first.

Overfitting probability and the deflated Sharpe ratio over all settings are
reported for the returns less the market.

## Stage 2: confirm once, January 2000 to October 2026

The survivors' settings run unchanged. The market is replaced by the S&P 500
total return. The equal-industry comparator stays.

A survivor is a **lead** only if all of these hold:

1. Its Holm-adjusted p-value over the survivors is at or below 0.05. Its own
   p-value is again the larger of its two.
2. Its stage 1 deflated Sharpe ratio is above 0, counting every setting.
3. The batch's overfitting probability is below 0.5.
4. Stage 1 is longer than the minimum track record for that many settings.

If stage 1 passes nobody, stage 2 is not run and the holdout stays unopened. The
script refuses to run stage 2 twice.

## What a result would mean

- **A lead is not a strategy.** These portfolios cannot be bought directly. A lead
  would earn a test on real funds, then paper trading. It admits nothing.
- **A failure is weak evidence.** Take a true yearly active return of half its own
  variation. One survivor like that is confirmed 82 % of the time, and each of five
  about 55 %. At a ratio of 0.3 the figures are 44 % and 20 %.
- **The holdout is not blind to the literature.** I know that several of these
  ideas were published, mostly on data before 2000, and that many weakened after.
  I have not computed any of them on this data.
- The French library is revised over time, so old values are not what an investor
  saw at the time.

## Consequences

- One command per stage. Stage 1 is committed before stage 2 runs.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The findings stay.
