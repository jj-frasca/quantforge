# ADR-437: Admit only annual-duration rows in EDGAR annual-fact selection

- **Status:** Accepted (implementation review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 373 under standing autonomy
- **Trigger:** FINDING-363 ADR_WARRANTED
- **Related:** FINDING-322, FINDING-363, FINDING-359, ADR-017, ADR-022, ADR-029, ADR-419

## Context

`_annual_facts` selects the rows behind every EDGAR annual value: revenue, NI, EPS, diluted
shares, OCF, capex, gross profit, COGS and the balance-sheet items. It keeps FY 10-K rows and
takes the last one per `fy`, sorted by `filed` with input order breaking ties.

Many 10-Ks also carry an unaudited quarterly-data note. That note tags the fourth quarter with
`fp = FY` and the same `fy`, accession and `filed` date as the annual figure, and the Q4 row
comes last. FINDING-363 measured the effect on 400 fresh names:
- **21.5% of selected revenue, NI and EPS rows were sub-annual.** Almost all lasted 90–119
  days.
- 249 of the 400 issuers were affected, and 32 issuers in their latest year.
- A same-accession annual replacement existed for 97.3% of the defective rows, and its
  period followed the prior year cleanly in 98.8% of checkable cases (control: 98.9%).

The defect distorts:
- own-history P/E and P/S percentiles, mostly through years 2011–2020;
- DCF growth;
- Piotroski deltas;
- current multiples, where a quarter of earnings against a full-year price roughly
  quadruples P/E (for example PAG and MUR FY2025).

## Decision

In `_annual_facts`:
1. **Duration filter:** a row that has both `start` and `end` is admitted only if it lasts
   350–380 days. That band covers 52/53-week years (about 363 or 371 days). A row without
   `start` (an instant balance, or a legacy row with no period) is admitted as before.
2. **Selection:** per `fy`, sort by `(filed, end)` and keep the last row. The latest filing
   wins as before, and within that filing the latest period end wins. This also removes
   FINDING-322's constructed comparative-row case, although none was measured.
3. **No promoted comparatives.** If a filing has no current annual row, its prior-year
   comparative row would otherwise be selected under the current `fy` label. So a selected row
   whose `end` is earlier than the latest `end` of any FY row of the same tag in the same
   accession (filtered rows included) drops that `fy`.
4. **Unparseable dates.** A row whose `start` or `end` is not an ISO date string is rejected.
   Neither an issuer nor a shard can crash on one bad row.
5. **Fallback:** a tag with no admitted rows, or with every year dropped, falls through to the
   next tag in the fallback list. A fiscal year with no annual row under the chosen tag is
   absent, as any missing year already is.

The rule applies to every concept, not only the four measured. Every flow tag shares the
mechanism, a same-filing Q4 row, and the filter cannot change an instant row.

## Alternatives considered

- **Prefer the row whose `frame` is `CYxxxx` (annual frame).** Rejected. Frames are assigned
  per calendar period and are missing on many rows, especially restated ones.
- **Assign the fiscal year from `end.year`.** Rejected. FINDING-322 warns against it, and it
  breaks non-December years.
- **Restrict the change to revenue, NI and EPS.** Rejected. OCF, capex and shares have the
  same tie mechanism, and a partial fix would mix annual and quarterly operands in one ratio.

## Consequences

- **Positive:** annual values become annual. For example, real AAPL FY2019 revenue now reads
  $260.2B, not the $64.0B quarter, and MSFT FY2018 reads $110.4B, not $30.1B.
- **Negative:** about 2.7% of defective years have no annual row in their filing. They now
  fall back to an earlier filing's annual row or disappear, which can shorten a history. A
  10-KT transition period shorter than 350 days also disappears, and the guard stops its
  comparative from replacing it. Legacy duration rows with no `start` cannot be
  duration-checked, so some Q4 risk remains there; the measured rows all had `start`.
- **Tests changed deliberately:** `test_selected_flow_facts.py` attested (ADR-419) that the
  real AAPL/MSFT quarters reached record JSON. Those cases now attest the annual rows, with
  every provenance assertion kept. The same-filed-order property now asserts that the annual
  row is chosen in either order.
- **Unchanged:** `fundamentals.py` is not in `POLICY_PATHS`, and the sealed ADR-418/424
  evaluation reads pinned blobs. The peer's ADR-431 evidence records an older
  `fundamentals.py` hash as a historical receipt, not a gate, and its original-filing bundle
  path does not call `_annual_facts`.
- **Pre-stated deployment expectation:** the next sweep changes a large share of pool scores
  (FINDING-363: 62% of issuers have at least one affected year). Record:
  - the number of value, quality and F-scores changed;
  - the number of rows newly scored or unscored;
  - top-quintile turnover;
  - the median change in latest-year P/E for the 32-issuer-like latest-year class.

  No row's selected flow fact may then have a `start`→`end` span outside 350–380 days.

## How to reverse

Remove `_annual_duration` and the `end` sort key from `_annual_facts`. Restore the two tests
in `test_selected_flow_facts.py` from git, delete `test_annual_period_selection.py`, and
re-dispatch the sweep.

## Review

Implementation review by the data-engineer agent: **APPROVE WITH CHANGES**, all applied.
1. Malformed or non-string dates now reject the row. Before this change, `ValueError`
   dropped the issuer and `TypeError` crashed the shard.
2. The no-promoted-comparative guard (decision 3) has tests for the missing-annual case and
   the 10-KT case.
3. The consequences now cover 10-KT transitions and legacy rows with no `start`.
4. The rewritten AAPL/MSFT tests pin the full period, both `start` and `end`.
5. The Hypothesis property now includes instants and mixed `filed` dates. It asserts that the
   pick is annual or an instant, and that it ends last within its filing.

The reviewer confirmed:
- the ADR-419 test rewrite keeps every provenance assertion;
- `original_filing_bundle.py` does not call `_annual_facts`;
- no `POLICY_PATHS` file is touched.

## Observed after deployment

Sweep run 47921431199 produced pool commit `851c22ea8`. Compared with the pre-deployment pool
`6599e2c39`:

| | Value |
|---|---|
| Quality scores changed | 251 |
| F-scores changed | 181 |
| Value scores changed / newly unscored / newly scored | 1,221 / 8 / 14 |
| Combined scores changed | 1,244 |
| Top-quintile turnover | 57 left, 58 entered (578 → 579) |
| Stored flow-fact spans outside 350–380 days | 16,505 of 71,347 → **394** of 70,611 |
| Latest-year quarterly NI rows (same fy) | 270; median annual/old NI **2.54** |
| Shard errors versus the previous sweep | +12 (filers with no admitted annual revenue) |

The quality and F-score changes are attributable to this ADR. The value changes are partly
price-confounded, because the previous sweep ran during market hours (rhythm 30).

**Residual defect: the post-deployment invariant is NOT met.** All 394 out-of-band spans sit
in 45 rows that are byte-identical to the pre-deployment pool. Those issuers were re-swept,
but the new record's latest fiscal year is lower than the stored row's. GE's first revenue
tag, `RevenueFromContractWithCustomerExcludingAssessedTax`, has annual rows only through
2018 and only quarters after that, while `Revenues` is annual through 2025.
`merge_fundamental_records` keeps the higher fiscal-year label, so the old quarter-based row
survives. ADR-438 addresses the tag choice.
