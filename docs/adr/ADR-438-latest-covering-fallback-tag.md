# ADR-438: Choose the fallback tag whose annual series reaches the latest fiscal year

- **Status:** Accepted; implemented in `35b6048c4`, deployed in `0b584aa22` (implementation review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 373 under standing autonomy
- **Trigger:** ADR-437's deployment residue
- **Related:** ADR-017, ADR-437, FINDING-361, FINDING-363, ADR-436

## Context

Every EDGAR concept has an ordered list of fallback tags, and the parser took the **first tag
with any FY rows** (ADR-017). Before ADR-437, a tag whose recent years held only
fourth-quarter rows still "matched" through those rows. ADR-437 correctly rejects them, but
the first-match rule then stops at the old annual rows. For example, GE's
`RevenueFromContractWithCustomerExcludingAssessedTax` is annual only through 2018. After
that it has quarters only, while `Revenues` is annual through 2025, so GE's history ended
in 2018.

`merge_fundamental_records` keeps the row with the higher fiscal-year label. So in 45 pool
rows the old quarter-based row outlived the re-sweep, and ADR-437's invariant failed: 394
out-of-band spans remained.

FINDING-361 found that a **per-year** merge across tags is unsafe. `Revenues` and RFCWC
differ in scope by 3–65× for REITs, lessors and financials. This ADR does not merge across
tags.

## Decision

`_chosen_tag_rows(gaap, tags, unit)` builds each fallback tag's admitted annual series with
the unchanged ADR-437 rules (`_tag_annual_rows`). It then picks the **one tag whose series
reaches the latest fiscal year**. On a tie, the earlier tag in the list wins, so a current
first tag behaves exactly as before. The whole history comes from that tag.

`_annual_facts` and `_selected_flow_rows` both use the chooser, so flow-fact attribution
(ADR-419) names the tag actually used. The rule applies to every concept with fallbacks:
revenue, EPS (diluted → basic), shares, OCF, long-term debt, COGS and equity.

## Alternatives considered

- **First tag with admitted rows (status quo after ADR-437).** Rejected. It freezes histories
  at the last year a tag was annual.
- **Per-year merge across tags.** Rejected by FINDING-361: it splices scope breaks into one
  series.
- **Change the merge to accept a lower fiscal year.** Rejected. That rule protects the pool
  against a partial or failed fetch replacing a good row, and the cause here is the tag choice.

## Consequences

- **Positive:**
  - GE is current again (2025, $45.9B under `Revenues`).
  - ELS now reads total revenue, $1.53B for 2025, instead of the RFCWC subset frozen in 2020.
  - PYPL is current (2025, $33.2B).
  - Some of FINDING-361's stale names return to valuation through a single, internally
    consistent tag, so ADR-436 no longer withholds their value scores.
- **Negative:** a switched series can be shorter, because the later tag may start later. Its
  scope can also differ from the first tag's: `Revenues` versus RFCWC, or `LongTermDebt`
  versus `LongTermDebtNoncurrent`. Scope is consistent within the history, but not across
  issuers that use different tags, which was already true.
- **Known limits, not addressed:**
  - Some filers tag the current annual value on a context with a quarter-length start. LHX
    FY2025 is $21.87B over 90 days. ADR-437 drops that year, so LHX is one year behind.
  - Names with no current row under any listed tag (HAL, RH, PMT, CVLG) stay stale. ADR-436
    withholds their value scores. Whether `_REVENUE_TAGS` is missing a tag is a separate
    question.
- **Unchanged:** no `POLICY_PATHS` file is touched, and the sealed evaluators read pinned
  blobs. `anchored_fundamentals._select` (ADR-421) still takes the first tag present in its
  anchor filing. That divergence is intended: ADR-421 evaluates one named original filing,
  where the question is what that filing reported. It is not about choosing a series.
- **Independent per-concept choice:** EPS and shares choose their tags independently, so
  basic EPS can now pair with diluted shares. The basic/diluted gap is far smaller than the
  ADR-430 gross threshold (log 2) and the ADR-432 consistency band (log 1.25), and the pairing
  was already possible.
- **Pre-stated deployment expectation:**
  - Most of the 45 residual rows are replaced. Every row that is replaced has no flow-fact
    span outside 350–380 days.
  - Any row still carrying an out-of-band span must be byte-identical to the pre-deployment
    pool, and its re-swept fiscal year must be lower than the stored one. Every such row will
    be listed.
  - Record the number of rows whose chosen revenue tag changed, and EPS tag changed. Only
    revenue, NI and EPS tags are stored in the pool.
  - Record the number of names whose stored history got shorter, and the number that newly
    lost a value score.

## How to reverse

Replace `_chosen_tag_rows` with a first-non-empty loop over `_tag_annual_rows`, delete
`test_latest_covering_tag.py`, and re-sweep.

## Review

Implementation review by the data-engineer agent: **APPROVE WITH CHANGES**, all applied.
- The reviewer confirmed that the refactor preserves ADR-437 exactly. Tags that are missing or
  have nothing admitted return `[]`, ties keep tag order, and the snapshot path uses the same
  chooser.
- Tests were added for:
  - a later tag whose only newer row is a quarter, which must not win;
  - a third tag winning;
  - EPS falling back from diluted to basic;
  - an instant concept (long-term debt);
  - the snapshot path.
- The deployment expectation now covers EPS tag switches, history truncation and newly
  withheld value scores.
- The ADR-421 divergence is documented.

## Observed after deployment

Sweep run 47928937278 produced pool commit `0b584aa22`. Compared with the ADR-437 pool
`851c22ea8`:

| | Value |
|---|---|
| Rows whose stored revenue tag changed | **189**, every one to a later fiscal year (fy up 189, down 0) |
| Rows whose stored EPS tag changed | 12 |
| Rows whose stored history got shorter | 25 |
| Value score newly gained / newly lost | **152** / 7 |
| Combined-scored rows | 2,899 → **3,044** |
| Shard errors | unchanged from the ADR-437 sweep |
| Rows still holding out-of-band flow spans | 45 → **41** |

GE left the residual list; its row is now FY2025 under `Revenues`. Most of the 152 regained
value scores are FINDING-361-type names whose first tag froze. They now come back through
one consistent tag, below ADR-436's staleness threshold.

**Pre-stated check.** All 41 remaining rows are byte-identical to the pre-deployment pool, as
the expectation allowed. Spot-checked: LHX re-sweeps to FY2024 against a stored FY2025, the
quarter-length context case. In every one of the 41, the defective span is in the **latest**
stored year. 13 are combined-scored and none is in the top quintile.

They persist because `merge_fundamental_records` keeps the higher fiscal year, so no future
sweep under the current rules will replace them. The rows are:

ENRT, PMT, SVIA, RH, STRZ, TXCP, ASST, BXMT, GIW, GNVR, NXNT, ANAB, CVLG, LHX, UNG, WW, XBP,
BNC, FERG, MBIO, ORA, IMMX, LYTS, CHRS, CPRT, BALY, BNO, PKE, SKYD, THRC, TLPH, GYRO, GIX,
IGC, PDFS, SGRY, SGA, WOLF, SUND, CATX, CLPR.

A follow-up guard is warranted: withhold scores on a row whose stored latest-year flow fact is
out of band, because the current parser cannot have produced it.
