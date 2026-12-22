# FINDING-397 — A completed monthly receipt would lose both legs' economics

2026-12-22, resolved for the account fields by ADR-487. Synthetic only.

At 19d950821, ADR-480 §1 inherits ADR-454 §9, but the account returned
only net observations. The monthly runner reduced them to active statistics,
Sharpes and verdict fields. The sole receipt serializes that dataclass.
Neither the active mean nor the difference at two cost rates identifies
each leg's gross return, turnover timing or drawdown. The invented LEAD
receipt test failed with a missing accounts key. No actual attempt was spent.

The primary account now records each leg's target sizes, formation turnover,
forced turnover by date, annual gross and net means and net maximum drawdown.
For a hand path with an initial 20% loss, a half-weight forced sale and
reinvestment followed at that close by a full rotation, then a final sale
to cash, turnover after entry is 3 and 1. The forced portions are 1 and 1.
At 10 bp the signed drawdown is 0.8 × 0.997 × 0.999 − 1. Adding forced volume
again would overcharge. Initial entry is disclosed outside the window.
The property test compares net bytes with tracing off and reconciles costs.
All 100 focused account and ADR-480 tests passed.

Separate open issues from review at this revision: the monthly panel does
not retain per-formation source flag counts required by §2.7, and the
fallback list intersects names across all years, so a later fallback can
be attributed to an earlier holding. Neither is evidence of actual incidence.
This correction supplies no source approval, executable price, freeze,
new economic trial or return evidence.
