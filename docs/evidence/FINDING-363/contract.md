# FINDING-363 pre-registered measurement: how often does `_annual_facts` select a non-annual or comparative-period row?

This protocol was frozen and committed before any company-facts fetch for this study, in
autonomous Claude session #373 on 2026-12-07. The runner is `runner.py` beside this file.

## Question

FINDING-322 showed on synthetic inputs that `_annual_facts` keeps the last row per `fy`
among FY 10-K rows (sorted by `filed`, input order breaking ties) without checking the
row's period. A 10-K labelled `fy = 2025` also carries:
- comparative rows for 2024 and 2023 under the same `fy`;
- sometimes a fourth-quarter row.

Any of these can be the one selected. FINDING-359 found a cluster of sub-annual EPS years
(ρ ≈ 0.25), which is consistent with this. FINDING-322 left the real incidence unmeasured
and required one before any runtime change. This study measures that incidence on real
CompanyFacts, and checks whether a simple repair has a safe candidate: take, from the same
accession, the annual row with the latest `end`.

## Sample (fresh, never inspected)

The ordering is the same frozen one as FINDING-358 through FINDING-361, built from
`data/fundamentals_pool.json` at `git show a41767414:`. It keeps rows with a non-null
`combined_score`, and excludes:
- the ADR-418 roster and its CIKs;
- dashed tickers;
- FINDING-356's 150 names.

It is sorted by `sha256(symbol)`. Earlier studies used positions 0–1649. **This study uses
positions 1650–2049 (400 names).** Before any fetch, the runner aborts unless all four
earlier slices equal their recorded samples. The list's SHA-256 is recorded.

## Measurement

The concepts are:
- revenue (`_REVENUE_TAGS`), net income and diluted/basic EPS, which are duration facts;
- total assets (`Assets`), which is an instant fact.

For each concept, the production `_annual_facts(gaap, tags, unit)` is called unchanged. The
runner records every selected row (every fiscal year, not only the latest). Each selected
row is compared with the rows of the same tag, `fp = FY`, 10-K form and **same accession**.
It is classified as follows:
- `NO_PERIOD`: any concept with a missing `end`, or a duration concept with a missing `start`.
- `SUB_ANNUAL` or `OVER_ANNUAL`: a duration concept lasting under 350 or over 380 days.
- `COMPARATIVE`: the row's `end` is earlier than the latest `end` among same-accession peers.
  For duration concepts, only annual peers (350–380 days) count.
- `OK`: anything else.

**Repair candidate:** the same-accession peer with the latest `end`, restricted to annual
peers for duration concepts. It is checked as follows:
- **availability:** a candidate exists;
- **neighbour gap:** the candidate's `end` is 350–380 days after the previous fiscal year's
  candidate `end`, when that year was selected.

**Control:** `OK` rows must pass the same neighbour-gap check.

Also reported. These are descriptive only and do not enter the verdict:
- defects in the latest selected year only, as rows and as issuers;
- counts by concept and class;
- candidate availability and gap-pass rate for each class separately (`NO_PERIOD` and
  `OVER_ANNUAL` rows may have no annual peer);
- materiality: defective rows whose value differs from the candidate's, overall and for the
  latest year;
- concentration: the largest single issuer's share of defective rows, and the per-issuer
  defect rate.

Each stored row keeps `tag`, `accn`, `form`, `filed`, `start` and `end` for both the selected
row and the candidate, so 10-K/A partial amendments can be audited.

## Decision rule

- **INCONCLUSIVE** if there are fewer than 20 defective rows or fewer than 8 defective
  issuers.
- **ADR_WARRANTED** if all of the following hold:
  - the defective-row rate is at least 0.5% of selected rows;
  - a candidate is available for at least 95% of defective rows;
  - the neighbour-gap check passes for at least 90% of the checkable candidates;
  - the control passes for at least 95%.

  A repair ADR will then propose the same-accession latest-end selection inside
  `_annual_facts`, with tests first and review. It must consider:
  - instant versus duration concepts;
  - 52/53-week years (the 350–380 day band);
  - amended 10-K/As;
  - the hash-pinned paths. `fundamentals.py` is **not** in `POLICY_PATHS`, but check again
    before implementing.
- **NOT_WARRANTED** otherwise. No parser change. The defect classes are recorded for the
  FINDING-322 ledger.

## Bias and limits

- Rows are counted, not weighted by score impact. A defect in an old year matters less than
  one in the latest year, so the latest-year counts are reported separately.
- A `COMPARATIVE` row whose value equals the candidate's is still counted as a defect,
  because its `end` is wrong. Value equality is visible in the stored rows.
- `fy` is the filing's own label (FINDING-361 review). No rule here assigns fiscal years
  from `end.year`.
- Fetch failures are reported and not counted. Exceptions raised by the parser on the
  fetched data (`KeyError`, `TypeError`, `ValueError`) are reported separately as
  `parse_errors`, and those names are not counted either. Any other exception aborts the run.
- There are zero economic trials, returns or gates.

## Pre-run review

A pre-run review by the research-expert agent returned **APPROVE WITH CHANGES**. All of the
following changes are applied:
1. Fetch failures and parse errors are now separated, and a runner bug aborts the run.
2. Each stored row keeps audit fields for both the selected row and the candidate.
3. A missing `end` is classified as `NO_PERIOD` for every concept.
4. Availability and gap-pass rate are reported for each class.
5. Value-changing defects are reported.
6. Issuer concentration is reported.
7. This contract's wording on failures is corrected.

The frozen verdict rule is unchanged.
