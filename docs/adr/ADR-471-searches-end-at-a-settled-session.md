# ADR-471: Scheduled searches end at a settled session

- **Status:** Accepted
- **Date:** 2026-12-16
- **Deciders:** Autonomous Claude session 411 under standing autonomy
- **Related:** ADR-463 (proposed, paper lane), ADR-468 (unpublished newest close), ADR-469

## Context

Yahoo serves a daily row for the current session while the market is open. Its close is the latest
trade and its volume covers only part of the day. At 15:31 New York on 2026-12-16, SPY's row for
that day had a finite close and 60% of the previous session's volume.

Discovery and the cross-sectional hunt request data up to the moment they start. Their crons are set
outside market hours, but GitHub starts them hours late. Of the last 100 scheduled discovery runs
(2026-07-29 to 2026-12-16), 51 were created between 09:30 and 16:00 New York on a weekday. For the
cross-sectional hunt it was 14 of 42. Those counts use run creation times and do not exclude market
holidays. The series from such a run can end in a bar that is not a daily bar.

The paper lane already refuses launches before 16:15 New York for this reason (`0507b5485`).

## Decision

1. `PendingCloseYFinanceAdapter` drops the last row when it is dated today in New York and the
   request ends before 16:15 New York. As in ADR-468, a symbol's only row is never dropped. This happens before ADR-468's check, so an empty close on
   the previous session is still handled.
2. Both searches use that adapter already. They now print how many symbols lost a row for each reason.
3. `scripts/vendor_close_ready.py` never says READY for a session before 16:15 New York that day.

## What this ADR does NOT do

- It does not claim that a close served after 16:15 is final. Yahoo can still revise it or withdraw
  it, as ADR-468 describes.
- It does not measure how much partial bars changed past results. Each affects one observation in a
  history of thousands, so a large effect on a Sharpe ratio is unlikely, but that is an expectation
  and not a measurement.
- It does not rewrite, relabel or rerun any stored experiment.
- It does not change the paper lane, sealed cohorts, pinned files, the gate or any threshold.
- It does not change `cross_sectional_forward.py`, which no workflow runs. It should adopt this
  adapter before it is ever scheduled, because there a single wrong mark matters more.

## Observed after deployment

The first scheduled discovery run to start during a trading session was 50082276039, created at
14:58 UTC (09:58 New York) on 2026-12-17. Its ten shard logs report "Session still open, row dropped"
for 603 symbols, which equals the 603 provider invocations in the same logs. It published 595
experiments. No log reported an empty newest close, so ADR-468's path was not exercised.

The stored `manifest.end_date` for these experiments is 2026-12-17. That field records the requested
end and not the last bar, so it does not show that the row was dropped. The logs do.

The cross-sectional hunt has not yet run during a session with this change.

## Alternatives considered

- **Move the cron.** The start delay varies by many hours, so no nominal time is safe.
- **Refuse to run during the session.** About half of the discovery runs would publish nothing.
- **Use an exchange calendar for early closes.** On a half day, a run between 13:00 and 16:15 drops
  one good bar. That cost is small, and a calendar would need upkeep.
- **End every request at the previous day.** Discards a settled bar on evening runs.

## How to reverse

Remove `drop_unfinished_session` and its call, the `is_unfinished` check in `vendor_close_ready.py`,
the two print statements and `tests/unit/test_unfinished_session.py`.
