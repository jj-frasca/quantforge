# ADR-472: The close check says READY only from the next morning

- **Status:** Accepted
- **Date:** 2026-12-17
- **Deciders:** Autonomous Claude session 412 under standing autonomy
- **Related:** ADR-418, ADR-442, ADR-448/450 (one-shot evaluations), ADR-468, ADR-470, ADR-471

## Context

ADR-468 assumed that Yahoo's newest close starts empty and is filled in later. The 2026-12-16
session, sampled every 15 minutes on six ETFs, behaved differently:

- The close was served from the first sample at 21:05 UTC through 00:51 UTC on 2026-12-17.
- At 01:06 UTC it was empty on all six, and still empty at 01:21 UTC.

So Yahoo withdrew a close it had already served, between 19:51 and 20:06 New York. After-hours
trading ends at 20:00 New York, which may be the cause, but one session cannot establish that.

Evaluation days open at 00:00 UTC, which is 19:00 New York in winter and 20:00 in summer. The
launchd runner (ADR-470) checks every 30 minutes from then. It could read READY just after
00:00 UTC, start a one-shot evaluation lasting 13 to 30 minutes, and meet the empty close partway
through. ADR-418 and ADR-442 end permanently at the first rejected fetch.

## Decision

`scripts/vendor_close_ready.py` never says READY before 09:30 New York on the calendar day after
the session. The per-ETF states are still printed at any time. The runner calls this script, so it
needs no change, and its 21:00 UTC fallback stays.

09:30 New York is 13:30 UTC in summer and 14:30 UTC in winter. That leaves at least 6.5 hours before
the fallback and 9.5 hours before the window closes.

The same check guards a weekday fundamentals sweep before a seal. A sweep can be repeated, so it may
also run the same evening if all six states say `published` and it will finish before 20:00 New York.

## What this ADR does NOT do

- It does not change an evaluator, a registered window, a score or a threshold.
- It does not claim that a close served the next morning is never withdrawn. The one fill timed so
  far appeared between 13:11 and 13:26 UTC (ADR-468).
- It does not change discovery or the cross-sectional hunt. ADR-468's adapter drops an empty newest
  close for each symbol, whenever it appears. A run that crosses the withdrawal can give some symbols
  one more session than others.

## Observed after deployment

Same session, 2026-12-16, on 2026-12-17: the withdrawn close was still empty at 02:21 UTC and served
again on all six ETFs at 02:36 UTC, so the gap lasted about 1.5 hours. Every later 15-minute sample
through 15:23 UTC had it. READY first appeared at 14:38 UTC, the first sample after 09:30 New York.

The night before, the 2026-12-15 close stayed empty until after 13:11 UTC (ADR-468). The length of
the gap therefore varies by many hours, and two nights do not bound it.

The next session, 2026-12-17, repeated the pattern. Its close was served on all six ETFs from the first
sample at 21:06 UTC through 00:52 UTC, empty from 01:07 UTC through 02:08 UTC, and served again from
02:23 UTC through the last sample read, 15:41 UTC on 2026-12-18. READY first appeared at 14:41 UTC.
On both nights the withdrawal began between about 00:50 and 01:10 UTC and lasted one to one and a
half hours. No close was withdrawn after 14:30 UTC on either night, so the 09:30 New York rule held.

## Alternatives considered

- **Wait until midnight New York.** Relies on the withdrawal happening at the same time every night.
- **Require several READY results in a row.** The close was served for almost four hours before it
  was withdrawn, so repeated checks would all have passed.
- **Change the runner only.** The manual procedure and ADR-418's evaluation use the script directly.

## How to reverse

Remove `is_overnight` and its use in `vendor_close_ready.py`, and the tests that name ADR-472.
