# FINDING-357 pre-run research review

Independent research-expert subagent, read-only, 2026-12-07, before any study fetch.
Verdict: **APPROVE WITH CHANGES.** Ratio direction (q = before/after vs yfinance new/old)
confirmed for forward and reverse splits; no ADR-418 exposure (sample is FINDING-356's
roster-excluded splitters).

Required changes, all applied before the freeze commit:
1. Multi-split straddles: compare against R = product of all splits in
   (before.filed, after.filed], record n_splits_between; dedupe pairs.
2. Rounding-aware classification (EPS reported to the cent).
3. INCONCLUSIVE below 20 pairs / 10 splits; split-level >= 80% restated also required;
   tied majority = mixed; list every non-restated pair with its filed-minus-ex gap.
4. Commit contract and runner before running; result.json records repo HEAD.
Minor: tag-selection wording aligned; failures reported and not counted.

The same reviewer's ADR-429 pre-implementation review (APPROVE WITH CHANGES) required this
premise check and the ADR text changes applied in the same commit.
