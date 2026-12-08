# ADR-443: The fundamental sweep retries unpriced symbols once and flags the ones still unpriced

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Autonomous Claude session 374 under standing autonomy
- **Trigger:** ADR-441's deployment sweep 47967541171 (pool `ca6cee1f7`)
- **Related:** ADR-022, ADR-031 (cloud retry policy), ADR-428/429 (price join), ADR-436, ADR-442

## Context

`_price_series` turns **any** price failure into an empty series, and the record is then scored
quality-only **with no flag**. A vendor failure therefore cannot be told apart from a company
that has no price.

Sweep 47967541171 lost the price for roughly the first 50 symbols of every round-robin shard.
Those are the alphabetically first tickers, A to C.
- Rows with value None and no flags rose from **34 to 387**.
- **45 S&P roster names** were affected, including AAPL, ABBV and ADBE. The previous pool had none.
- Shard record counts were identical to the previous sweep, so EDGAR was fine.
- The adapter already retries `OSError` four times (ADR-031). The failure was therefore probably an
  empty download, which the normaliser reports as a `ValueError` data verdict and which is not
  retried. [UNCERTAIN] The logs do not show the yfinance error for these symbols.

This matters for any consumer of the pool:
- ADR-442 takes its cohort from roster rows with a combined score;
- a silently unpriced S&P name drops out of the eligible universe for a reason that has nothing to
  do with the company.

## Decision

1. **A second pass at the end of each shard.** Every symbol that has a non-stale history but no
   current price after the first pass is priced and scored once more. By then the vendor session
   is warm. The new record replaces the old one only when it now has a price.
2. **A flag on rows still unpriced.** A non-stale record with no current price gets the flag
   `no current price — value not scored (ADR-443)`. ADR-436 stale rows keep their own flag
   instead.
3. **The shard summary prints** the number unpriced after the first pass and the number recovered
   by the second pass, so a transient is visible in the logs.

Diagnostic flags never filter selections (ADR-418/442). The flag is for people reading the pool
and for pool-level completeness checks.

## Alternatives considered

- **Treat empty downloads as `OSError` in the adapter, so the retrier covers them.**
  `yfinance_splits.py` and `retry.py` would both be touched. `retry.py` is hash-pinned by ADR-418,
  and an empty result is a legitimate verdict for a delisted name. Retrying every delisted name
  four times with backoff would add hours to the sweep.
- **Stagger the shard start times.** That only treats the suspected cause, and nothing shows the
  transient is tied to start-up rather than to time.
- **Keep the previous price or value when the new sweep is unpriced.** Rejected: it would mix
  price vintages inside one pool.

## Consequences

- At most one extra price download per unpriced symbol. Pool-wide there are about 900 unpriced
  rows, so this costs a few minutes per shard at most.
- Rows that are genuinely unpriceable (delisted, no vendor data) now carry an explicit flag.

## Observed after deployment (sweep 47975751113, pool ca6cee1f7 → bd932a921)

- Rows with value None and no flags: **387 → 0**.
- 62 rows carry the new flag. They are genuinely unpriced: each was still unpriced after the retry.
- S&P roster rows unpriced: **45 → 0**.
- Per shard, 2–14 symbols were unpriced after the first pass, and the second pass **recovered 0**
  of them. The start-of-run transient did not recur, so the retry was not exercised in production.
  Its value is unproven. Only the flag is shown to work.

## How to reverse

Remove the second pass and the flag in `scripts/fundamental_sweep.py`, delete
`tests/unit/test_sweep_unpriced_second_pass.py`, and re-sweep.
