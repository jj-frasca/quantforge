# ADR-434: Sweep one primary ticker per issuer so valuation uses the common-stock price

- **Status:** Accepted; implemented in `149c39eed`, deployed in `348f73ba0` (implementation review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 372 under standing autonomy
- **Related:** ADR-029 (fundamentals division), ADR-026 (CIK-bounded pool), ADR-030 (single
  writer), ADR-418 (sealed portfolio: unaffected, pinned pool blob), FINDING-358 (excluded
  dashed tickers from its sample for this reason)

## Context

The fundamental sweep walks every ticker in SEC's `company_tickers.json`, which has 1,424 CIKs
with more than one ticker. `merge_fundamental_records` keeps one row per CIK, and when the
fiscal years tie, the later-merged row wins. Which ticker represents an issuer therefore
depends on shard and merge order, and it is often a preferred, warrant, right, note or unit.
The pool at `a0a915ee2` holds BAC-PO (not BAC), JPM-PL (not JPM), F-PD, TMUSZ, CHTRP and
SCLXW. There are 120 dashed tickers and 194 five-letter W/R/U/P/Z/L/O tickers, and 46 of them
sit in the combined-score top quintile.

The valuation join prices the record with **that ticker's** bars and divides the price into
**common-share** EPS and per-share DCF value. A $25 preferred against JPM's EPS gives a P/E of
about 1, which is why JPM-PL's value score is 0.986 and CHTRP's is 0.990. These are artifacts.
They sit at the top of the value ranking that charter priority #4's quality+value portfolio is
built from.

SEC lists the primary ticker first within each CIK (BAC before BML-PG, JPM before JPM-PC,
TMUS before TMUSZ, CHTR before CHTRP, SCLX before SCLXW, GOOGL before GOOG). This was checked
against the live file on 2026-12-07. Of the 1,424 multi-ticker CIKs, 21 list a non-common-
looking ticker first. Some of those are legitimate dual classes (BRK-B, BF-B). The rest are
issuers whose only listed securities are preferreds (e.g. the PG&E utility subsidiary,
SCE-PM).

## Decision

- `SecEdgarFundamentalsSource.primary_tickers()` returns the first-listed ticker per CIK, in
  the file's numeric key order, sorted. `all_tickers()` is unchanged.
- `fundamental_sweep.py` shards `primary_tickers()` instead of `all_tickers()`.
- The merge is unchanged. On the next full sweep, each issuer's primary-ticker record replaces
  the secondary one, because both come from the same CIK's facts, so the fiscal year ties
  (or the primary's is higher) and incoming wins. A test now pins that behaviour.
- **Known residual:** the sweep no longer visits secondary tickers, and the merge evicts only
  by CIK. A secondary row whose primary ticker never produces a record therefore stays in the
  pool indefinitely, with its artifact value score. Causes include a failing EDGAR fetch and a
  history with no annual years. The deployment section counts these rows. **Pre-stated
  follow-up rule:** if more than 25 non-common-looking symbols remain after the first sweep,
  or any remains in the combined-score top quintile, a follow-up ADR adds eviction of
  non-primary symbols at consolidation.

The sweep also gets cheaper, since it skips about 2,900 secondary tickers whose EDGAR facts
duplicated their issuer's.

## Consequences

- **Positive:** issuers are priced on their common stock, and artifact value scores leave the
  top of the ranking. The pool's symbols become the tickers that lab/hunt ranking and any
  portfolio would actually trade.
- **Negative:** issuers whose only listed security is a preferred keep a preferred-priced
  valuation. That is a smaller, separate eligibility question (21 CIKs, not all of them
  affected), and it is not addressed here.
- **Unchanged:** `edgar.py` and the sweep are not in `POLICY_PATHS`. The ADR-418 sealed
  evaluator reads a pinned pool blob.
- **Deployment:** dispatch the sweep and record the number of non-common-looking symbols
  (before → after), the top-quintile names that left, and the issuers still on a secondary
  ticker.

## Review

Implementation review by the data-engineer agent: **APPROVE WITH CHANGES**, all applied.
- The residual above is stated, with a pre-stated follow-up threshold. The reviewer preferred
  eviction now, but measuring first keeps the change smaller and reversible.
- A merge test pins BAC replacing BAC-PO on the same CIK.
- `_ensure_ticker_map` reloads when only `_ticker_to_cik` was preset, as FINDING-359's runner
  does.
- A test covers an issuer whose only listings are preferreds: it is kept, not dropped.

The reviewer confirmed that `_ticker_to_cik` is unchanged for existing callers, so the
FINDING-356–360 frozen results stand. Neither changed file is in `POLICY_PATHS`. ADR-371's
symbol-ambiguity refusal still applies if SEC ever reassigns a stale secondary symbol.

## Observed after deployment

Sweep run 47873551501 produced pool commit `348f73ba0`. It is compared with `a0a915ee2`.

| | Value |
|---|---:|
| Pool rows | 4268 → 4267 |
| Symbol swaps on the same CIK | 357 (e.g. BAC-PO→BAC, JPM-PL→JPM, CHTRP→CHTR, C-PR→C, CELG-RI→BMY) |
| Non-common-looking symbols (dashed, or 5-letter ending W/R/U/P/Z/L/O) | **314 → 30** |
| …of which in the combined-score top quintile | **46 → 3** (AHL-PD, BF-B, WBS-PG) |
| Scored names / top quintile | 3132 → 3211 / 626 → 642, overlap 568 |
| JPM value score | 0.986 (as JPM-PL) → 0.141 |

The 30 that remain fall into two groups:
- **25 are SEC's own first-listed ticker** for their CIK. That makes them legitimate dual-class
  primaries (BRK-B, GOOGL, BF-B, MOG-A, CRD-A, BH-A) or issuers whose only listed securities
  are preferreds or units (AHL-PD, ATH-PA, TRTN-PA, CODQL, …).
- **5 are stale** (IPCXR, LBRDP, LXP-PC, SWKHL, WBS-PG). Their CIK is no longer in SEC's ticker
  file at all.

That second group is part of a wider, pre-existing residual: **150 pool rows** belong to CIKs
absent from SEC's current ticker map (e.g. AVB, QRVO, KVUE, LEG, UTZ, ITGR). The sweep never
revisits them, so their scores freeze at their last sweep.

**Pre-stated follow-up rule: fired.** Both conditions hold: more than 25 remain, and three are
in the top quintile. Only WBS-PG is a stale secondary row in the top quintile. AHL-PD is a
preferred-only issuer, and BF-B is a dual-class primary. The follow-up is ADR-435. Removing
rows conflicts with the charter's "never drop data" rule, so that ADR has to mark rather than
delete.

## Alternatives considered

- **Suffix heuristic (drop dashed and five-letter W/R/U/P tickers):** rejected. Some
  legitimate common tickers are five letters ending in those letters, and the heuristic
  encodes exchange conventions SEC's own ordering already captures.
- **Prefer the shortest ticker in the merge:** rejected. GOOGL/GOOG and BRK-A/BRK-B show that
  length is not primacy, and the merge has no ordering information.
- **Use the submissions API `tickers` list:** equivalent information, but it costs another call
  per symbol, and the ticker map is already loaded.

## Reversal

Shard `all_tickers()` again in `fundamental_sweep.py` and delete `primary_tickers()` and its
tests. Secondary tickers will then reappear arbitrarily, as before.
