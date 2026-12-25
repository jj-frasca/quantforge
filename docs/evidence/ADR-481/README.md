# ADR-481 synthetic custody verification

Dot's QF-ADR474-PRICE-QA-01 checkpoint identified the path-reopen boundary; this is its
capability implementation, not a newly discovered methodology finding. The pre-implementation
hypothesis, comparison, fixed cases, trial accounting, geometry, costs and acceptance criteria
are in ADR-481. Independent pre-scope and pre-fixture reviews approved those boundaries before tests.

At inherited 9702b639 with new assertions only, `red.txt` records 3 failures and 1 passing mismatch
control: missing receipt identity and changed synthetic assembly after both pathname replacement
and in-place overwrite. The hook removed trailing spaces from the retained red log; the original
command output remains in `/tmp/qf-w51-s22-red.log`, with the same assertions and verdicts. After the patch, `focused.txt` records 28 passing once/launch tests,
including 5 cleanup outcomes. Tiny invented ZIPs only; no real FSDS archive was opened or copied.
The `_Spy` evaluator returns `NOT_RUN_SHORT` as a test sentinel, not a real study verdict.
The independent review receipt records its separate reproduction and reviewed file identities.

No financial formula, candidate, threshold, actual input, source policy, or frozen artifact changed.
Zero economic trials, selections and newly opened OOS windows. Alpha evidence has not improved.
This closes one software custody prerequisite; outside source/construction review, execution
account/host and canonical receipt designation, and an accepted freeze are still required.
An exposed Codex role remains unable to adopt or execute the same GP successor.

Reproduce only invented inputs from backend/:

    uv run pytest -m "not live and not integration" tests/unit/test_adr480_once.py -q

Do not invoke the actual ADR-480 launcher, open source archives or revive a frozen study.
