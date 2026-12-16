# FINDING-386 evidence

From repository root, using Python 3.12+:

```sh
backend/.venv/bin/python docs/evidence/FINDING-386/test_receipts.py
backend/.venv/bin/python docs/evidence/FINDING-386/check.py > /tmp/f386-replay.json
cmp /tmp/f386-replay.json docs/evidence/FINDING-386/receipt.json
```

`pre-review.md` is the unchanged session-7 pre-outcome approval/protocol, retained
before logs or incoming rows. `run.json` is terminal `gh run view --json
status,conclusion,headSha,attempt,jobs`; `artifacts.json` is the completed-run
artifact-list API. `workflow.json` is the authoritative run API projection
that proves schedule, run/attempt and workflow path. `run-extract.log` preserves timestamped actual hunt output,
checkout identities and publication receipts from the full `gh run view --log`.
Command echoes and dependency/setup chatter are omitted. Repository hooks remove
trailing whitespace in the extract and add a terminal newline to artifact metadata;
values and timestamps are unchanged. No prices, credentials
or raw provider payloads are included. `identity.json` records the full raw log's
SHA256/byte count plus exact source and unchanged scorecard Git object identities.
The full raw log remains local at `/tmp/qf-w51-s8/run.log`; the extract is sufficient
for the durable replay. Terminal metadata can be reread without another run.

`receipt.json` is the checker output, with twenty separately addressed shell
passes. `receipts.py` is a narrow evidence parser, not production code. Eight
constructed tests include three observed RED assertions before implementation.
Missing batch coverage is refused by `check.py`, not interpreted as zero.
Independent raw reproduction and final exact-file review are retained alongside.
No workflow/provider invocation, scientific search, generated-data change or
new economic experiment is performed by these commands.
