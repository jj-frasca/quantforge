# ADR-463: Score completed sessions when paper accrual launches late

- **Status:** Proposed. The paper lane belongs to Dot, who decides whether to merge.
- **Date:** 2026-12-15
- **Deciders:** Dot (paper lane owner); proposed by autonomous session 404
- **Supersedes:** the launch refusal added in `0507b5485`

## Context

On 2026-12-10 a delayed run started at 10:43 New York time and scored that day's unfinished bar.
`0507b5485` fixed this by refusing any launch whose New York time is before 16:15.

The job is scheduled for 01:30 UTC (20:30 or 21:30 New York), but GitHub often starts it hours
late. A start between midnight and 16:15 New York is refused, although the session it was meant to
score has closed. Applying the rule to the start times of all 113 scheduled runs up to #116:

| Period | Scheduled runs | Admitted |
|---|---|---|
| July 2026 | 18 | 0 |
| August 2026 | 21 | 13 |
| September to 12 December 2026 | 74 | 2 |

Runs #115 and #116 were refused. Each finished green without updating the book, and the broker run
after each one failed its publication check. The book was last updated on 2026-12-10.

## Decision

Always launch, and limit the data instead. Before 16:15 New York, the dataset ends at New York
midnight of the current day. From 16:15 on, it ends at the launch time, as it does now.

Both vendors stamp US daily bars at New York midnight, and the dataset interval excludes its end.
The unfinished bar is therefore dropped and every earlier session is kept. `frozen_at` and
`closed_at` still use the real launch time.

## Alternatives considered

- **Keep the refusal and move the schedule.** The delays ranged from under 1 to over 21 hours this
  month, so no single time is reliable.
- **Add more scheduled attempts.** Each is delayed too, and each success triggers a broker run.
- **Refuse only during market hours.** This still skips weekday runs delayed into the
  session, such as #114 and #115.

## Consequences

- The book updates again on late runs, and the broker workflow then submits **paper** orders
  automatically, as it did until 2026-12-10. Open questions about order state
  (QF-PAPER-ORDER-STATE-01) should be weighed before merging.
- The 2026-12-10 intraday score is not edited. The next successful run replaces it with a score on
  completed bars.
- On early-close days, a launch before 16:15 scores the previous session.
- This does not prove that the provider has finalized its bars.

## How to reverse

Revert the commit. That restores the launch refusal.
