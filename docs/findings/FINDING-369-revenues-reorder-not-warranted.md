# FINDING-369: a global "prefer `Revenues`" reorder is not warranted

- **Date:** 2026-12-08
- **Status:** Pre-registered sample. **Verdict: NOT_WARRANTED.** No parser change.
- **Protocol:** `docs/evidence/FINDING-369/contract.md`, frozen in `d0dc7be4d` before any fetch.
  The pre-run review was applied.
- **Evidence:** `docs/evidence/FINDING-369/result.json.gz`. The runner's SHA-256 is `df739991…af37`,
  matching the frozen file. `repo_head` is `d0dc7be4d`.
- **Pool:** `bd932a921`. The sample is 500 of 1,963 rows whose stored revenue tag is
  `RevenueFromContractWithCustomerExcludingAssessedTax` (RFCWC); roster names are excluded.
- **Related:** FINDING-361, FINDING-368, ADR-438, ADR-446

## Result

There were 0 fetch failures and 0 parse errors; all 500 rows were evaluated.

| Class | All | SIC 6 | non-SIC-6 | Full-pool top quintile |
|---|---|---|---|---|
| `NO_REVENUES_ROW` | 409 | 42 | 367 | 98 |
| `EQUIVALENT` (0.98–1.02) | 50 | 3 | 47 | 12 |
| `WIDER_MINOR` (1.02–1.25) | 17 | 5 | 12 | 4 |
| `NARROW` (> 1.25) | 19 | 14 | 5 | 2 |
| `SMALLER` (< 0.98) | 5 | 2 | 3 | 2 |
| `VINTAGE_DRIFT`, `REORDER_INAPPLICABLE`, `PERIOD_MISMATCH` | 0 | 0 | 0 | 0 |

The checks behind the verdict:
- B (rows where both tags cover the same period) = 91.
- `NARROW` = 19 against the floor of 20, so it **fails**. As a share of B it is 20.9%, which passes
  the 10% test.
- `SMALLER` = 5. The 95% Clopper–Pearson upper bound is 12.4% against the cap of 5%, so it **fails**.

Both tests fail, so the verdict is **NOT_WARRANTED**.

Extras, which decide nothing:
- The median R over `NARROW` is 2.21. 18 of the 19 have a `Revenues` row for fy − 1.
- The median R over `WIDER_MINOR` is 1.10.
- The minimum R over `SMALLER` is 0.001 (TYGO). That looks like a scale error in the filer's
  `Revenues` tag. The other `SMALLER` rows are NOMA 0.007, AWCA 0.17, OWL 0.20 and PTN 0.67.

## Reading

- **Most RFCWC filers do not file `Revenues` for the same year at all** (409 of 500). So a reorder
  would change little, and where it would act, it acts both ways. In 5 of 91 cases `Revenues` is
  *smaller* than the contract figure, sometimes by orders of magnitude. Putting `Revenues` first
  everywhere would import those errors.
- **The narrow-scope problem is real, but it is concentrated in SIC 6.** 14 of the 19 `NARROW` rows
  are REITs and financials: KRC 58×, HR 42×, OPRT 49×, KBSR 15×, HSDT 11×, SITC 6.8×, VOYA 3.6×,
  CMCT 2.9× and others. In SIC 6, `NARROW` is 14 of 24 same-period rows. This split is
  descriptive. The contract forbids choosing a SIC-6-scoped remedy from it without a new
  pre-registration.
- Two top-quintile names (KRC, SITC) are ranked on a revenue 7–58× too small. The quality and value
  legs read their P/S and gross profitability from it.

## What this does NOT establish

- That a SIC-6-scoped preference for `Revenues` would be safe. Within SIC 6, 2 of 24 rows were
  `SMALLER` (AWCA, OWL). A scoped rule needs its own protocol, on a fresh sample (positions 500
  onward of this ordering, or the roster), with the same safety bound.
- Whether a value-leg exclusion for SIC 6 is better than any tag rule. That is a methodology
  question (ADR-022/029).

## Next (candidates, not started)

1. Pre-register a SIC-6-only test on a fresh sample: does the scoped reorder pass both a `NARROW`
   floor and the `SMALLER` safety bound?
2. Or write an ADR that compares scoping the value legs out of SIC 6 (REIT and bank P/S and
   gross profitability are not comparable to an operating company's) against the tag route.
   Either way, the change applies only to future cohorts. ADR-418 and ADR-442 stay as sealed.
