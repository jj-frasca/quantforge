# ADR-502 — Pre-register a batch of calendar rules

- **Status** Accepted; frozen before any rule's return was computed
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-500, ADR-501, FINDING-424

## Context

Three batches gave no lead. They used monthly data and asked what to hold or when
to hold less. This project has never tested calendar patterns. They can be
planned in advance, need only an index fund, and occur many times a year.

## Options considered

1. Add calendar rules to the daily hunts on single companies. They would share
   that huge trial count.
2. Test each day's return. Simple, but it ignores costs and the months in which
   a pattern failed.
3. Turn each rule into a daily share of money in the market, and judge its
   monthly return after costs with the same test as before. Chosen.

## Data

Ken French's daily US market and Treasury bill returns, 1926 to October 2026,
202610 vintage. The checksum is in `backend/scripts/calendar_batch.py`.

Days are counted on a planned calendar of weekdays and known holidays. Unplanned
closures, Saturday trading before 1952 and a few old holidays are left out of
the count, so some early days are one off. This keeps the rules from using
anything an investor could not know. Before freezing I looked only at spans and
at how often each rule acts.

## The batch

`RULES` in `backend/app/research/lab/calendar_batch.py` is the full list: 26 ideas
with 27 settings. `REASONS` says why each might work. Nothing may be added after
this commit.

On favoured days a rule holds 150 % of its money in the market, and on other days
100 %. Rules that avoid days hold 50 % on them. Rules that split the days hold 150 % or
50 %. The rest earns the bill rate. Borrowing costs the bill rate
plus 0.5 % a year. Each change is made at the close before and costs 0.02 % of
the amount traded. I assume that for index futures or a large index fund today.
Trading cost far more before the 1980s.

**Left out on purpose:** rules that follow or oppose yesterday's market move.
Old index returns continue from one day to the next partly because small
companies' prices were stale. Such a rule would pass on data nobody could trade.
`week_reversal` stays, because this flaw works against it.

## Stage 1: screen, July 1931 to December 1999

The method is ADR-499's, with one changed comparator. A rule must beat:

- the market itself;
- the market held at the rule's own average share. This shows whether the days
  were well chosen, or whether the rule only held more shares.

Each setting takes the larger of its two p-values. At most five families go
through, at or below 0.01.

**New rule:** a survivor that already fails ADR-499's conditions 2 to 4 stops here.
Those are a deflated Sharpe above 0, an overfitting probability below 0.5 and a
long enough record. The script checks this before it opens later data.

## Stage 2: confirm once, January 2000 to October 2026

The market is replaced by the S&P 500's daily total return. A survivor is a **lead**
only if its Holm-adjusted p-value over the remaining survivors is at or below 0.05.

## What a result would mean

- **A lead is not a strategy.** It would earn a check with real fund or futures
  prices, then paper trading. It admits nothing.
- **I know parts of the answer.** Month-end, holiday and Monday patterns were
  published in the 1980s, and I know that several weakened later. A pass by one
  of them in stage 1 is expected. Only stage 2 says anything new.
- Holding 150 % is research only. Taxes are left out, and they would hurt rules
  that trade often.

## Consequences

- The check for hopeless survivors is shared by later batches and the idea ledger.
  Results of earlier batches do not change.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The findings stay.
