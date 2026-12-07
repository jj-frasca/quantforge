# FINDING-363: the annual-fact selector picks fourth-quarter rows in one in five selected flow years

- **Status:** Pre-registered measurement complete; verdict ADR_WARRANTED (ADR-437 proposed)
- **Date:** 2026-12-07, autonomous Claude session #373
- **Scope:** Data-integrity property of EDGAR CompanyFacts row selection. Zero economic trials, returns or gates.
- **Related:** FINDING-322 (which this measures), FINDING-359, ADR-017/022/029

## Question

FINDING-322 showed on synthetic inputs that `_annual_facts` keeps the last FY 10-K row per
`fy` without checking the row's period. It required a measured real incidence before any
runtime change. How often does production select a sub-annual or comparative-period row, and
does the same accession hold a safe annual replacement?

## Protocol

Frozen in `48230475b` before any company-facts fetch (`docs/evidence/FINDING-363/contract.md`).
The runner SHA-256 is `ff39c3e9…`, and the pre-run research review (APPROVE WITH CHANGES) was
applied before the freeze. The sample is positions 1650–2049 of the FINDING-358–361 frozen
hash ordering: 400 fresh names. The abort-on-drift guard over all four earlier slices did not
fire. Output is stored as `result.json.gz`.

## Result

| | Value |
|---|---|
| Names / fetch failures / parse errors | 400 / 0 / 0 |
| Selected rows (revenue, NI, EPS, Assets; every year) | 15,024 |
| Defective rows | **3,228 (21.5%)** |
| — `SUB_ANNUAL` (NI / EPS / revenue) | 1,388 / 1,354 / 484 |
| — `OVER_ANNUAL` (revenue) | 2 |
| — `COMPARATIVE` (any concept, incl. Assets) | **0** |
| Issuers with a defect | 249 of 400 (62%); largest single issuer 1.2% of defects (MUR) |
| Defective rows whose value differs from the candidate | 3,211 |
| **Latest selected year** defective | **59 of 1,591** rows, 32 issuers (NI 21, revenue 19, EPS 19) |
| Same-accession annual candidate available | **97.3%** (≥ 95% required) |
| Candidate neighbour-gap pass | **98.8%** of 2,825 checkable (≥ 90%) |
| Control: OK rows' neighbour-gap pass | **98.9%** of 10,254 (≥ 95%) |
| **Verdict** | **ADR_WARRANTED** |

**Mechanism.** 3,068 of the 3,226 sub-annual rows last 90–119 days. Many 10-Ks include an
unaudited quarterly-data note that tags the fourth quarter with `fp = FY` and the same `fy`,
accession and `filed` date as the annual figure. Within that tie, input order puts the Q4 row
last, so it wins. The defect is concentrated in fiscal years 2011–2020 (2,866 rows), which
feed the own-history P/E and P/S percentiles. It still reaches current years: for example,
PAG FY2025 revenue is $7.77B selected against $31.8B annual, and NI is $186M against $935M.
MUR, OPK, TTEK, HCKT and IBCP show the same pattern. For latest-year revenue, the median
annual/selected ratio is 4.03.

**Comparative-period rows were not observed.** The same-filing tie order always put the
current period after the comparatives. FINDING-322's comparative witness remains a
constructed shape, not a measured one.

## Consequence

ADR-437 proposes that `_annual_facts` admit a row that has both `start` and `end` only if it
lasts 350–380 days. Instant rows, with no `start`, are unaffected. Within the latest filing
for each `fy`, the latest `end` wins. This repair was measured as safe on 97.3% / 98.8% of
defective rows; the 2.7% with no annual row in the same accession fall back to another
accession's annual row for that `fy`, or the year is dropped. Every current pool score built
from a quarter's revenue, earnings or EPS is affected. The deployment must record how many
scores move.
