# ADR-500 — Pre-register a batch of market timing and sizing rules

- **Status** Accepted; frozen before any rule's return was computed
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, FINDING-421

## Context

Joe asked for tests of market regimes and position sizing. The daily hunts test
such rules one stock at a time, on short records, against a huge trial count.
ADR-499 showed a cheaper way: fix a small batch, screen it on old data, and open
the later data once.

## Options considered

1. Compare raw returns with the market. A rule that often holds cash would fail
   even if it carried far less risk.
2. Compare the return left after removing market exposure. A rule can pass that
   and still have a worse ratio of return to risk than the market.
3. Compare Sharpe ratios. A rule with a higher one beats the market at equal
   risk, before the cost of borrowing. Chosen.

## Data

- Ken French's daily and monthly US market returns and Treasury bill rate, and
  his 49 industries, 202610 vintage.
- From FRED: Aaa and Baa bond yields, the 3-month bill, the 10-year Treasury, and
  unemployment without seasonal adjustment. Yields are not revised. I left out
  industrial production and prices, because later revisions would leak in.
- Yields are known at month's end. Unemployment is used one month late.

## The batch

`RULES` in `backend/app/research/lab/timing_batch.py` is the full list: 23 ideas
with 31 settings. `REASONS` says why each might work. Nothing may be added after
this commit. Each month a rule sets the share of money in the
market for the next month, between 0 and 1.5. The rest earns the bill rate.
Borrowing costs the bill rate plus 0.5 % a year. Changes cost 0.1 % of the amount
traded. Before a rule has enough history, or
while a figure is missing, it holds the market. The yield curve rule starts deciding
in 1953 and the unemployment rule in 1949. One unemployment month is missing after 2000.

SHA-256 of every file is in `backend/scripts/timing_batch.py`. Before freezing I
looked only at spans, gaps and the first month each rule can decide.

## Stage 1: screen, July 1931 to December 1999

The statistic is the rule's Sharpe ratio less the market's. Its uncertainty uses
Ledoit and Wolf's influence values (2008) with ADR-499's test and simulated
p-values. The screen is the same: the best setting per family, p at or below
0.01, at most five families.

## Stage 2: confirm once, January 2000 to October 2026

The survivors keep deciding from the French data, and now hold the S&P 500 total
return index. They are compared with that same index. A survivor is a **lead** only if:

1. its Holm-adjusted p-value over the survivors is at or below 0.05;
2. its stage 1 deflated ratio is above 0, counting every setting;
3. the batch's overfitting probability is below 0.5;
4. stage 1 is longer than the minimum track record for that many settings.

Survivors that use only market prices are also run on developed markets outside
the United States from 1990. That result is reported and decides nothing.

If stage 1 passes nobody, stage 2 is not run.

## What a result would mean

- **A lead is not a strategy.** It would earn paper trading under the existing
  rules. It admits nothing.
- **I know the outline of this holdout.** Markets fell hard in 2000 to 2002, 2008,
  2020 and 2022, and I know that trend and volatility rules were praised for some
  of those years. A pass is therefore weaker evidence than for an unknown period.
- Futures or funds would be needed to hold more than 100 %. Taxes are left out.

## Consequences

- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The findings stay.
