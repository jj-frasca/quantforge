# FINDING-359 pre-registered measurement: EPS × diluted shares vs net income

Frozen and committed before any fetch for this study (autonomous Claude session #370,
2026-12-07). The runner is `runner.py` beside this file.

## Question

The sweep's own-history P/E uses EDGAR EPS, and its P/S uses EDGAR diluted shares. Both come
from separate `_annual_facts` selections (FINDING-322), and nothing checks that they agree.
Per fiscal year, `EPS × diluted shares` should approximately equal net income. How often
does a real history break that identity grossly, for example through a unit or tagging error
(FINDING-358's KLXE: EPS −21,610,000), or EPS and shares in different split bases?

## Sample (fresh, never inspected)

Use FINDING-358's frozen ordering: `data/fundamentals_pool.json` at `git show a41767414:`,
non-null `combined_score`, excluding the ADR-418 roster and its CIKs, dashed tickers, and
FINDING-356's 150 names, ordered by `sha256(symbol)`. FINDING-358 used positions 0–449.
**This study uses positions 450–849 (400 names).** No redraw. The roster-CIK exclusion uses
SEC's live ticker map, so the runner aborts before any fetch unless positions 0–449 equal
FINDING-358's recorded sample **and** the 400-name list's SHA-256 (of its JSON) equals
`0152de578f3ed27d64dbb2c8ba8b45d20098ed2a089ffdd933f2e11e4905ed29`, fixed here. Only EDGAR is fetched (no
prices), with the pinned pool `cik`.

## Measurement

For each symbol, `SecEdgarFundamentalsSource.fetch_history` (production parser, unchanged).
A year is **evaluable** when `eps`, `shares_diluted` and `net_income` are all present and
nonzero, and `|net_income| ≥ 1,000,000`. Then `ρ = eps × shares_diluted / net_income`.
- **consistent:** `|ln ρ| ≤ ln 1.25`. This allows for preferred dividends, noncontrolling
  interest, basic versus diluted, and rounding.
- **gross:** `ρ ≤ 0` (sign disagreement) or `|ln ρ| > ln 2`.
- **moderate:** anything else.
- **rounding:** gross at the reported EPS but not gross at both `eps ± 0.005` (EPS is
  reported to the cent). Reported separately and left out of the decision numerator.

## Pre-stated reading (descriptive, plus one decision rule)

Reported: evaluable issuer-years; fractions consistent, moderate, rounding and gross; gross
split into sign (`ρ ≤ 0`, which preferred dividends or two-class EPS can cause legitimately
when net income is small) and magnitude; the top issuer's share of gross years; issuers with at
least one gross year; the gross `ρ` values. A gross `ρ` near 1000, 1/1000 or a split ratio
is reported, not used.

**Decision rule.** If at least 2% of evaluable issuer-years are gross, an ADR will propose
excluding gross years from the own-history valuation multiples, tests first with review.
Below 2%, no change; the result is recorded as measured incidence. Zero economic trials,
returns or gates. Fetch failures are reported and not counted. INCONCLUSIVE if fewer than
300 evaluable issuer-years.

## Review

Pre-run research review: APPROVE WITH CHANGES. Applied before the freeze commit: the sample is
frozen by hash with an abort-on-drift guard, a rounding-robust gross class, and the sign and
magnitude split plus the top-issuer share.
