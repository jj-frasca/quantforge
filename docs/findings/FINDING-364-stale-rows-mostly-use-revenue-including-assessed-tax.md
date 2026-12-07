# FINDING-364: most stale pool rows are active filers reporting revenue under an unlisted tag

- **Status:** Pre-registered census complete; verdict ADR_WARRANTED (ADR-440 proposed)
- **Date:** 2026-12-07, autonomous Claude session #373
- **Scope:** Data-integrity property of the EDGAR revenue tag list. Zero economic trials, returns or gates.
- **Related:** FINDING-361, ADR-436, ADR-437, ADR-438

## Question

After ADR-437 and ADR-438, 424 pool rows still carry ADR-436's stale flag: their latest
selected fiscal year is 2023 or earlier. Do these issuers file no newer 10-K at all, or do they
report revenue under a tag that `_REVENUE_TAGS` does not list?

## Protocol

Frozen in `32002cbe1` before any company-facts fetch (`docs/evidence/FINDING-364/contract.md`;
runner SHA-256 `dbfda45c…`). The census covers every stale row of pool `0b584aa22`, with the
ADR-418 roster and its CIKs excluded: 407 issuers (list SHA-256 `dcc6f7e1…`). Every us-gaap
tag went through the production ADR-437 per-tag selector, unchanged. Output is stored as
`result.json.gz`.

## Result

| | Value |
|---|---|
| Issuers / fetch failures / parse errors | 407 / 0 / 0 |
| `NOT_FILING_NEWER` (no newer annual row under any tag) | 66 (16%) |
| `FILING_NO_REVENUE_TAG` | 128 (31%) |
| `OTHER_REVENUE_TAG` | **213 (52.3%)**: needed ≥ 25% and ≥ 15 issuers |
| Top-3 qualifying tags' cover of that class | **89.2%**: needed ≥ 70% |
| **Verdict** | **ADR_WARRANTED** |

Qualifying tags, by issuers:
1. `RevenueFromContractWithCustomerIncludingAssessedTax`: **170**, for example CABO, FUL,
   ENS, TPB, DRIO;
2. `BusinessAcquisitionsProFormaRevenue`: 35;
3. `DisposalGroupIncludingDiscontinuedOperationRevenue`: 29;
4. smaller tags: `RevenuesNetOfInterestExpense`, `RegulatedOperatingRevenue`,
   `SalesRevenueGoodsNet` and others.

**Scope review, as the contract requires per tag.** Only
`RevenueFromContractWithCustomerIncludingAssessedTax` is a total-revenue concept. It is the
sibling of the first listed tag, with sales and excise taxes included instead of excluded. The
pro-forma acquisition tag and the discontinued-operations tag measure something else. They are
artefacts of the name heuristic, as the contract's limits section anticipated, and must
**not** be added. Without them, the one total-revenue tag alone covers 170 of 213 (80%), and
42% of all stale issuers. The remaining 43 `OTHER_REVENUE_TAG` issuers are mostly
discontinued-operations, utility (`Regulated…`) and bank (`…NetOfInterestExpense`) tags. Each
of those needs its own scope argument and is left for later.

`NOT_FILING_NEWER` (66) is the class ADR-436's guard was built for: inactive, 20-F,
deregistered or acquired filers.

## Consequence

ADR-440 proposes appending `RevenueFromContractWithCustomerIncludingAssessedTax` to
`_REVENUE_TAGS`. Under ADR-438, a whole series comes from one tag, and this tag wins only
when it reaches a later fiscal year than the listed tags.
