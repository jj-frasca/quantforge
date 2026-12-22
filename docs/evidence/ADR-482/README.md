# ADR-482 generated parser capacity receipt

The protocol was fixed before fixtures/implementation and independently reviewed before the single
measured attempt. `pre-execution-hold.md` is the original HOLD, never overwritten;
`pre-execution-approval.md` approves the corrected exact code and nine tiny conformance tests.

- `capacity.py`: fixed runner. **Do not invoke its measured attempt again.** The root and six cells
  are permanently frozen. It accepts no actual source path for a registered run.
- `evaluation/frozen.json`: exact pre-measurement source/lock/protocol and generated fixture identities/geometry.
- `evaluation/events.jsonl`: durable canonical STARTED and COMPLETE events, including owned-child PID, exit,
  resource reason, wall and sampled RSS. No failed or missing cell is pooled away.
- `evaluation/complete.json`: all six complete measurements with final process peak RSS and exact field/count checks.
- `fixture-red.txt`: test-first missing-runner failures.
- `driver-red.txt`: pre-fix 5 failures/4 controls pass (reason and final deadline helper absent).
- `conformance.txt`: corrected 9-test pass. Independent approval separately reports its reproduction.

Parent verification rehashed every source pin after measurement and checked all six canonical cells,
counts/values and ceilings. The result review independently audits original metadata and receipts;
no measured cell is rerun. The full gate is recorded after completion before publication.

The three raw receipts are byte-identical copies in the repository's existing hook-excluded
`evaluation/` convention. An initial hook added only final newlines to two working copies; those
copies were restored from the immutable originals before moving here. The original files/ZIPs remain under `/tmp/qf-w51-s22-fsds-capacity`. No actual archive, source metadata,
portfolio, rank, account, calibration or market outcome was accessed. Report and limits are in
`docs/findings/FINDING-391-generated-fsds-parser-capacity.md`. This is not actual-corpus sizing or alpha.

Tiny software controls only, from backend/:

    uv run pytest -m "not live and not integration" tests/unit/test_fsds_capacity_protocol.py -q

Those controls use pytest temporary roots and tiny injected geometries. They never use the fixed
measurement root and inspect only their own spawned child PIDs.
