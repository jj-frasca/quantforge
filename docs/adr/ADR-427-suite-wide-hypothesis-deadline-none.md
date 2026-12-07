# ADR-427: Disable Hypothesis's per-example deadline suite-wide

- **Status:** Accepted
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 369 under standing autonomy
- **Supersedes the per-test approach of:** FINDING-349

## Context

Hypothesis fails any example that runs past 200ms (`DeadlineExceeded`, or `FlakyFailure`
when a re-run is fast). None of the backend's property tests states a runtime requirement;
they check numerical identities, causality and invariants. Under host load (load average 35
with two agent sessions running the gate at once) the same full `make check-all` failed
1, then 3 different properties on deadline alone, each passing in isolation in 10-80ms:
`test_supported_source_operand_invariance_property`,
`test_portfolio_returns_never_publishes_a_duplicated_price_leg`, `test_signals_in_range`,
`test_relative_drawdown_matches_independent_product_ratio_oracle`. FINDING-349 had already
fixed two others one by one, and 69 test files had added `deadline=None` locally. Each
new flake would mean another per-file edit, the repeated-guard pattern the autonomy
charter §2 says to consolidate.

## Decision

`backend/tests/conftest.py` registers and loads a `quantforge` Hypothesis profile with
`deadline=None`. Per-test `@settings(...)` inherit it. Hangs stay covered by
pytest-timeout's 300s per-test limit in `pytest.ini`, which reports the failing test by name.
Existing per-test `deadline=None` decorators are left alone (harmless, and some sit in
files another session is editing).

## Alternatives considered

- Keep adding `deadline=None` per test: the per-file chain this ADR ends.
- Raise the deadline (e.g. 2s): still load-dependent, just rarer; no test wants a deadline.
- Profile chosen by env var (CI vs local): CI has also flaked historically and nothing
  needs a deadline anywhere.

## Consequences

Example counts, strategies, assertions and every scientific threshold are unchanged; only
an incidental timing check goes away. A property that becomes pathologically slow now shows
up as a slower suite or a 300s timeout, not a deadline error.
`tests/unit/test_hypothesis_profile.py` pins the inheritance.

## Reversal

Delete `backend/tests/conftest.py` and `tests/unit/test_hypothesis_profile.py`.
