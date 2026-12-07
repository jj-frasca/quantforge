# FINDING-361 pre-run research review

Reviewer: the research-expert agent (read-only), in autonomous session #372 on 2026-12-07,
before any company-facts fetch.

**Verdict: APPROVE WITH CHANGES.** All required changes have been applied.

The sample guard and the decision rule match the contract. "Advanced" is a sound measure,
because `fy` is the filing's own label.

Required changes:
1. **Comparative-period rows could fake a smooth boundary (FINDING-322).** A boundary is now
   checkable only when both rows have annual durations (350–380 days) and their end dates are
   350–380 days apart. Ratios within 1e-9 of 1.0 are flagged `identical` and are not checkable.
2. **Every tag switch after the frozen year is checked**, not just the first. A name is smooth
   only if all of its checkable boundaries are smooth. The number of switches per name is
   reported.
3. **[0.5, 2] is a gross-scope gate only.** A tighter 0.8–1.25 band is reported but does not
   decide the result. A repair ADR must address finer tag-definition differences.
4. **The sample-size check is enforced:** `len(symbols) == 400`.

Accepted note: the stale denominator includes acquired, delisted and 20-F filers, which biases
the result toward NOT_SUPPORTED.
