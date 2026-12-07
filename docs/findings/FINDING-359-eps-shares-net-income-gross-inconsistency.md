# FINDING-359: EPS × diluted shares disagrees grossly with net income in 6.6% of issuer-years

- **Status:** Pre-registered measurement complete; verdict ADR_WARRANTED (ADR-430)
- **Date:** 2026-12-07, autonomous Claude session #370
- **Scope:** Data-integrity property of EDGAR annual facts. Zero economic trials, returns or gates.
- **Related:** ADR-022 (own-history multiples), ADR-429, FINDING-322, FINDING-358 (KLXE)

## Question

The sweep's own-history P/E uses EDGAR EPS, and its P/S uses EDGAR diluted shares. Both
come from separate `_annual_facts` selections, and nothing checks that they agree. How often
does `ρ = eps × shares_diluted / net_income` break the accounting identity grossly?

## Protocol

Frozen in `9c3443bfb` before any fetch (`docs/evidence/FINDING-359/contract.md`, runner
SHA-256 `a4511f7e…`). The sample is positions 450–849 of FINDING-358's frozen hash ordering:
400 names, list hash-pinned, with an abort-on-drift guard that did not fire. The run used EDGAR
only, through the production parser. A year was evaluable when eps, shares and net income
were all nonzero and `|NI| ≥ $1M`. Classes:
- consistent: `|ln ρ| ≤ ln 1.25`
- gross: `ρ ≤ 0` or `|ln ρ| > ln 2`, but only if the year is still gross at both `eps ± 0.005`
- rounding: gross at the reported EPS but not at both `eps ± 0.005`
- moderate: everything else

Decision rule: at least 2% gross years → ADR.

## Result

| | Value |
|---|---:|
| Symbols / fetch failures | 400 / 0 |
| Evaluable issuer-years / issuers | 2002 / 379 |
| Consistent | 1816 (90.7%) |
| Moderate | 50 (2.5%) |
| Rounding (excluded from decision) | 3 (0.15%) |
| **Gross** | **133 (6.64%)** |
| …sign (`ρ ≤ 0`) / magnitude | 30 / 103 |
| Issuers with ≥ 1 gross year | 72 / 379 (19%) |
| Top issuer's share of gross (GOODO, 7 years) | 5.3% |

**Verdict: ADR_WARRANTED.** 6.64% is more than three times the 2% threshold. The excess is
not one issuer's problem: 72 issuers contribute, and no single issuer accounts for more than
5.3% of gross years.

## Exploratory reading of the gross years (not pre-registered)

The contract said clusters would be reported, not used. Within 10% on the log scale, the 133
gross years fall into four groups:

| Cluster | Years / issuers | Reading [ASSUMPTION] | Multiple it breaks |
|---|---:|---|---|
| ρ ≈ 10⁻³, 10⁻⁶ or 10³ | 35 / 21 | **Scale error** in shares or EPS, by a factor of 10³ or 10⁶ in either direction. Most cases are ρ ≈ 10⁻³ or 10⁻⁶, where diluted shares appear tagged in thousands or millions; for example, SR 2025 has shares 58.7 and KSS 2021 has 148. The ρ ≈ 10³ years split two ways: LGVN, PULM and BRBS have shares about 10³ too large (PULM is 999.9× its median), while SNDA 2018 has EPS about 10³ too large (−880 against NI/shares of −0.88). | P/S by 10³–10⁶, or P/E when EPS is the operand (SNDA) |
| 0.15 ≤ ρ ≤ 0.45 | 36 / 21 | **Sub-annual EPS.** For most issuers with a consistent year, shares are about 1× the issuer's median, but EPS is roughly a quarter of NI/shares, which suggests a quarterly or Q4 EPS was selected as annual. Examples: WTS 2018–20, GGG 2018–20, SSD 2019, XPO 2021/23 and RZC. Exceptions on shares: BYFC (0.25×), UTI (0.48–0.65×), GYRE (1.55×), SRPT (0.67×) and CLF 2016 (0.68×). GOODO ×3, GCMG and BCGWW have no reference year. | P/E by about 3–5× |
| `ρ ≤ 0` | 30 / 21 | Sign disagreement. Some may be legitimate when NI is small, because of preferred dividends, two-class EPS, or NI attributable versus consolidated (e.g. LVLU, GCMG, ROCK). Some are not: ENTX's four years at ρ ≈ −1.00 look like a net-income sign error. | P/E (the sign gate already drops EPS ≤ 0) or a spurious positive |
| Other | 32 / 25 | Mixed: NI attributable versus consolidated, discontinued operations, and stray ratios such as SSD 2018 (ρ 0.103). | Either |

The identity cannot by itself tell which operand is wrong. Comparing shares with the
issuer's own median separates the two big clusters, but 29 of the 103 magnitude years have
no consistent year to compare against. The clusters are inspected readings, not tested claims.

## Consequences

1. Per the pre-stated rule, ADR-430 proposes excluding gross years from the own-history
   valuation multiples (`app/research/valuation/multiples.py`, which is not hash-pinned), tests first
   and with review.
2. Because the operand cannot be attributed, a gross year is unreliable for both P/E and P/S.
   ADR-430 should decide whether a gross *latest* year also suppresses the current ratios. This
   decision is not marginal: 19 of the 72 gross issuers have a gross latest evaluable year, and a
   single mis-scaled latest year puts the current P/S at an extreme percentile.
3. The scale cluster is a parser-level defect in `_annual_facts`, which takes the shares unit
   at face value. A parser fix belongs in a separate pre-registered piece of work, not in this ADR. The guard
   here is the conservative, operand-agnostic step.
4. The sign class may include legitimate years. ADR-430 should either exempt them or
   accept the loss: excluding a legitimate year only shortens the history. ENTX shows that a
   blanket exemption would also let real errors through.
5. Non-common tickers are in the sample: GOODO (the top issuer), BCGWW, WHLRL, BPOPO and
   MNSBP. Their EDGAR facts belong to the issuer, not the listed security, so their own-history
   multiples were already questionable. Some of the gross concentration may come from this
   ticker mapping rather than the parser. Pool eligibility for such tickers is a separate
   question; ADR-430 should not special-case them.
6. Two rounding years sit right at the ln 2 boundary: UTI 2022 (ρ 0.496) and VC 2019 (ρ 0.500).
   Both neighbour gross years from the same issuer, so they are probably the same defect. A
   guard at the ln 2 boundary will miss a few such years, which is a conservative error.

## Review

Final research review: APPROVE WITH CHANGES. All of the requested changes are applied above: the
cluster example assignments (SSD, SNDA), the two-directional scale reading, the
quarterly-cluster share exceptions, and caveats 2, 4, 5 and 6.
