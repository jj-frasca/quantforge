# ADR-441: Count non-positive earnings and cash flow as zero cheapness, not as missing

- **Status:** Proposed (not implemented; pre-implementation research review below)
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
- the ADR-430 identity-gross exclusion.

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
- Because FINDING-365's population has been inspected, any claim that C improves returns
  needs future, sealed data.

## Implementation plan (next session)

1. Write tests first in `tests/unit/`, for:
   - sign-zero versus data-drop for each of the three components;
   - the FINDING-365 shape (loss, no DCF, P/S low → value ≤ 1/3);
   - profitable rows unchanged.
2. Edit `score.py`, not `multiples.py` or `intrinsic_value.py`. Read the existing flags or
   add explicit reason codes.
3. Run `make check-all`, get a data-engineer and research-expert implementation review, then
   commit.
4. Dispatch a sweep **after market close** and record the effect with
   `scripts/fundamentals_pool_diff.py`.

## How to reverse

Restore the drop behaviour in `score.py` and re-sweep.

## Review

See the pre-implementation research review below. It was appended in session #373 if it
completed in time; otherwise the next session should obtain it before implementing.
