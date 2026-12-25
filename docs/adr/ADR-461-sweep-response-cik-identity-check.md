# ADR-461: The fundamental sweep scores a company only when EDGAR's response names the requested CIK

- **Status:** Accepted
- **Date:** 2026-12-14
- **Deciders:** Autonomous Claude session 401 under standing autonomy
- **Trigger:** Dot record QF-FUNDAMENTALS-SWEEP-36-IDENTITY-01 (sweep #36, run 49162203000, pool `123edcf51`)
- **Related:** ADR-029 (fundamentals division), ADR-434 (primary tickers), ADR-435 (retire absent issuers), ADR-443

## Context

The sweep asks SEC for `companyfacts/CIK<requested>.json`, where `<requested>` comes from SEC's
ticker map. The record's own CIK is then taken from the response body:
`parse_company_facts_history` reads `int(company_facts.get("cik", 0))`. Nothing compares the two.

Dot's audit of sweep #36 found the ZSTK row with **CIK 0** in its record, citation and link. The
cited accession resolves to CIK 1790169, which appears in no artifact and in neither the parent nor
the published active pool. The same accession had already been archived ten times (2026-12-07/08)
under key 0. Because the consolidator dedupes on CIK (`merge_fundamental_records`) and retires rows
whose CIK is not in the current map (ADR-435), a zero or wrong response identity:

- merges under a key that is not the issuer's, colliding with any other zero-key row, and
- is archived as if an issuer had left the map, which it did not.

How the response came to carry 0 (absent key, a zero value, or a map/response disagreement) is
still unknown; the raw response was not retained. [UNCERTAIN]

## Decision

1. **Identity check before pricing and scoring.** After `fetch_history` and the "no annual facts"
   skip, the sweep compares the requested map CIK with `history.cik`. A record is priced, classified
   and scored only when both are positive and equal.
2. **Two fault classes, counted separately** from fetch faults (`errors`) and from "no annual
   facts": `missing_or_zero` (requested or response CIK ≤ 0; the parser maps an absent key to 0, so
   absent and zero are one class here) and `mismatch` (both positive, different). The shard summary
   prints `identity faults: N (missing_or_zero a, mismatch b)` and `no annual facts: n`.
3. **`SecEdgarFundamentalsSource.cik_for`** exposes the existing map lookup publicly so the sweep
   can name the requested CIK without reaching into a private method.

The check flags a *potential* identity defect; it does not establish which issuer a dropped
response belonged to.

## What this ADR does NOT do

- It does not relabel existing zero-key records, edit historic or retired rows, or change
  `FundamentalRecord`; legacy pools load unchanged (tested).
- It does not change the consolidator, `merge_fundamental_records`, `retire_absent_issuers` or the
  empty-map guard. Faulted responses simply never reach a shard file.
- It does not dispatch a sweep, contact SEC, or touch ADR-454 / daily-discovery inputs.
- It does not edit `app/data/fundamentals.py` parsing (the `get("cik", 0)` default stays; other
  callers rely on it).

## Alternatives considered

- **Raise in the parser when `cik` is absent or 0.** Changes shared parsing used by other callers
  and conflates identity faults with parse failures (`ValueError` is already "no revenue facts").
- **Overwrite `history.cik` with the requested CIK.** Would silently trust the map over the
  response; a mismatch can mean the map pointed at the wrong filer, and copying the key would hide it.
- **Guard in the consolidator (drop CIK ≤ 0 incoming).** Catches only the zero class, not
  mismatches, and acts after pricing has already been spent. Could be added later if a non-sweep
  writer appears.

## Consequences

- A faulted company costs one EDGAR call and no price or SIC calls; it is absent from the shard.
  If it had a previous good row, that row is carried unchanged by the merge (no incoming), as with
  a fetch fault.
- The next sweep's logs show whether identity faults are rare (one ZSTK-like row) or a class.

## Observed after deployment

First weekly sweep with the check: run 50619728828 (2026-12-20, head `8ce8690cd`, published as
`cf3c1db5a`). Totals across all 10 shard logs:

- identity faults **1** (missing_or_zero 1, mismatch 0), in shard 3;
- no annual facts 0; 4,188 records scored; 3,749 fetch errors.

The fetch-error count matches the previous sweep (49162203000: 4,200 scored, 3,753 errors), so the check
did not displace other outcomes. Identity faults are rare, as in the ZSTK case, not a class. The log
does not name the faulted symbol; nothing here needs it.

## How to reverse

Delete `_identity_fault` and its call in `scripts/fundamental_sweep.py`, delete
`tests/unit/test_sweep_response_identity.py`, and drop `cik_for` if unused.
