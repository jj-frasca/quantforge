# ADR-439: Withhold value on pool rows whose latest stored flow fact is not annual

- **Status:** Accepted; implemented in `d2729b1ea`, deployed in `ae564e8c4` (implementation review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 373 under standing autonomy
- **Trigger:** ADR-438's deployment residue
- **Related:** ADR-436, ADR-437, ADR-438, ADR-029 (merge keeps the higher fiscal year)

## Context

After ADR-437 and ADR-438, the parser cannot select a revenue, NI or EPS row outside 350–380
days. Even so, 41 pool rows still hold such a row in their **latest** stored year: LHX, WW,
RH, CPRT, FERG and others (listed in ADR-438). These rows were written by the old parser.
The current parser gives these issuers a lower fiscal year. In LHX's case, for example, the
FY2025 annual value is filed on a 90-day context. `merge_fundamental_records` keeps the
higher fiscal-year label, which protects the pool against a partial fetch replacing a good
row. So these quarter-based rows can never be replaced. 13 of them are combined-scored.

## Decision

At consolidation, `latest_flow_guard.withhold_out_of_band_latest_flow(records)` checks each
row's latest `flow_fact_history` year. It uses the parser's own `_annual_duration` predicate,
so the two cannot drift. If the stored revenue, NI or EPS row would be rejected by the
ADR-437 parser, the row is flagged as potentially quarter-based. The guard:
- sets `value_score` and `combined_score` to `None`;
- adds the flag `out_of_band_latest_flow`.

Each changed row is re-validated, and the guard is idempotent. Rows without stored flow
facts, and instant or period-less rows, are untouched. This is the same shape as ADR-436.

## Alternatives considered

- **Let the merge accept a lower fiscal year when the stored row is defective.** Rejected for
  now. It changes the pool's core replacement rule for 41 rows, and the defect test belongs in
  a guard, not in the merge.
- **Retire the rows (ADR-435).** Rejected. These issuers are listed and active; only their
  stored scores are untrustworthy.
- **Also null `quality_score`.** Not done. It would be consistent, because Piotroski and ROA
  used the same quarter values, but ADR-436 set the precedent of value-only withholding. The
  flag lets a quality-only consumer filter these rows. A later ADR can extend both guards
  together.

## Consequences

- At the next consolidation, 41 rows are flagged and 13 lose `combined_score`. This is a dry
  run on `0b584aa22`, with ADR-436 applied first. 20 of the 41 also carry ADR-436's stale
  flag; their combined score was already withheld. None of the 13 is in the top quintile.
- A row recovers on its own once the parser produces an equal or higher fiscal year, because
  the merge then replaces it.
- **Unchanged:** the parser, the merge, `record.py`, and every `POLICY_PATHS` file.

## How to reverse

Remove the `withhold_out_of_band_latest_flow` call from `consolidate_fundamentals.py` and
delete `latest_flow_guard.py` and its test. Removing the guard does not restore the withheld
values. A row recovers only when an incoming row of equal or higher fiscal year replaces it;
that row is computed fresh and does not carry the flag. To restore the 41 values at once,
re-apply them from pool commit `0b584aa22`.

## Review

Implementation review by the data-engineer agent: **APPROVE WITH CHANGES**, all applied.
1. The guard now reuses the parser's `_annual_duration` instead of a parallel span test. Rows
   with `start` but no or non-string `end`, a non-string `start`, or an unparseable instant
   `end` are now treated exactly as the parser treats them.
2. The reverse instructions now state the recovery path correctly.
3. The overlap with ADR-436 is reported.
4. Tests were added for:
   - revenue-only and EPS-only triggers;
   - an unparseable `start`;
   - a missing `end`;
   - a JSON round-trip that keeps `history_citation`.
5. The wording is hedged: rows are "flagged as potentially quarter-based".

## Observed after deployment

Sweep run 47935444882 produced pool commit `ae564e8c4`. The consolidation log reads
"non-annual latest flow fact (ADR-439): value withheld on 41 row(s)". 41 rows carry
`out_of_band_latest_flow`, and 13 lost `combined_score`, both exactly as the dry run
pre-stated. Combined-scored rows went from 3,044 to 3,031. ADR-436's consolidation path
again withheld 0 rows.
