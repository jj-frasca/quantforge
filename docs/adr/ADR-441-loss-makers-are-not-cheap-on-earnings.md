# ADR-441: Count non-positive earnings and cash flow as zero cheapness, not as missing

- **Status:** Accepted and implemented (session 374). The pre-implementation and implementation
  research reviews both returned APPROVE WITH CHANGES; both sets of changes are folded in below.
  Deployed by sweep 47967541171 (pool `ca6cee1f7`); the deployment is recorded below.
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 373 under standing autonomy (proposal); implementation is
  left to a later session after review
- **Trigger:** FINDING-365 (exploratory)
- **Related:** ADR-022 (UndervaluationScore), ADR-029 (combined = quality × value), ADR-430, ADR-418

## Context

`score_valuation` averages whichever of three components exist:
- own-history P/E cheapness;
- own-history P/S cheapness;
- DCF margin of safety.

It **drops** a component when it is "not meaningful". In particular:
- with non-positive EPS, P/E is dropped (`multiples.py:108`);
- with a non-positive base cash flow, DCF is dropped (`intrinsic_value.py:126`);
- with an intrinsic value per share of zero or below, margin of safety is dropped
  (`score.py:92`).

So a loss-making, cash-burning company is valued on own P/S alone, and scores 1.0 when today's
P/S is its historical low. FINDING-365 found this was true of **309 of the 649** names in the
full-pool combined-score top quintile. 322 of the 649 have non-positive EPS, and 245 score
exactly 1.00. A falling-knife pattern is therefore ranked as "good and cheap".

## Proposed decision (recommended option C)

When a component is excluded **because of a sign**, it is scored as **0 cheapness** instead of
being dropped:
- non-positive latest EPS: P/E cheapness = 0. An infinite P/E is the most expensive point of
  any history.
- non-positive DCF base cash flow, or intrinsic value per share at or below zero: margin of
  safety = 0, which is what the existing clamp would give a negative margin.

Components that are missing for **data** reasons are still dropped and do not penalise:
- EPS, shares or revenue unavailable;
- insufficient history for a percentile;
- the ADR-430 identity-gross exclusion;
- non-positive revenue, which is more often a parse defect than an economic state.

**ADR-430 takes precedence over the EPS sign.** When `identity_gross(latest)` holds, the EPS sign
cannot be trusted, so P/E is dropped, not zeroed. The same applies to the DCF base only when that
base is the net-income proxy. A reported FCF's sign does not depend on EPS or shares, so a
non-positive reported FCF still zeroes the margin of safety on a gross year (implementation review).

**Sign detection** is derived from data in `score.py`, never from flag strings:
`latest.eps <= 0` and `intrinsic.fcf_base <= 0`. The `ivps <= 0` branch cannot fire once
base > 0 and r > g, so it is not tested separately.

**Flags and versioning:** each sign-zero component adds its own flag. The valuation policy is
versioned, for example `valuation_policy: ADR-441` in flags or the manifest, so pre- and post-C
scores stay attributable.

**Known side effect, deliberate.** The DCF base is FCF first. A *profitable* company with
non-positive FCF, such as a heavy-capex filer, moves from "DCF dropped" to "margin of safety
= 0". That caps its value at 2/3. The reasoning is the same: a non-positive cash-flow base
means the DCF finds no margin of safety. The deployment must count these names.

Effect on the FINDING-365 class: a P/S-only loss-maker's value becomes mean(0, PS, 0) ≤ 1/3
instead of PS.

## Alternatives considered

- **A. Require at least 2 available components, else `value = None`.** This is simpler, but it
  drops profitable names that merely lack DCF history, and it treats "no earnings" as "unknown"
  rather than "not cheap on earnings".
- **B. A profitability gate on `combined_score`.** Set combined to None when NI ≤ 0. It is
  blunt: it mixes a quality judgement into the value leg, and the quality composite already
  scores profitability.
- **C. (recommended)** The sign-exclusions above become zero cheapness. This keeps every
  score defined, matches the "cheap = high" semantics, and changes only the sign cases.

## Consequences (expected; to be measured at deployment)

- Most of the 309 P/S-only loss-makers leave the full-pool top quintile.
- Roster-based rankings move little: 4 of 93 S&P top-quintile names are affected.
- `published_portfolio.py` and the ADR-418/424 evaluators read pinned blobs, so they are
  unchanged. Check `POLICY_PATHS` before editing `score.py`; it was not listed on 2026-12-07.
- The peer's ADR-431 constructed panel calls `compute_fundamental_record`. Its fixtures should
  be checked for losses before implementation, and the peer told through
  `CODEX_SESSION_HANDOFF.md`.
- **Research integrity (review):**
  - It may be claimed that the old score did not measure what ADR-022 describes, and that C
    deterministically removes most P/S-only loss-makers.
  - It may **not** be claimed that C improves returns, or that C was chosen over A or B on
    evidence; no returns were looked at.
  - Fama–French (1992) found high average returns among loss-making firms, a distress and
    size effect. C fixes the score's meaning, not its expected return.
  - C counts as a **specification trial** in trial accounting. Because FINDING-365's counts
    were already seen, the post-deployment count is a check that the change worked, not a
    test.
- **Not addressed:** collapsed *profitable* names at their own lowest P/S still score high.
  That is a separate falling-knife question and is deliberately not widened into this ADR.

## Implementation plan (next session)

1. Write tests first in `tests/unit/`, for:
   - sign-zero versus data-drop for P/E and DCF;
   - non-positive revenue still dropped;
   - ADR-430 gross-latest with negative EPS still dropped;
   - the FINDING-365 shape (loss, no DCF, P/S low → value ≤ 1/3);
   - a profitable row with negative FCF → margin of safety 0 (the deliberate side effect);
   - profitable rows with positive FCF unchanged;
   - the new flags and the policy version.
2. Edit `score.py`, not `multiples.py` or `intrinsic_value.py`. Read the existing flags or
   add explicit reason codes.
3. Run `make check-all`, get a data-engineer and research-expert implementation review, then
   commit.
4. Dispatch a sweep **after market close** and record the effect with
   `scripts/fundamentals_pool_diff.py`.

## Implementation (session 374)

- `score.py`: `VALUATION_POLICY = "ADR-441"`, two sign flags, `UndervaluationScore.valuation_policy`
  (default `"ADR-022"` for records serialised before this ADR).
- `record.py`: `FundamentalRecord.valuation_policy` (None when unpriced or swept before ADR-441), so
  pool rows stay attributable even when no sign case fired.
- Tests: `tests/unit/test_valuation_sign_zero_cheapness.py` (19, including a Hypothesis property
  that the score stays in [0, 1] and is ≤ 1/3 when both signs are non-positive).
- Behaviour the deployment must count, beyond the FINDING-365 class:
  - rows that previously had **no** component (loss, no P/S, no DCF) now score **0.0** instead of
    None, which changes the scored count and the quintile denominator;
  - a negative base with missing shares is now zeroed, since the sign is known whatever the share
    count;
  - `margin_of_safety = 0.0` with `intrinsic_value_per_share = None` is a new combination;
    `value_filter.py` treats it as before;
  - when the base is the net-income proxy, one accounting sign drives two of the three components.
    For a loss-maker this is acceptable, and the existing proxy flag discloses it.

## Observed after deployment (sweep 47967541171, pool 01f0778b5 → ca6cee1f7)

**The deployment is confounded by a vendor transient.**
- This sweep silently lost the yfinance price for the first ~50 symbols of every round-robin
  shard, which are the A–C tickers.
- Rows with value None and no flags rose from 34 to 387. That includes 45 S&P roster names, for
  example AAPL, ABBV and ADBE, against 0 before.
- The sweep swallows price failures without a flag. That is fixed separately (ADR-443).
- The pre-stated "value None falls" therefore failed for a reason unrelated to this ADR: 486 rows
  became None because they were unpriced, while 417 rows went from None to 0.0 as intended.

**Like-for-like, over the 2,763 rows priced in both pools:**

| | pre | post |
|---|---|---|
| top quintile (ceil n/5) | 553 | 553 |
| non-positive EPS in top quintile | 277 | **31** |
| `value_score = 1.00` in top quintile | 212 | **0** |

- **Value changes:** 1,188 down, 1,568 unchanged, 7 up. The 7 rises are explained by price drift
  between the two sweeps; ADR-441 can only lower a score.
- **Sign zeroes:** 1,172 rows carry the EPS sign-zero flag and 1,002 the cash-flow flag. 147 are
  profitable names with a non-positive cash-flow base, now capped at 2/3: this is the disclosed
  side effect.

**Pre-stated checks, full pool:**
- top-quintile loss-makers ≤ 65: **43 of 636**, met;
- value = 1.00 in the top quintile < 50: **0**, met;
- roster top-quintile loss-makers ≤ 4: **0**, met;
- every priced row on `ADR-441`: 3,295 priced rows, all on `ADR-441`, met;
- value None falls: **not met**, because of the price transient above.

FINDING-365's class is removed as intended. This is a check that the specification change took
effect, not a return test.

## How to reverse

Restore the drop behaviour in `score.py` and re-sweep.

## Review

Pre-implementation review by the research-expert agent: **APPROVE WITH CHANGES**, folded into
the decision and plan above.
1. C is the standard convention: yield-based value composites sort negative E/P as the most
   expensive, and Fama–French separate E < 0 firms rather than treating them as unknown. A
   fixes the symptom but not the meaning, and B duplicates the quality score.
2. Three corrections:
   - the "profitable rows unchanged" claim was false for negative-FCF filers;
   - non-positive revenue is classified as a data-drop;
   - ADR-430 takes precedence over the EPS sign.
3. Integrity conditions: version the score, count C as a specification trial, and make no
   return claim. The reviewer confirmed `valuation/*.py` is not in `POLICY_PATHS`.
4. C is sufficient against combined = quality × value: loss-makers' combined score is capped
   at about 0.2.

Implementation review by the research-expert agent (session 374): **APPROVE WITH CHANGES**,
applied before the commit.
1. The policy version did not reach the pool, so `FundamentalRecord.valuation_policy` was added.
2. ADR-430 precedence had been applied to the reported-FCF sign as well. It is now narrowed to the
   net-income proxy, as the decision above states.
3. Optional test gaps were filled: None → 0.0, positive EPS without history, a negative base with
   missing shares, and the property test.
