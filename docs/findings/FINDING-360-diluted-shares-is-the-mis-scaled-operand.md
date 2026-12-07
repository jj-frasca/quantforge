# FINDING-360: in ρ ≈ 10^3k years, diluted shares is the mis-scaled operand

- **Status:** Pre-registered measurement complete; verdict SUPPORTED (ADR-432 proposed)
- **Date:** 2026-12-07, autonomous Claude sessions #371 (contract draft) and #372 (review, freeze, run)
- **Scope:** Data-integrity property of EDGAR annual facts. Zero economic trials, returns or gates.
- **Related:** FINDING-359, ADR-430, FINDING-322

## Question

FINDING-359 found issuer-years where `ρ = eps × shares_diluted / net_income` sits near 10⁻⁶,
10⁻³ or 10³, but the identity alone cannot say which operand is wrong. ADR-430 drops those
years from valuation. The same shares also feed Piotroski's no-dilution test, which ADR-430
does not guard. Is diluted shares the broken operand?

## Protocol

Frozen in `65d2b61ed` before any company-facts fetch (`docs/evidence/FINDING-360/contract.md`,
runner SHA-256 `5b5f2b51…`). The pre-run research review (APPROVE WITH CHANGES) is applied and
recorded beside it; the runner output is stored gzipped as `result.json.gz` (byte-identical). The sample is positions 850–1249 of the FINDING-358/359 frozen hash ordering:
400 fresh names, list hash-pinned, with an abort-on-drift guard that did not fire.

The reference is the cover-page `dei:EntityCommonStockSharesOutstanding` from the same filing
(`accn`) as the selected shares row. It counts if it is a single value. A scale year (ρ·10^(−3k)
consistent for k ∈ {±1, ±2}) is classed as follows:
- `shares_scale`: repaired shares agree with the cover within a factor of 2, and raw shares do not.
- `other_operand`: the reverse.
- `unresolved`: anything else.

SUPPORTED requires all three of these at ≥80%: the year rate, the issuer-majority rate, and
adjacent-year corroboration. Adjacent-year corroboration means repaired shares agree with a
consistent neighbour year's shares. The control (consistent years agreeing with cover) must be
≥90%.

## Result

| | Value |
|---|---|
| Names / fetch failures | 400 / 1 (ZSTK 404) |
| Evaluable issuer-years | 1,981 |
| Control: consistent years with cover / agree | 1,637 / **97.6%** |
| Scale years / issuers | 42 / 24 (k=−1: 33, k=−2: 3, k=+1: 6) |
| Scale years with a cover reference / issuers | 35 / 21 |
| `shares_scale` / `other_operand` / `unresolved` | **34 / 1 / 0** (97.1%) |
| Issuer-majority rate | **95.2%** (20 of 21) |
| Adjacent-year corroboration | **15 of 16** checked (93.8%) |
| **Verdict** | **SUPPORTED** |

The dominant pattern (33 of 42) is k = −1: diluted shares tagged in thousands while EPS and NI
are in units (e.g. GOGO 2021–2025 at ~1.3×10⁵ against a cover of ~1.3×10⁸; OM, ENTA, CVSA).
k = +1 (ESAB 2022, IPAR 2020, RPAY 2022–2025) is the reverse: shares over-scaled by 10³.

The exceptions:
- INVE 2023 (`other_operand`): NI is −$5.5×10¹², so NI is the broken operand, as with FINDING-359's SNDA.
- SNOA 2023: repaired shares match the cover but not the neighbour year. A reverse split is the likely cause.
- No cover reference (7 years): MBLY, TEM and RPAY have no single cover value, because they are multi-class.

## Consequence

The proposed repair is in ADR-432. When the identity gives scale k **and** the same filing's
cover value agrees with the repaired shares, the parser rescales `shares_diluted` by 10^(−3k).
Years without that corroboration stay excluded by ADR-430. NI-broken years like INVE fail the
cover check and are not touched.
