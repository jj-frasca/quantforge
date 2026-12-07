# ADR-436: Withhold the value score when a company's latest fiscal year is stale

- **Status:** Accepted; implemented in `ef665936f`, deployed in `6599e2c39` (implementation review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 373 under standing autonomy
- **Trigger:** FINDING-361 NOT_SUPPORTED. Its contract's consequence is to address staleness
  with a latest-year-age guard under its own ADR, not a parser change.
- **Related:** FINDING-361, ADR-029, ADR-022, ADR-435

## Context

The sweep values each company's latest EDGAR annual year against **today's** price
(`UndervaluationScore`, ADR-022). When the latest selected year is years old, the P/E, P/S and
DCF legs compare a 2026 price with 2010–2023 fundamentals, and the result is not a valuation of
the company. The pool at `927ac973c` has **271 of 3,144** combined-scored rows with a latest
fiscal year of 2023 or earlier. **41 of the 628** combined-score top-quintile rows are among
them, including PYPL (2019), WYNN (2018) and HAL (2010).

FINDING-361 showed that tag switching explains only a minority of these rows, and that a
cross-tag merge is unsafe. For the rest, the cause is unknown per name: an inactive or foreign
filer, a revenue tag outside `_REVENUE_TAGS`, or a scope-tag choice. Whatever the cause, the
score is wrong in the same way.

## Decision

New module `app/research/fundamentals/staleness.py`:
- `is_stale_fiscal_year(fiscal_year, as_of) -> bool` returns `fiscal_year <= as_of.year - 3`.
- `STALE_FISCAL_YEAR_FLAG = "stale_latest_fiscal_year"`.

The sweep (`scripts/fundamental_sweep.py`) checks the latest history year against the sweep's
UTC date. When the year is stale:
- it passes **no price**, so `value_score` and `combined_score` are `None`;
- it appends the flag to the record's `flags`.

Quality is unchanged. It is a statement about the year the row is labelled with, and
`fiscal_year` travels with the row.

**Consolidation applies the same rule** through `staleness.withhold_stale_value(records,
as_of)`, using the consolidation date. It covers rows that the sweep did not refresh: a fetch
error, a CIK whose primary ticker changed, or a corrupt shard. It also covers rows that age
past the threshold between sweeps. Those rows lose `value_score` and `combined_score`, gain the
flag, and keep everything else. Each changed row is re-validated, and running it a second time
changes nothing.

**Why the fiscal-year label and `year − 3`.** The pool stores only the label, and FINDING-361
measured staleness with it. In any month, a timely filer's latest label is at least
`as_of.year − 2`. In January, a December filer has not yet filed FY(year−1), so its latest
label is year−2. The same bound holds for non-December and 52/53-week years. A retailer whose
year runs February 2025–January 2026 and is labelled 2025 still has a latest label of 2025
(`year − 2`) in January–April 2027, before its next 10-K. A June year labelled by its start
year behaves the same way. So `year − 3` never flags a timely filer. A filer whose DEI `fy` is
mislabelled could be flagged, which is acceptable for a check that only flags potential
staleness. It is deliberately lenient: a filer
one 10-K behind is not flagged. The row's `period_end` was rejected as the measure, because
FINDING-322's comparative-period rows can carry an older `end` under a current label. That
would flag fresh filers.

**Why in the sweep, not in `compute_fundamental_record`.** `record.py` is hashed by the peer's
ADR-431 evidence (`docs/evidence/ADR-431/`). The function is also deliberately clock-free. The
sweep already owns the clock (`now`).

## Alternatives considered

- **Drop or retire stale rows.** Rejected. Their quality and history are still a record (charter
  §4), and ADR-435 already handles issuers that have left SEC's map.
- **Down-weight the value score by age.** Rejected. It invents a decay model with no evidence
  and still ranks a 2010 valuation.
- **`year − 2`.** Rejected. It would flag December filers every January–March before their 10-K
  lands, so rows would churn with filing season rather than with real staleness.

## Consequences

- **Positive:** a top-quintile combined ranking can no longer contain a valuation from a
  fiscal year three or more years old.
- **Negative:** stale names drop out of every value and combined ranking, including any that
  were good picks. Quality-only rankings still include them. The `fiscal_year` and the flag let
  a consumer filter.
- **Unchanged:** the ADR-418 sealed evaluator and `published_quality_value_study.py` read pinned
  pool blobs. `staleness.py` and the sweep are not in `POLICY_PATHS`, and `record.py` is not
  edited. `docs/evidence/FINDING-354/result.json` records an older hash of
  `fundamental_sweep.py`; it is a historical receipt, not a gate.
- **Pre-stated deployment expectation:** at the next sweep, about 271 rows lose `combined_score`,
  all of them with `fiscal_year ≤ 2023`. The exact count will move with rows whose year changes
  on re-sweep. Because consolidation applies the rule to every row, every combined-scored pool
  row will have `fiscal_year ≥ 2024`, and no row with `fiscal_year ≥ 2024` will carry the flag.
  Any violation is a defect to fix before anything else.

## How to reverse

Delete `staleness.py` and its test. Remove the guard from `fundamental_sweep.py` and the
`withhold_stale_value` call from `consolidate_fundamentals.py`. Then re-dispatch the sweep. The
next sweep re-prices every refreshed row.

## Review

Implementation review by the data-engineer agent: **APPROVE WITH CHANGES**, all applied.
- The threshold argument now covers non-December and 52/53-week years.
- Rows the sweep did not refresh could have kept a stale `combined_score`. Consolidation now
  applies the guard.
- Tests were added for:
  - a JSON shard round-trip;
  - the merge replacing a scored row of the same year;
  - the `year − 2` / `year − 3` boundary;
  - empty histories;
  - consolidation-time withholding and its idempotence.

The reviewer confirmed that `model_copy` is safe because no validator reads `flags`, and that
`score_maps`, `rank_fundamentals`, `published_portfolio.py` and the frontend all handle `None`
scores and unknown flags.

## Observed after deployment

Sweep run 47916357621 produced pool commit `6599e2c39`. Compared with the pre-deployment pool
`31746e13a`:

| | Value |
|---|---|
| Pool rows | 4,116 → 4,116 |
| Combined-scored rows | 3,144 → **2,893** |
| Rows carrying `stale_latest_fiscal_year` | 554 |
| Rows that lost `combined_score` | 251, all flagged |
| Combined-scored rows with `fiscal_year ≤ 2023` | **0** (pre-stated: 0) |
| Flagged rows with `fiscal_year ≥ 2024` | **0** (pre-stated: 0) |
| Top-quintile overlap | 570 of 628 |
| Stale names that left the top quintile | **all 41**, e.g. ASIX, FSBW, WYNN, TXMD, ARKO, TLYS |
| Consolidation-time withholding | 0 rows (every live row was re-swept) |

The loss of 251 rows is below the pre-stated "about 271", because 20 rows gained a newer
fiscal year on re-sweep. Both pre-stated invariants hold. The guard's consolidation path did
not fire, because every row was refreshed in this sweep.
