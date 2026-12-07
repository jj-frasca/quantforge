# FINDING-360 pre-registered measurement: which operand is mis-scaled in ρ ≈ 10^3k years?

Frozen and committed before any company-facts fetch for this study (autonomous Claude session
#371, 2026-12-07). The runner is `runner.py` beside this file.

## Question

FINDING-359 found 35 gross issuer-years where `ρ = eps × shares_diluted / net_income` sits near
10⁻⁶, 10⁻³ or 10³, and said the identity "cannot by itself tell which operand is wrong". ADR-430
therefore drops those years from valuation. But the same shares feed Piotroski's no-dilution
test (`quality.py`), which ADR-430 does not guard, and a 10³ jump between adjacent years flips it.
If an independent fact identifies diluted shares as the broken operand, a repair would recover
the year instead of dropping it.

The independent fact is the cover-page `dei:EntityCommonStockSharesOutstanding` reported in
the same filing (`accn`) as the selected diluted-shares row. It is a point-in-time count near the
filing date, not a weighted average, so agreement means within a factor of 2, not equality. It
is separate from the us-gaap shares fact, so it can corroborate or contradict a 10³ error in it.

## Sample (fresh, never inspected)

The same frozen ordering as FINDING-358/359 (`data/fundamentals_pool.json` at `git show
a41767414:`, non-null `combined_score`, ADR-418 roster and its CIKs excluded, dashed tickers and
FINDING-356's 150 names excluded, ordered by `sha256(symbol)`; 2,582 eligible). FINDING-358
used positions 0–449 and FINDING-359 used 450–849. **This study uses positions 850–1249 (400
names).** The runner aborts before any fetch unless 0–449 and 450–849 equal those recorded
samples and the new list's SHA-256 equals
`ae0308cf7dbb68f3c9e20e99e1bbb5a6ee4190e5fe85395777e20c3848b31510`. No redraw.
FINDING-359's 35 years are exploratory and are not part of the decision.

Pre-run review (research-expert, APPROVE WITH CHANGES) applied: issuer-level rate, issuer floor
5→8, adjacent-year corroboration, explicit no-control case.

## Measurement

Production parser unchanged (`parse_company_facts_history`), pool CIK pinned. Evaluable years
follow FINDING-359: `eps`, `shares_diluted` and `net_income` nonzero and `|NI| ≥ $1M`.
- **consistent:** `ρ > 0` and `|ln ρ| ≤ ln 1.25`.
- **scale:** not consistent, and `ρ · 10^(−3k)` is consistent for some k ∈ {−2, −1, 1, 2}.
- **cover:** the single distinct `EntityCommonStockSharesOutstanding` value in the filing that
  supplied the selected shares row (same `accn`). No value, or more than one distinct value
  (multi-class or multi-date), means no reference.

For scale years with a cover value:
- **shares_scale:** `|ln(shares·10^(−3k)/cover)| ≤ ln 2` and `|ln(shares/cover)| > ln 2`.
- **other_operand:** raw shares agree with cover and repaired shares do not (EPS or NI is broken,
  as with FINDING-359's SNDA).
- **unresolved:** anything else.

**Control.** For consistent years with a cover value, the share of years where
`|ln(shares/cover)| ≤ ln 2`. This checks that cover is a valid reference.

**Adjacent-year corroboration.** For each `shares_scale` year, compare the repaired shares with
`shares_diluted` of the same issuer's consistent years at fy−1 and fy+1. It agrees if either is
within a factor of 2. No consistent neighbour means unchecked. This guards against the one case
that would falsely favour SUPPORTED: shares correct, but NI and the cover value both tagged in
thousands. That case gives ρ ≈ 10³ and a repaired-shares/cover match, and only a clean
neighbouring year exposes it.

## Decision rule

The estimand is conditional on `|NI| ≥ $1M`. That filter removes some NI-in-thousands years,
which slightly favours SUPPORTED. The adjacent check addresses that.

- **INCONCLUSIVE** if fewer than 10 scale years with a cover value, fewer than 8 issuers among
  them, no control years with a cover value, or the control rate is below 90%. Also
  INCONCLUSIVE if the year and issuer rates below both pass but no `shares_scale` year has a
  consistent neighbour.
- **SUPPORTED** if all three hold: at least 80% of scale years with a cover value are
  `shares_scale`; at least 80% of those issuers have a strict majority of their such years
  `shares_scale`, so no single cluster carries the rate; and at least 80% of checked
  `shares_scale` years agree with a neighbour. Then an ADR
  will propose that the parser rescale diluted shares by 10^(−3k) **only** when both the identity
  (scale k) and the same filing's cover value (shares_scale) agree for that year, and any
  consistent neighbouring year does not contradict it. Tests come
  first, with review. Years without corroboration stay as ADR-430 handles them.
- **NOT_SUPPORTED** otherwise. No change; ADR-430's exclusion stands.

Reported in all cases: the counts above, the distribution of k, and each scale year's row.
Fetch failures are reported and not counted. Zero economic trials, returns or gates.
