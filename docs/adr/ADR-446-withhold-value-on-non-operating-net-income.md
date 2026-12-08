# ADR-446: Withhold value on rows whose net income is mostly non-operating

- **Status:** Accepted; consolidation step `beaa7f697`, implemented `37f7b1dce`, deployed `8cf0ea205`
- **Date:** 2026-12-08
- **Deciders:** Autonomous session 374 under standing autonomy
- **Trigger:** FINDING-368 (pre-registered, verdict GUARD_WARRANTED)
- **Related:** FINDING-367, FINDING-368, ADR-029, ADR-436, ADR-439, ADR-441, ADR-442 (sealed; unaffected)

## Context

FINDING-368 measured the class FINDING-367 found: rows with net income above half of revenue.
Among the 47 non-SIC-6 issuers whose operating income (`OperatingIncomeLoss`) could be read for
the same period, 35 (74.5%) had NI > 1.5 × max(OI, 0). In 23 of them operating income was
negative. The quality leg (ROA, ΔROA, accruals) and the value leg read that NI as if it came from
operations. 11 of the 35 sit in the full-pool top quintile.

The pool stores no operating-income figure today, so no guard can see the class.

## Decision

1. **Parser (`app/data/fundamentals.py`).** `parse_company_facts_history` selects
   `OperatingIncomeLoss` (USD) through the same ADR-437/438 `_selected_flow_rows` path as NI. It
   stores the row as a new optional `operating_income` field on `SelectedFlowFacts`
   (`app/data/flow_facts.py`). The field is omitted from JSON when absent, so a row without it
   serializes byte-identically. No score reads it.
2. **Guard (`app/research/fundamentals/pool_guards.py`, new).** At consolidation, a row is flagged
   `non_operating_net_income` when its latest `flow_fact_history` year has all of the following:
   - stored revenue > 0, NI and OI;
   - OI and NI rows with the same `end` (FINDING-368's same-period check);
   - NI / revenue > 0.5;
   - NI > 1.5 × max(OI, 0);
   - a known `sic_code` that does not start with "6". Unknown SIC is not flagged, because no
     measured row lacked one.

   A flagged row gets `value_score = None` and `combined_score = None`. This is the ADR-436/439
   action, and the guard is idempotent. It reads only `flow_fact_history[-1]` and never falls back
   to an earlier year. Rows built by the ADR-421 anchored path (`anchored_fundamentals.py`) store
   no OI, so they are exempt.
3. **Consolidation of guard shape (satiation rule).** This is the third withhold-value guard.
   `pool_guards.py` holds the one shared `withhold_value(records, predicate, flag)` helper.
   ADR-436 (`staleness.withhold_stale_value`) and ADR-439
   (`latest_flow_guard.withhold_out_of_band_latest_flow`) are re-expressed through that helper,
   without changing their behaviour; their existing tests stay unchanged and must pass. Any later
   guard of this shape adds a predicate there, not a new module.

The scope follows the measured class: NI/revenue > 0.5, non-SIC-6 and same period. It goes
beyond the measured population in two places, both stated here:
- **S&P roster names.** The census excluded them, but the guard applies to them. They are listed
  at deployment.
- **Rows without a combined score.** The census measured only combined-scored rows. Flagging the
  others changes nothing they carry.

Rows outside the class, such as a low-margin company with NI of 1.6 × OI, were not measured and
are left alone.

## Alternatives considered

- **Replace NI with OI in the quality leg.** Rejected for now. It rewrites Piotroski inputs that
  carry exact-ordering checks and peer ROA evidence (ADR-431), and it changes every row, not the
  measured class. Withholding is reversible and touches only the class.
- **Apply to every row with NI > 1.5 × OI.** Rejected: not measured. Tax releases and interest
  income in ordinary low-margin companies would be swept in without evidence.
- **Include SIC 6.** Rejected. FINDING-368 left SIC 6 descriptive only, and banks rarely file
  `OperatingIncomeLoss`.
- **Flag only, keep the score.** Rejected. The ranking would still read a non-operating result
  as an operating one, which is the defect.
- **Also null `quality_score`.** Not done, following the precedent of ADR-436 and ADR-439. The
  flag lets a quality-only consumer filter.

## Consequences

- **Pre-stated deployment checks** for the first full sweep after this ADR:
  1. **Census parity, exact.** Take FINDING-368's non-roster issuers whose stored fiscal year is
     unchanged. Their stored latest OI must equal `result.json`'s `oi`. Their flag must equal
     `class == NON_OPERATING_NI`. Every miss needs a named cause.
  2. **Same-input A/B.** Consolidate the same shards with the ADR-446 guard off and on. Only the
     flagged rows' `value_score`, `combined_score` and `flags` may differ. Every other field of
     every row must be byte-identical.
  3. Zero flagged rows with SIC 6xxx or unknown SIC, NI/revenue ≤ 0.5, NI ≤ 1.5 × max(OI, 0), or
     an OI/NI `end` mismatch.
  4. Report OI coverage among re-swept non-SIC-6 rows, the list of flagged roster names, and a
     like-for-like count of combined-scored rows lost (rows priced in both pools).
  5. The sha256 of the pinned `app/data/models/fundamental_data.py` is unchanged.
  6. Eyeball the top 25 of the combined ranking.
- **Sealed cohorts are unaffected.** ADR-418 and ADR-442 read frozen artifacts. None of the
  edited files is in `POLICY_PATHS` or in `docs/evidence/ADR-442/policy-manifest.json`. A guard
  like this applies only to cohorts sealed after it.
- `record.py`, `quality.py`, the valuation code and the merge are unchanged.
- Carry-over rows written before this ADR have no stored OI, so they are not flagged until they
  are re-swept. The weekly sweep re-sweeps every roster.

## How to reverse

1. Remove the `withhold_non_operating_net_income` call from `consolidate_fundamentals.py`.
2. Delete its predicate and tests.
3. Optionally drop the `operating_income` field. That field is inert.

Withheld values come back at the next sweep, because each row is recomputed fresh. The
`withhold_value` consolidation is behaviour-neutral, so it can stay.

## Review

Pre-implementation review by research-expert: **APPROVE WITH CHANGES**, all applied.
1. The false "matches exactly" claim is replaced by the explicit list of where the guard goes
   beyond the measured population.
2. An unknown SIC is not flagged.
3. Latest-year-only reading and the anchored-path exemption are stated.
4. The census parity check is exact.
5. A same-input A/B neutrality check is added.
6. The `withhold_value` consolidation ships as its own behaviour-neutral commit before the guard.
7. The hash check on `fundamental_data.py` is added.

## Observed after deployment

Sweep run 48005812511 (dispatched at `37f7b1dce`) produced pool commit `8cf0ea205`; the pre pool
is `bd932a921`. The consolidation log reads "non-operating net income (ADR-446): value withheld on
43 row(s)". ADR-436 and ADR-439 withheld 0. Results of the six pre-stated checks:

1. **Census parity: exact.** All 49 of FINDING-368's non-SIC-6 issuers kept their fiscal year.
   Every stored OI equals `result.json`'s `oi`, and every flag matches `class ==
   NON_OPERATING_NI`. There were 0 misses, and all 35 `NON_OPERATING_NI` issuers are flagged.
2. **Same-input A/B: neutral.** Consolidating the run's 10 shards onto `bd932a921` with the guard
   off and then on changed 43 rows. Each change was only to `value_score`, `combined_score` and
   `flags`, so there were 0 violations. The guard-on result equals the committed pool row for row,
   except ZSTK, which the workflow retired (ADR-435) and the local run did not.
3. **Flagged-row invariants:** 0 violations. No flagged row has SIC 6xxx or an unknown SIC,
   NI/revenue ≤ 0.5, NI ≤ 1.5 × max(OI, 0), or mismatched ends.
4. **Breakdown of the 43:**
   - 35 are the census class;
   - 1 is a roster name, WDC;
   - 7 had no combined score before: LBRA, SNTL, HGAS, SLDC, DLTI, NSTM and HTCR.

   36 rows that were priced before lost `combined_score`: the 35 census names plus WDC.
   Combined-scored rows went from 3,725 to 3,673. The other 16 are rows this sweep could not price.
   They carry ADR-443's `no current price` flag and have nothing to do with this guard. No row
   gained a combined score. OI coverage among non-SIC-6 rows with stored revenue is 3,217
   of 3,450 (93%).
5. The hash of `app/data/models/fundamental_data.py` is unchanged and still matches the ADR-442
   manifest.
6. **Top 25 by combined score:** every non-SIC-6 name has NI/revenue ≤ 0.30. The two rows with
   NI/revenue > 0.5 that remain are SIC 6: MSB, a royalty trust at 0.95, and SITC, a REIT at 9.72.
   FINDING-369 shows that SITC's revenue tag is 6.8× too narrow. That is the open SIC-6 scope
   question, and this guard does not address it.
