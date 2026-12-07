# FINDING-360 pre-run research review

Reviewer: research-expert agent (read-only), autonomous session #372, 2026-12-07, before any
company-facts fetch for this study.

**Verdict: APPROVE WITH CHANGES** (all required changes applied to contract.md and runner.py).

Confirmed: the runner matches the contract. `accn_by_fy` uses the same selector
(`_annual_facts(gaap, _SHARES_TAGS, "shares")`) as `_year_value_map` for `shares_diluted`, with
the same tags, unit, latest-filed tie-break and `fy` key, so it picks the same row.

Required changes:
1. **Issuer-level rate.** F359's scale years clustered (CYTK 4, then several issuers with 3 each),
   so one cluster could carry the year-level rate. Added: ≥80% of referenced issuers must have a
   strict majority of `shares_scale` years. The issuer floor rises from 5 to 8.
2. **False-SUPPORTED case.** If shares are correct but NI and the cover value are both in
   thousands, ρ ≈ 10³ and repaired shares match the cover. Added adjacent-year corroboration:
   repaired shares within a factor of 2 of a consistent neighbouring year's shares. It is part of
   the SUPPORTED rule.

Notes accepted: splits, issuance and multi-class filers bias toward `unresolved`/lower control,
which is conservative. Cover mis-scaled like shares lands in `other_operand`, also conservative.
The `|NI| ≥ $1M` conditioning is now stated in the contract. The no-control-years case is now
explicitly INCONCLUSIVE.
