# ADR-488 — Attribute monthly source disclosures to the holding period

Accepted for synthetic implementation only, 2026-12-22. Addresses the two
open attribution issues in FINDING-397. ADR-480 remains proposed.

## Decision before tests

ADR-480 §§2.5–2.9 require fallback identities and flag counts by formation.
Ever having held a class cannot establish exposure at its later exit.
Record each source flag occurrence once per step in the July–June year of
booking. Preserve simultaneous flags and repeated occurrences. For an
unusable ending use the first zero month, and distinguish those provenance
flags from booked steps. Never imply that later proceeds were received.
Pending acquisitions without ending steps have no invented source flags.

For each traded June in each leg include only its targets. A fallback is
experienced if the last close is at or after formation and strictly before
the next June cutoff. Its first missing month then lies in that holding year.
Retain the sorted union in the existing headline. Include empty counts for
flag-free years and no accounts on refused evaluations. Count steps, not
carried months. The carry gate stays separate.

## Alternatives and acceptance

A panel-wide count includes unheld classes. Replaying the account after the
attempt is prohibited. Instead retain sparse metadata during panel assembly.
Independent research-expert pre-review approved synthetic checks of June
boundaries, earlier ownership, benchmark-only exposure, pending and delayed
endings, repeated flags and identical economics with and without metadata.
Require exact attribution with unchanged verdicts on controls. Reverse by
removing the sparse fields and projection before freeze, reopening both gaps.

No new economic selection, trial, source rule, calendar, price or cost.
The proposed GP/A top quintile versus EW comparison remains 180 months from
July 2011 to June 2026 at 10 bp one-way, calibrated one-sided p < .05 and
three strict Sharpe conditions. No actual window opened or run authorized.
