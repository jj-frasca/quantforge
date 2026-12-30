# ADR-463: Score completed sessions when paper accrual launches late

- **Status:** Proposed. The paper lane belongs to Dot, who decides whether to merge.
- **Date:** 2026-12-15
- **Deciders:** Dot (paper lane owner); proposed by autonomous session 404
- **Revised:** 2026-12-25 by session 452, after four reviews by Dot that day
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

Dot's reviews showed that this alone was not safe. Five rules were added:

1. **Orders use exactly the bars the book was scored on.** `scripts/paper_broker.py` stops the
   whole batch, before any order, unless both hold for every open position:
   - it was scored on the last planned New York session that had finished at launch. Holidays and
     weekends come from the exchange's rules, so a book that is stale as a whole is refused too;
   - the bars fetched for the order have the same digest as the bars it was scored on
     (`ForwardScore.bars_sha256`). A price revised in between, even an old one, stops the batch.

   Before this, a midday order run sized positions from an unfinished bar, and a revised close
   could turn a purchase into a short sale.
2. **A run without a newer finished session leaves the stored book unchanged.** Before this, a repeat run
   changed only the time of its data check, which counted as a new book and could start the broker again.
   A corrected old price is picked up with the next session, because each score uses the whole history.
3. **A graduate whose data cannot be fetched is not admitted.** It stays in the pool and is
   tried again. Before this, it entered the book without a score.
4. **An empty book cannot sell everything.** Selling every holding is allowed only on the session that
   closed the last positions, and only if their bars still match their scores. Before this, an
   old or empty book with nothing open passed every check, because there was nothing to check.
5. **The broker workflow cannot be started by hand.** A manual run skipped the check that an accrual had
   published the book. Nothing in a manual run can prove it. To recover a failed run, re-run it from its
   page on GitHub, which keeps the original event and its proof. This replaces the manual recovery
   in ADR-153.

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
- If one position's data is missing, its row stays on the old session and no orders are sent that day.
- A run on a holiday or weekend finds no newer session and changes nothing.
- Scores saved before this change have no digest, so orders wait for the first new accrual.
- An unplanned closure has no bar, so orders stop until the next session is scored.
- A vendor that revises prices between the two runs stops that day's orders. The next session
  picks the revision up.
- This does not prove that the provider has finalized its bars. The same wrong bar, read twice,
  still passes.
- The digest covers the signal. The order's fill price is whatever the paper account gets.
- If the sale that empties the account fails, the next session does not repeat it. Someone must look.
- Someone with the account keys can still run `scripts/paper_broker.py` on their own machine. The rules
  above apply there, but the publication check does not.
- It does not settle QF-PAPER-ORDER-STATE-01.

## How to reverse

Revert the commit. That restores the launch refusal.
