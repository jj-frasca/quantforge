# ADR-468: A close Yahoo has not published yet costs one row, not the whole symbol

- **Status:** Accepted
- **Date:** 2026-12-16
- **Deciders:** Autonomous Claude session 408 under standing autonomy
- **Trigger:** Daily discovery run 49711503979 failed on all ten shards
- **Related:** ADR-031 (retries), ADR-418/424, ADR-442/444, ADR-448/450 (one-shot evaluations), ADR-465

## Context

Three recent discovery runs published nothing: 48689521320 (2026-12-11), 48912208132 (2026-12-12)
and 49711503979 (2026-12-16). The last one printed row-level diagnostics. Nearly every failed
attempt stopped on a row with a finite open, high, low and volume but a non-finite close and
adjusted close.

We reproduced it on 2026-12-16 at 06:31 UTC. For SPY, AAPL and XOM, Yahoo's row for the
2026-12-15 session had exactly that shape and the three earlier rows were complete. The
normalizer rejects the null, and one rejected row discards the symbol's whole history. Retrying
minutes later meets the same row.

All three failed runs started between 01:21 and 03:37 UTC, the evening after the session. The
first two predate the row-level diagnostics, so attributing them to this cause is an inference
from their timing. How long Yahoo leaves the close empty is not established: a run started at
04:50 UTC on 2026-12-15 succeeded, while the close was still empty at 06:33 UTC on 2026-12-16.

GitHub starts these schedules hours late, so moving the cron time would not avoid the gap.

## Decision

1. **`PendingCloseYFinanceAdapter`** (`app/data/sources/yfinance_pending_close.py`) drops the last
   row when all of these hold: both closes are NaN; open, high and low are finite and positive; the
   row is at most five days older than the request end; and at least one earlier row exists. Every
   other defect is still rejected, including an interior null and two consecutive nulls.
2. **Daily discovery and the cross-sectional hunt use it.** Their series then end one session
   earlier. Discovery prints how many symbols were affected.
3. **`scripts/vendor_close_ready.py YYYY-MM-DD`** reports whether six ETFs have a published close
   for a session. It prints states, never prices.
4. **One-shot evaluations must wait for READY.** ADR-418, ADR-442 and each ADR-448 cohort need the
   session that ends just before their UTC window opens. In ADR-418 and ADR-442 the first rejected
   fetch ends the evaluation permanently. ADR-448 tolerates isolated failures, but a gap that covers
   SPY, or more names than its stale and cash limits allow, also ends as `UNEVALUABLE`. Starting
   early in the UTC day could therefore lose the result. Run the
   probe first and start only after it says READY, while leaving enough of the window to finish.

## What this ADR does NOT do

- It does not change the pinned files `yfinance.py` and `ohlcv.py`, any sealed protocol, or any
  evaluation window. Item 4 only chooses a time inside the registered window.
- It does not fill in, estimate or carry forward a price.
- It does not change the gate, the 25% yield floor, or any threshold.
- It does not change the fundamentals sweep, null calibration or forward-book scripts. They share
  the weakness, but none has been observed failing from it.

## Observed after deployment

**How long the gap lasted, one session (2026-12-16).** Yahoo's close for the 2026-12-15 session was
still empty on all six probe ETFs at 13:11 UTC on 2026-12-16 and published on all six at 13:26 UTC.
That is about 16 hours after the 21:00 UTC close. At the 13:26 check, 40 of 40 sampled discovery
stocks outside sealed cohort 1 also had the close, so the ETFs did not turn ready ahead of the
stocks by more than one 15-minute sampling step.

This is one session, not a distribution. The gap was shorter the night before: the discovery run
started at 04:50 UTC on 2026-12-15 succeeded. On this one observation, an evaluation started at 00:00
UTC would have met the empty close, and the 21:00 UTC fallback would have had about 7.5 hours to spare.

**The close can be withdrawn after it was served (2026-12-17).** The 2026-12-16 close was served from
21:05 to 00:51 UTC and empty from 01:06 UTC. The gap therefore does not start at the session's close.
ADR-472 moves READY to the next morning.

## Alternatives considered

- **End every request at the previous session.** Discards a good bar every day to avoid an
  occasional bad one.
- **Drop every row with a null.** Hides real gaps inside a history.
- **Retry for longer.** The gap can last hours, so a shard would wait without knowing how long.
- **Use the last traded price from the quote metadata.** It is a different field with its own
  adjustment rules, and would mix two sources in one series.

## Consequences

- A run during the gap produces results from data that ends one session earlier.
- READY describes the probes. It does not guarantee that every cohort member has a close.

## How to reverse

Point both scripts back at `YFinanceAdapter`, then delete the module, the probe and
`tests/unit/test_pending_close.py`.
