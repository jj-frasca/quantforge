# FINDING-368: in high-NI/revenue rows outside SIC 6, net income is mostly non-operating

- **Date:** 2026-12-08
- **Status:** Pre-registered census. **Verdict: GUARD_WARRANTED.**
- **Protocol:** `docs/evidence/FINDING-368/contract.md`, frozen in `ee21fe78c` before any fetch.
- **Evidence:** `docs/evidence/FINDING-368/result.json.gz` (gzip of the runner's `result.json`).
  The runner's SHA-256 `cd6b0a11…4f35` matches the frozen file. `repo_head` is `ee21fe78c`.
- **Pool:** `bd932a921`, the ADR-442 seal pool. S&P roster names are excluded (ADR-418 ∪ ADR-442).
- **Related:** FINDING-367 (exploratory census), FINDING-365 / ADR-441, ADR-442 (sealed cohort).

## Result

Population: 163 rows with NI/revenue > 0.5. Fetch failures 0, parse errors 0, 163 evaluated.

| Class | All | Full-pool top quintile |
|---|---|---|
| `SIC6_SCOPE` (descriptive only) | 114 | 45 |
| `NON_OPERATING_NI` (NI > 1.5 × max(OI, 0)) | 35 | 11 |
| `OPERATING_MARGIN` | 12 | 3 |
| `NO_OPERATING_INCOME` | 2 | 0 |
| `PERIOD_MISMATCH` | 0 | 0 |

Decision inputs:
- Non-SIC6 same-period issuers: 49. `NO_OPERATING_INCOME` is 2 of them (4.1%, cap 40%).
- Measurable M = 47 (threshold ≥ 30).
- `NON_OPERATING_NI` = 35 of 47 = **74.5%** (threshold ≥ 40% and ≥ 20 issuers).

The verdict is **GUARD_WARRANTED**. The median NI/OI over `NON_OPERATING_NI` rows with OI > 0 is
3.34.

## Reading

- **23 of the 35 `NON_OPERATING_NI` issuers have negative operating income.** These companies lose
  money on operations but carry positive net income, for example from a sale of assets, a royalty
  monetisation, a warrant remeasurement or a tax-allowance release. They enter the quality and
  value legs as profitable companies. In the top quintile they include CHRS, NXTT, RENT, AISP,
  ADVB and FRQN.
- The other 12 have positive OI that is a small fraction of NI. Examples are VISN (NI 2,284M on
  OI 48M), NTNX, PAAI, RIGL and AUPH.
- `OPERATING_MARGIN` (12) is the legitimately high-margin class, such as SUNB, KRYS and CRMD.
  CRMD was named as a possible one-off in FINDING-367. Its OI confirms that its margin is
  operational, so FINDING-367's hypothesis was wrong for that name.
- `SIC6_SCOPE` is 70% of the population and 76% of its top-quintile rows. This study does not tell
  a high margin apart from a narrow revenue tag there (see contract). It needs its own fetched test.

## What this does NOT establish

- It does not show that a guard improves returns. It shows that, for non-financial issuers, the
  scoring reads a non-operating result as an operating one in about three of four high-NI cases.
- The 1.5× threshold is a heuristic and was pre-stated.
- S&P roster names were excluded. FINDING-367 disclosed 8 of ADR-442's 94 selected names in the
  NI/revenue > 0.5 class. **The ADR-442 cohort stays as sealed.** Any guard applies only to cohorts
  sealed after it.

## Next

A separate ADR may propose an operating-income-based guard, for example a flag and OI-based
profitability in the quality leg. Tests come first and it gets a review. The guard must check the
POLICY_PATHS hash pins (ADR-418) and the ADR-442/444 manifest before touching any file.
