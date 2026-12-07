# FINDING-356 pre-run research review

Independent research-expert subagent, read-only, 2026-12-07, before any study fetch.
Verdict: **APPROVE WITH CHANGES.** Arm C split reconstruction (yfinance `Stock Splits`
= new/old on ex-date; earlier bars multiplied) confirmed correct; scope judged honest
(descriptive input sensitivity, zero economic trials).

Required changes and disposition (all applied before the freeze commit):
1. Pin the pool (`git show 0c8510e33:`), record pool/roster hashes — applied.
2. Exclude same-issuer tickers of ADR-418 roster members (preferreds/warrants) — applied
   by roster-CIK exclusion; the parent's dry run then found `MKC-V` (McCormick, CIK-deduped
   in the pool under a non-roster ticker) still admitted, so CIKs now come from SEC's live
   ticker map too, and every `-` ticker is excluded (quote not in common EPS basis).
3. Record each arm's current price, flag mismatch > 1e-9 relative — applied.
4. Explicit non-finite/non-positive close and split rejection; sort like production; UTC
   dates like production — applied.
5. Write rows before summarizing; guard n<5 and zero-variance Spearman — applied.
6. Add small/mid-cap and within-sample-quintile caveats — applied.
7. Remove `__pycache__` from an import-only dry run (no `main()` ran) — applied.
