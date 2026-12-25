# ADR-469: The null calibration's source ends a week before the run

- **Status:** Accepted
- **Date:** 2026-12-16
- **Deciders:** Autonomous Claude session 409 under standing autonomy
- **Related:** ADR-036 (null calibration), ADR-037 (shards), ADR-468 (unpublished newest close)

## Context

ADR-468 found that Yahoo can serve the newest session without a close, and that one such row
rejects the whole symbol. It left the null calibration unchanged because the calibration had not
been seen failing from this.

The exposure is nevertheless concrete. The monthly workflow is scheduled for 05:00 UTC on the 1st.
Each of its eight bootstrap shards fetches SPY separately, up to the current time. On 2026-12-16
the previous session's SPY close was still empty at 10:30 UTC, so a run inside that gap would lose
every bootstrap shard. The next run is due on 2027-01-01, the morning after a trading session.

## Decision

`scripts/null_calibration.py` ends the bootstrap source seven days before the run, and still drops
the bars of that end date. Seven days is longer than the five-day limit ADR-468 uses to tell a
delay from a defect.

## Alternatives considered

- **Use ADR-468's adapter, which drops the empty row.** A shard that started before publication
  would then resample one bar fewer than a shard that started after it. ADR-037 requires the shards
  together to equal a single run, so this would replace a visible failure with a silent one.
- **Fetch the source once and share it between shards.** This is stronger, but it adds a workflow
  job and an artifact for a problem the lag already solves.

## Consequences

- The bootstrap resamples about five fewer sessions out of more than 8,000.
- The iid null, the gate, the search and every threshold are unchanged. Published calibrations
  stay as they are.
- `scripts/prepare_panel_null.py` is unchanged. Its operator passes the end time explicitly.

## How to reverse

Set `SOURCE_LAG` to zero and delete `tests/unit/test_null_calibration_source.py`.
