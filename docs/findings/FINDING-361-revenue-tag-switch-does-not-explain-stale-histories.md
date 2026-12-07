# FINDING-361: revenue tag switching does not explain most stale histories, and a per-year tag merge is unsafe

- **Status:** Pre-registered measurement complete; verdict NOT_SUPPORTED (no parser change)
- **Date:** 2026-12-07, autonomous Claude sessions #372 (contract, freeze, run) and #373 (write-up)
- **Scope:** Data-integrity property of EDGAR annual revenue facts. Zero economic trials, returns or gates.
- **Related:** FINDING-322, FINDING-358/359/360, ADR-029

## Question

`_selected_flow_rows` takes revenue only from the first tag in `_REVENUE_TAGS` that has any FY
10-K rows. Does that rule freeze live histories when a filer switched tags, and would a
per-year merge across tags be a safe repair?

## Protocol

Frozen in `c59ea2ded` before any company-facts fetch (`docs/evidence/FINDING-361/contract.md`).
Amendment 1 (`a156e6613`) fixed a runner unpack defect that failed all 400 names in run 1
before any classification; run 1 is kept as `result-run1-runner-bug.json.gz`. The result comes
from run 2 (runner SHA-256 `b0235f68…`, repo head `a156e661`), stored as `result.json.gz`.
The sample is positions 1250–1649 of the FINDING-358/359/360 frozen hash ordering (400 fresh
names, list SHA-256 `92dbc570…`). The abort-on-drift guard did not fire.

## Result

| | Value |
|---|---|
| Names / fetch failures | 400 / 0 |
| Advanced (merged latest FY > current) | 12 (one tag switch each) |
| Advanced with a checkable boundary | 10 |
| Smooth (0.5 ≤ ratio ≤ 2) | **4 of 10 (40%)** — needs ≥ 90% |
| Tight 0.8–1.25 (reported only) | 3 of 10 |
| Identical-ratio boundaries | 0 |
| Names with current latest FY ≤ 2023 | 29 |
| Of those, advanced | **10 of 29 (34.5%)** — needs ≥ 50% |
| **Verdict** | **NOT_SUPPORTED** (both criteria fail) |

Every switch in the sample is from `RevenueFromContractWithCustomerExcludingAssessedTax` to
`Revenues`. Checkable boundary ratios `Revenues[y] / RFCWC[y−1]`:
- smooth: KNF 1.02, VASO 1.06, VTOL 1.12, CHE 1.65;
- not smooth: ELS 58.5, PRAA 65.8, MGRC 5.36, SWX 3.31, VSTM 3.09, TXMD 0.019.

Not checkable: DHX (prior row is 91 days) and GLPI (durations in band, so the fiscal years are not consecutive or the prior value is not positive).

## Interpretation

1. **A per-year merge is unsafe.** For REIT, lessor, utility and financial filers (ELS, PRAA,
   MGRC, SWX, GLPI), `RevenueFromContractWithCustomer…` is only the ASC 606 component of
   revenue. Lease, interest and regulated revenue sit outside it, so `Revenues` is a different
   scope, not a renamed series. Splicing the two would put 3–65× level breaks into revenue
   histories.
2. **Tag switching is a minority cause of staleness.** 19 of the 29 stale names have a single
   tag, or no newer year under any tag in `_REVENUE_TAGS`. Those are likely acquired, delisted,
   20-F or otherwise inactive filers, as the contract anticipated.
3. **Exploratory, not pre-registered:** the same scope gap affects the frozen years themselves.
   For ELS and PRAA, the revenue the parser selects is about 1/60 of total revenue, so their
   P/S and gross-profitability inputs are already distorted, not just stale. This needs its
   own pre-registered measurement before any change, such as whether the RFCWC subset is
   material against `Revenues` within the same filing year.

## Consequence

No change to `_selected_flow_rows`. Per the contract, staleness should instead get a
latest-year-age guard under its own ADR.
