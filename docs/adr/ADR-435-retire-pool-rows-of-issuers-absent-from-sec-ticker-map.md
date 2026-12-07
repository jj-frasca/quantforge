# ADR-435: Move pool rows of issuers absent from SEC's ticker map to a retired file

- **Status:** Accepted; implemented in `fada461b8`, deployed in `31746e13a` (implementation review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 372 under standing autonomy
- **Trigger:** ADR-434's pre-stated follow-up rule fired at deployment
- **Related:** ADR-434, ADR-029, ADR-030 (single writer: the sweep workflow), charter §4 ("never
  drop data: append, migrate, or supersede")

## Context

The sweep walks SEC's current `company_tickers.json` (ADR-434: one primary ticker per CIK). The
merge in `merge_fundamental_records` only adds rows or replaces them by CIK. A company that
leaves SEC's ticker map because it was acquired, merged, delisted or deregistered is never
visited again. Its row stays in `data/fundamentals_pool.json` indefinitely, with the score from
its last sweep.

At pool `348f73ba0`, **153 rows** belong to CIKs absent from SEC's map on 2026-12-07. **15 are in
the combined-score top quintile**, including ANSS (acquired by Synopsys), PARA (merged into
Skydance) and WBS-PG. Every live consumer of the pool, such as `score_maps` for the
cross-sectional hunt and the lab, ranks these untradeable, frozen issuers alongside current
ones. Any portfolio formed from that ranking will hold names that no longer trade.

## Decision

At consolidation, after merging the shards, `consolidate_fundamentals.py` does the following:
1. It loads SEC's current ticker map, with the generic client name and through the existing
   source.
2. It **moves** every pool row whose CIK is absent from that map out of
   `data/fundamentals_pool.json` and appends it to `data/fundamentals_pool_retired.json`, as
   `{"retired_on": <UTC date>, "record": <row>}`. Nothing is dropped: the retired file is
   append-only and keeps every row exactly as it was.
3. **Safety bound:** if more than 10% of pool CIKs are absent (today's figure is 3.6%), or the
   map cannot be fetched, nothing is retired. A message is printed and consolidation proceeds
   as before, so a truncated or failed SEC response cannot empty the pool.
4. A retired issuer that reappears in SEC's map is swept again and re-enters the live pool
   through the normal merge. Its retired entry stays as history. If it leaves the map again,
   a second entry is appended, so the file records every retirement.
5. A run with an unchanged map retires nothing more, because retired rows are no longer in
   the pool. A test covers this.

The workflow commits the retired file alongside the pool.

The rule lives in a pure function, `record.retire_absent_issuers(records, current_ciks,
max_absent_fraction)`, which is unit-tested. The consolidation script only does I/O.

## Consequences

- **Positive:** the live pool and every ranking built from it contain only issuers SEC
  currently lists. The 15 untradeable top-quintile names leave the ranking.
- **Negative:** consolidation now makes one SEC request. A company that SEC temporarily drops
  from the map is retired until it reappears. Retirement is reversible by data: the row comes
  back on the next sweep that finds it.
- **Unchanged:** the ADR-418 sealed evaluator and `published_quality_value_study.py` read
  pinned pool blobs. `record.py` and the consolidation script are not in `POLICY_PATHS`.
- **Live-pool readers:** `sic_composition_test.py` reads the live pool. Re-running it after
  deployment changes its `absent_from_fundamentals_pool` count. ADR-242 already forbids an
  actual-cohort rerun of that test.
- **Not addressed:** issuers whose only listed security is a preferred (AHL-PD, ATH-PA, …) are
  current listings, so they are not retired. Whether a preferred-only issuer belongs in an
  equity ranking is a separate eligibility question.
- **Deployment:** dispatch the sweep and record the number of retired rows, the safety-bound
  fraction, and the top-quintile names that left.

## Review

Implementation review by the data-engineer agent: **APPROVE WITH CHANGES**, all applied.
- `_retire` now catches any exception, not just `OSError`. A truncated body raises
  `IncompleteRead`, and a wrongly shaped map raises `TypeError`. Either would otherwise abort
  consolidation before the pool was written. A test covers the non-`OSError` case.
- An idempotency test was added.
- Re-retirement is now stated and tested.
- The absent fraction is printed on the success path too.

The reviewer confirmed that the pinned-blob readers are unaffected. Retiring rows can only
shrink ADR-371's ambiguous-symbol set.

## Observed after deployment

Sweep run 47879849519 produced pool commit `31746e13a`. The consolidation log reads:
`retirement: 153/4269 absent from SEC map` (3.6%, inside the 10% bound), then
`retired 153 row(s)`.

| | Value |
|---|---:|
| Live pool rows | 4267 → 4116 (153 migrated, 2 new from the sweep) |
| `data/fundamentals_pool_retired.json` | created; 153 entries, all `retired_on` 2026-12-07 |
| Previous top-quintile names migrated | **15 of 15** (AGSS, ANSS, BRGX, BSPK, BTMCQ, GTLL, HWNI, KUBR, LIPO, PARA, PCYN, PEVM, PUBC, SNPW, WBS-PG) |
| Scored names / top quintile | 3211 → 3144 / 642 → 628, overlap 622 |

## Alternatives considered

- **Delete stale rows from the pool:** rejected. The charter forbids dropping accumulated
  data. This ADR *migrates* the rows, as the charter allows, and every row stays recoverable.
- **Flag stale rows and filter them in each consumer:** rejected. Every consumer would have to
  learn the flag, and the pinned `published_portfolio.py` cannot.
- **Retire on fiscal-year age (e.g. no filing in 2 years):** rejected. It misses recent
  acquisitions such as ANSS and PARA, whose last 10-K is recent. SEC's map is the direct
  signal for "currently listed".

## Reversal

Remove the retirement call from `consolidate_fundamentals.py` and the workflow's `git add` of
the retired file. To restore rows, append the retired file's `record` objects back into the
pool through `merge_fundamental_records`.
