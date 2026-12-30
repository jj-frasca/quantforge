# ADR-587 — Does an inventory buildup precede weaker manufacturing margins?

**Accepted 30 December 2026 for historical development only, before outcome extraction.**
Director scope 08:50 UTC, independent research review accepted the revised
chronology, same-edition comparison and completeness rule. The only schema
example inspected was 2006 Q3, outside the test. No earlier QFR study found.

## Decision

Unsold goods can lead to discounts or lower production and less absorption of
fixed costs. Test one rule on one aggregate, all US manufacturing corporations
covered by Census QFR across all sizes. No industry search, fitted coefficients,
threshold sweep, portfolio, trading costs or strategy trials. This measures an
operating forecast. ADR-018 and ADR-036 financial gates remain unchanged.

Use the original US Census Bureau [quarterly publications](https://www.census.gov/econ/qfr/mmws/hist_publications.html)
and [manufacturing releases](https://www.census.gov/econ/qfr/mmws/hist_releases.html).
Use only published Census aggregates. Keep file hashes, source references,
release timestamps and the necessary aggregate cells. Analysis is our own.
No revised time series, interpolations, annualization or seasonal adjustment.

- Fix 15 consecutive origins from 2007 Q3 through 2011 Q1. For each edition
  verify the dated and timed release identifies availability of detailed
  publication tables and reconcile to its own full publication cover. Use
  the later of release and end of issue month, Eastern time. Target the first
  calendar quarter starting strictly afterward. Require its own original
  edition under the same availability rule by 31 December 2011. Never fetch
  a later issue to fill a gap.
- Use Table 1.0 net sales, receipts and operating revenues S and income or
  loss from operations O, and Table 1.1 end inventories I, in millions of
  dollars. Require unadjusted standalone quarters and a consistent universe
  and definition. Compare I/S with the year-earlier I/S in the same edition.
  A strict increase predicts O/S in the target's own issue below O/S in the
  origin issue. Otherwise predict unchanged or higher. Use integer cross
  products at published precision and positive sales. Exact ties are non-declines.
- Persistence carries forward the current margin, always predicting non-decline.
  Missing, suppressed, conflicting or incomparable inputs or timing fail the
  full panel. Report gaps and stop without a lead. Require all 15 before
  keeping the earliest origin per distinct target. Report unique targets,
  confusion counts, target seasons and correct calls against persistence.
  Only strictly more correct calls qualifies for further research. A majority
  of decline calls correct is the same hurdle, not independent confirmation.
- Reserve every edition from 2012 Q1 onward and every release after 2011
  outside this workspace and this decision. No opening, downloading, scoring
  or allocating those outcomes without separate independent review, director
  clearance and a new prospective protocol. This boundary makes no assertion
  about prior knowledge elsewhere.

## Alternatives and reversal

A recent revised series would give a longer sample but obscure what was known.
Year-over-year inventory intensity reduces seasonal distortion in the predictor.
Quarterly margin seasonality and the financial crisis can still dominate this
small dependent sample. A win cannot establish statistical significance or
after-cost alpha. To reverse, retire the rule and preserve the result and
trial history. No production dependency or investment decision follows.
