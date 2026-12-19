# Independent final source review — ADR483 / W51 session23

Verdict: **APPROVE** for the exact four files below, subject to the parent required full foreground gate and publication process. This is source/synthetic approval only, not actual broker execution, research adoption or source-input acceptance.

## Exact SHA256 bindings

- `.github/scripts/verify_paper_publication.py`: `ee4547386fbd593185577fac0b00dda4c49064403f1363cc8bc6e84d9095a059`
- `.github/workflows/paper-broker.yml`: `52f81ea7cb4130e91ec69d15476d99eb49a972c4b6d7974ae39ede02aa918089`
- `backend/tests/unit/test_paper_publication.py`: `806c9cfcc2e8cfc9bbce3613726ec11632215b2f33a3638176f4acab2662f7ce`
- `docs/adr/ADR-483-skip-unauthorized-unchanged-paper-publication.md`: `e91e414bcecff42278813d56098c6334932efb4f6d53911db4c89976e2db30ef`

Independent focused log `/tmp/qf-w51-s23-independent-focused.log`: `0cc11f796e145e055414e51b0bb3db0e3425198603d00cd14e4b2d70daa74cc3`. Command: `backend/.venv/bin/python -m pytest backend/tests/unit/test_paper_publication.py backend/tests/unit/test_paper_broker_workflow.py backend/tests/unit/test_paper_forward_workflow.py -q -o addopts=''`. Terminal exit0: **30 passed**, one dependency deprecation warning, 8.22s. No live or credentials-bearing call.

## Review findings

The runtime diff adds only the narrow no-marker/exactHEAD-base branch and terminal output publication. Every inherited changed-book authorization check remains in its original order and form: event identity, full history, ancestry, unique latest publication, parent/path/message/blob identity, canonical mode and current working bytes. The new branch is after common event/history/ancestry validation, admits only absent markers and exact HEAD equality, verifies committed regular mode plus working non-symlink bytes, and emits false. An unrelated descendant with no publication still refuses. Output-write failures are exercised and refuse; invalid cases never emit true. Valid published/rebased/unrelated-descendant-of-valid-publication controls emit true.

All five later workflow steps require manual dispatch OR explicit authorized true. Ordinary setup/dependency/broker steps retain GitHub's implicit success condition. The two `always()` branches additionally require `steps.publication.outcome == 'success'` AND authorized true, preserving failed-check behavior even if an output had partially appeared before step failure. This is safer than relying on the output alone. Manual recovery, source publisher, source schedules and permission scopes remain unchanged. The repair makes no automatic broker path available when publication proof is absent.

Synthetic tests execute the actual unchanged source publisher in invented local Git repos, retain former refusal controls, add strict false-output/dirty/symlink/executable-mode/unrelated-descendant/output-failure cases, and inspect all five downstream conditions. The initial parent RED log ends7failed/18passed; the subsequent narrow always-branch RED log ends1failed. These preserve test-first evidence, not actual workflow recovery. I independently inspected their terminal summaries.

One earlier independent test invocation overlapped the parent's final always-condition/test edits, producing1failed/29passed while the workflow contained the stricter success predicate and the executing test still used the previous prohibition of outcome checks. This was reported immediately, not counted as stable verification. After the parent confirmed all four files stable, the exact independent30-pass run above completed. No work was altered by this reviewer.

## Limits and research disposition

The historical hosted broker run remains failed; no rerun/dispatch is warranted to turn it green. Local synthetic and ensuing CI evidence cannot establish recovery of an already completed hosted event. Exact HEAD equality remains deliberately conservative if unrelated commits arrive during no-publication handling.

No new economic experiment, strategy selection or untouched window was opened. Alpha evidence remains **NOT IMPROVED**. ADR480 remains Proposed/unfrozen/unrun, exposed-role abstention remains, actual source geometry and designated worker/resources/receipt plus outside method review/freeze remain prerequisites. ADR482's fixed capacity cells remain closed and frozen. Research pre-review scoped stop remains in force; no unsupported new scale or retry is approved.

Scope boundaries respected: no real broker/provider calls, credential access, generated-data authorship, actual archive metadata, GP/rank/account/calibration or sealed/interim payload reads. No historical shared handoff or restricted findings were opened. Finding/cold-memory/evidence additions after this review and any later source byte changes are outside these exact four-file bindings and need parent final verification.
