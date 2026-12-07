# ADR-433: Piotroski no-dilution is unverifiable when either year's shares are a scale suspect

- **Status:** Accepted; implemented in `f54e64d6c`, deployed in `a0a915ee2` (review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 372 under standing autonomy
- **Evidence:** FINDING-360 (in ρ ≈ 10^(3k) years, diluted shares is the broken operand in 34 of
  35 referenced years), FINDING-359 (scale / sign / sub-annual clusters), ADR-432 deployment (8 of 11 F-score changes were false dilution passes)
- **Related:** ADR-029 (Piotroski), ADR-421/423 (ROA replays), ADR-430, ADR-432, FINDING-359

## Context

ADR-432 repairs a scale year only when the same filing's cover-page share count corroborates
it. The remaining years are still raw, and their identity still says ρ ≈ 10^(3k). That covers
multi-class filers, years where a neighbouring year contradicts the repair, and years without
a cover fact. ADR-430 keeps these years out of the multiples. Piotroski's no-dilution test
(`quality.piotroski_f_score`) still compares `t.shares_diluted <= p.shares_diluted`. A prior
year tagged in thousands therefore awards the point to any issuer, however much it diluted.
ADR-432's deployment showed exactly this: 8 of the 11 F-score changes were removals of that
false point.

The module's existing rule is to never award a point on an unverifiable comparison. A
non-adjacent prior year already scores 0, for this reason.

## Decision

`no_dilution` is False whenever t or p is a **scale suspect**:
- EPS, shares and NI are finite and nonzero,
- `|NI| ≥ $1M`,
- ρ is not consistent (`ρ ≤ 0` or `|ln ρ| > ln 1.25`), and
- `|ln ρ − 3k·ln 10| ≤ ln 1.25` for some k ∈ {±1, ±2}.

This is FINDING-360's frozen scale definition, exposed as `shares_scale.scale_suspect`.
ADR-432-repaired years are consistent, so they are not suspects.

The guard is limited to the scale pattern on purpose. FINDING-359's sign and sub-annual-EPS
clusters implicate EPS or NI, not shares, so they do not void the dilution comparison. No other
F-score component reads shares.

## Consequences

- **Positive:** a unit-tagging error can no longer award the dilution point.
- **Negative:** an issuer that truly did not dilute, but has an unrepairable scale-suspect year
  at t or t−1, loses the point. That is conservative, and it matches how the module treats a
  non-adjacent prior year.
- **Unchanged:** `quality.py` and `shares_scale.py` are not in `POLICY_PATHS`. The sealed
  evaluator reads a pinned pool blob. The ADR-421/423 replays rescore stored histories through
  `piotroski_f_score`, and their pinned claims still hold. For example,
  `test_beginning_assets_roa` asserts default 8 → opt-in 7, and it passes with the guard,
  because the replayed filer's years are consistent and so not suspects. The full gate passes
  with every replay test in place.
- **Still unprotected:** years with |NI| < $1M cannot be checked. A thousands-tagged share count
  there can still award the point, as before.
- **Pre-stated deployment expectation:** every F-score change is −1 with `no_dilution`
  True → False. Zero upward changes. Any upward change would mean a bug.
- **Deployment:** dispatch the sweep and record how many F-scores changed. If the sweep runs
  during market hours, value scores drift with prices, but quality takes no price input.

## Review

Review by the research-expert agent: **APPROVE WITH CHANGES**, all applied.
- Replay claims are stated above.
- A Hypothesis property test checks that the guarded F-score never exceeds the unguarded one
  and that only `no_dilution` differs.
- Boundary tests cover ρ at the ln 1.25 edge for all four k.
- FINDING-359 is cited.
- An NI-scaled case is tested. In that case voiding the point is intended.

## Observed after deployment

Sweep run 47866934579 produced pool commit `a0a915ee2`. It is compared with `51c6b3127` on the
4268 same-fiscal-year names. **The pre-stated expectation held.** Six F-scores changed, all by
−1, and none rose: SCLXW 3→2, DDT 5→4, HUBG 6→5, DBI 7→6, RPAY 5→4 and ONDS 5→4. RPAY is one of
FINDING-360's multi-class filers, which ADR-432 could not repair. DDT is in FINDING-359's scale
cluster. Value-score movement between these sweeps is price drift during market hours, and
none of it is attributed here. The combined-score top quintile overlap is 622 of 626.

## Alternatives considered

- **Use ADR-430's operand-agnostic `identity_gross`:** rejected. It would void the dilution
  comparison for EPS- or NI-only defects too, where the shares are fine.
- **Compare cover-page counts instead:** rejected. Cover is point-in-time, not a weighted
  average, and many years have no single value.
- **Do nothing:** rejected. ADR-432's deployment shows the false point in real data.

## Reversal

Remove the `scale_suspect` condition from `no_dilution` and delete its tests. Re-dispatch the
sweep.
