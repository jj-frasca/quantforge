# ADR-482 pre-execution independent review

Verdict: HOLD BEFORE THE FIXED ATTEMPT, pending bounded runner conformance checks.

No measured cell or fixed root was started by this reviewer. Reviewed the proposed ADR, complete
capacity runner and two new fixture tests. Inspected retained RED (two missing-runner failures)
and GREEN (two passing fixture tests). The fixture law, six fixed geometries, unique identities,
parsed-field oracle, same-handle private snapshots, record retention, serial fresh children and
stated economic/scientific exclusions fit the prior approved scope. Parent-generation before
measurement is explicitly disclosed before outcomes and is acceptable: the child's absolute peak
includes its own imports, decode, parser and retained records.

Required before execution:

1. The two tests cover fixture/parser mechanics only. The pre-review and ADR require runner-state
   conformance too. Add tiny injected-root/cell software controls for successful durable start and
   completion, first-child failure stopping later cells, exclusive-root rerun refusal, and resource
   termination reaping its owned child. These controls must never use the actual fixed root or six
   registered geometries; they are software tests, not protocol measurements.
2. Preserve explicit resource failure reasons: RSS, per-cell wall, or total wall. A parser failure
   remains distinct. All currently map to RESOURCE_CEILING without this reason.
3. Check final total elapsed time as well as final peak RSS and per-cell elapsed time before marking
   a completed child acceptable. Otherwise the last child could exit between polls after the 600s
   suite deadline and still produce COMPLETE.
4. Apply formatting/hooks before freezing the measured runner/protocol hashes. No postmeasurement
   code normalization should relabel the executed procedure.

No new geometries, ceilings, scientific policy or source access are requested. Hold ends only after
these conformance issues are resolved and independently reviewed. It supplies no permission to
start the attempt yet. Existing outside method/source review, operational designation and accepted
freeze remain separate and no alpha evidence is improved.

## Reviewed pre-execution file identities

- `docs/adr/ADR-482-generated-fsds-parser-capacity-envelope.md`: `f640c9c8b8d02f0d3168f2ed0d9840e923bddcf4e4045ff8548885128bdbfdc2`
- `docs/evidence/ADR-482/capacity.py`: `aacfa6430cf104359b0884f853b317e415549663b3fe06430b5f562d5396d78b`
- `backend/tests/unit/test_fsds_capacity_protocol.py`: `d754acf52ecfb59e7c54b5d9f8804a26c66764593dab91f6be97049aa36c1e1b`
