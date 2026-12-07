# ADR-432: Rescale diluted shares only when the identity and the cover page agree

- **Status:** Accepted; implemented in `98d9d38c9`, deployed in `51c6b3127` (implementation review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 372 under standing autonomy
- **Evidence:** FINDING-360 (pre-registered; 34 of 35 cover-referenced scale years are `shares_scale`)
- **Related:** ADR-430, FINDING-359, ADR-022, ADR-029 (Piotroski), FINDING-322
- **Numbering:** ADR-431 is left for the peer's offline original-filing panel ADR. That ADR is
  numbered 430 in its unpublished worktree and has to be renumbered, because master already has
  an ADR-430.

## Context

FINDING-359 found issuer-years where `ρ = eps × shares_diluted / net_income` sits near 10^(3k).
ADR-430 drops every gross year from own-history multiples, and drops DCF when the latest year
is gross. It does not repair them. Piotroski's no-dilution test (`quality.py`) compares
`shares_diluted` across adjacent years and has no guard. A filer that tags one year's diluted
shares in thousands and the next in units flips that signal.

FINDING-360 used the same filing's cover-page `dei:EntityCommonStockSharesOutstanding` as an
independent reference. On 400 fresh names it found:
- 34 of 35 referenced scale years (21 issuers, 95% issuer-majority) were `shares_scale`: the
  repaired shares agree with the cover page and the raw shares do not.
- 15 of 16 checkable years agree with a clean neighbouring year.
- The control was 97.6%.
- The one exception, INVE, had a broken net income, and the cover check rejects it.

## Decision

`parse_company_facts_history` rescales `shares_diluted` for fiscal year `fy` by `10^(−3k)` only
when **all** of these hold. The rules are FINDING-360's frozen classifier, unchanged.
1. **Checkable:** EPS, shares and NI are finite and nonzero, and `|NI| ≥ $1M`.
2. **Identity gives a scale:** ρ is not consistent (`ρ ≤ 0` or `|ln ρ| > ln 1.25`), and
   `|ln ρ − 3k·ln 10| ≤ ln 1.25` for exactly one k ∈ {−2, −1, 1, 2}.
3. **Cover corroborates:** the filing that supplied the selected shares row (same `accn`)
   carries exactly one distinct positive `EntityCommonStockSharesOutstanding` value. The repaired
   shares are within a factor of 2 of it, and the raw shares are not.
4. **No neighbour contradicts:** if fy−1 or fy+1 is a consistent year (judged on raw values), at
   least one such neighbour's shares are within a factor of 2 of the repaired shares. Only
   revenue-anchored fiscal years count, which is the same set FINDING-360's runner saw.

A repaired year records the applied `k` in a new `AnnualFundamentals.shares_scale_repair`
field, which is excluded from serialization when None. The repair is therefore visible and
auditable, not silent. EPS, NI and every other field are untouched. A year that fails any
condition keeps its filed value, and ADR-430 continues to exclude it if it is gross. That
includes multi-class filers with no single cover value, NI-broken years like INVE, and years
whose neighbour contradicts the repair.

The repair lives in a new module, `app/data/shares_scale.py`. `app/data/fundamentals.py` is not
in the sealed ADR-418/424 `POLICY_PATHS`, and the sealed evaluator reads a pinned pool blob, so
this change cannot touch the February 11 evaluation.

## Consequences

- **Positive:** Corroborated years return to own-history P/E and P/S, DCF and Piotroski with
  correct share counts. ADR-430 then stops excluding them, because a repaired year is
  consistent by construction, up to floating-point error at the ln 1.25 edge, which the
  ln 2 gross bar absorbs.
- **Negative:** The parser now reads one `dei` fact. A filer whose cover page is itself
  mis-scaled the same way is not repaired, which is conservative. The repair is a data
  transform, not a correctness claim (rule 6). Its provenance field says so.
- **Not addressed:** `anchored_fundamentals.py`, the peer's point-in-time parser, has the same
  shares selection and no repair. That is the peer's call when it publishes. FINDING-359's
  sub-annual-EPS and sign clusters are also not addressed. Piotroski still compares years
  on different scales when the mis-scaled one has no single cover value (multi-class filers),
  as it did before this ADR.
- **Deployment:** after merge, dispatch the fundamental sweep and record the effect here: years
  repaired, value and quality scores changed, and how much of ADR-430's gross-latest set is
  recovered.

## Review

Implementation review by the data-engineer agent: **APPROVE WITH CHANGES**, all applied.
- `float | None` is narrowed before the rescale.
- Malformed `dei` rows are skipped. That covers a missing or non-numeric `val` and a missing
  `accn`, and it means one bad cover fact cannot fail a whole symbol's parse.
- The accn link has a test: a restating filing's cover value is used, and an unrelated filing's
  is ignored.
- Neighbours are restricted to revenue-anchored years.

The reviewer confirmed that nothing in `POLICY_PATHS` changes, and that `exclude_if` keeps
`model_dump`/`history_sha` byte-identical for unrepaired years. ADR-421/423 replays are
therefore unaffected. Downstream tests show that a repaired year clears ADR-430's gross flag
and restores Piotroski's no-dilution signal.

## Observed after deployment

Sweep run 47859649581 produced pool commit `51c6b3127`. It is compared with pool `eed74f2f6`
(at `98d9d38c9`) on the 4268 names whose fiscal year is unchanged.

| | Value |
|---|---:|
| Gross-latest (ADR-430) flagged names | 141 → 111 (30 recovered, 0 newly gross) |
| Recovered names that are now value-scored | 26 of 30 (e.g. GOGO, OM, CYTK, IOVA, NEON, CRMD, MCD) |
| Quality / F-score changes | 11 (3 up, 8 down) |
| Scored names | 3105 → 3135 |
| Combined-score top quintile | 621 → 627; overlap 614 (entered incl. CRMD, NEON, OM) |

All 11 quality changes are Piotroski scores, and quality takes no price input, so they are
attributable to this ADR. Eight went down. In those cases a prior year's shares had been
tagged in thousands, which made the share count look like it shrank and wrongly passed the
no-dilution test. Repairing the year exposes the real dilution (e.g. CRMD 6→5, LINC 7→6).

**Value-score changes are not attributable.** 1020 value scores changed, but the earlier pool
was swept at 09:01Z, before Monday's open, and this one at 16:15Z, during trading. Current
prices therefore moved for every name. ADR-430's comparison did not have this confound,
because both of its sweeps ran outside market hours. Only the 30 recovered gross-latest names
are a clean value-side effect.

## Alternatives considered

- **Repair on the identity alone:** rejected. It cannot tell shares-in-thousands from
  NI-in-thousands. FINDING-360's INVE shows that both happen.
- **Repair on the cover alone (always use cover when it disagrees):** rejected. The cover is a
  point-in-time count near the filing date, not a weighted average. Splits and issuance make it
  differ legitimately (2.4% of consistent years disagree).
- **Replace shares with the cover value:** rejected for the same reason. Rescaling keeps the
  filer's weighted-average figure.
- **Do nothing (keep ADR-430's exclusion only):** rejected by FINDING-360's pre-stated rule, and
  Piotroski's dilution signal stays exposed.

## Reversal

Delete `app/data/shares_scale.py` and its call in `parse_company_facts_history`. Remove the
`shares_scale_repair` field. Delete `tests/unit/test_shares_scale.py`. Re-dispatch the sweep.
