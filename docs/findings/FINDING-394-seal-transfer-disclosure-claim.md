# FINDING-394: Filing proximity does not verify a class transfer

- **Date:** 2026-12-21
- **Status:** Resolved by ADR-484; disclosure certainty only.
- **Reviewed source:** f308b1c44, `seal_exit_disclosure.classify`.

A same-CIK issuer Form 25 and 8-A12B accepted within three days received the category
`venue_transfer_filed`. The registration contributes its timestamp only. Neither its
security class nor the venue is checked, and an unread removal class also qualifies.
Issuer identity and nearby acceptance timestamps cannot establish security-class
continuity. The production script does not fetch registration class text.

Independent invented witnesses reproduced the overstatement. An unread Form 25 alone
is `unknown`; adding a same-day 8-A12B changes it to `venue_transfer_filed`. A common-stock
removal with an explicitly unrelated notes registration in the supplied mapping also
receives that category, because the registration class is not used for pairing. This
last case is a direct-function witness of missing linkage, not a production script
claim that registration text was acquired. No actual issuer misclassification, changed
seal or economic consequence is established.

ADR-484 preserves the heuristic and all filing evidence, but names its inference
`possible_venue_transfer` and discloses the missing class/venue linkage. The dated
four-name cohort-1 output remains historical, explicitly qualified; no collection was
repeated. Review flagged filings before concluding cessation or continuity.

TDD: the unread/common-stock witnesses failed on the original definite category
(2 failures, 29 deselected), then passed after the rename. The unclear-class case is
an additional control. Existing script, timing, precedence and debt tests are retained.
Independent pre-review and RED/GREEN receipts are in `docs/evidence/ADR-484/`.

The research/paper scorecard's five Git objects are unchanged from the preceding
session; no closed study or scorecard payload was rerun. The demonstrated economic
obstacle remains a complete qualified point-in-time input/account route. ADR-480 is
Proposed, unfrozen and unrun. Actual decoded SUB/NUM dimensions (including rejected
rows and widths), accumulated filings/SIC dimensions, designated worker resources
and canonical receipt, outside source/construction/estimand review and an accepted
freeze remain required. The completed ADR-482 capacity attempt supplies no actual
corpus qualification and must not be repeated.

**Alpha evidence did not improve.** This is a disclosure correction with zero new
economic trials, selections or untouched evaluation windows, not a negative strategy
result. The next economic comparison remains the eligible owner's registered
ADR-480 GP-top-quintile versus equal-weight universe, July 2011–June 2026 (180 months),
net of 10 bp one-way turnover, after every prerequisite and with the fixed calibrated
test and strict criteria. This exposed role continues abstaining from ADR-454 and
its same-rule successor. All frozen cohorts, timing roots and future evaluation dates
remain unchanged.
