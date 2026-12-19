# ADR-482 pre-execution independent approval

**Verdict: APPROVE the one fixed synthetic attempt under ADR-482.**

This follows, and does not rewrite, the original HOLD receipt
`/tmp/qf-w51-s22-capacity-execution-review.md` and earlier scope pre-review. No fixed protocol cell
was executed by this reviewer. Independent root-absence check confirms
`/tmp/qf-w51-s22-fsds-capacity` does not exist before approval.

I reread the complete ADR, final runner and nine conformance tests. Required HOLD changes are
implemented: tiny injected-root/cell driver controls demonstrate durable starts/completions,
exclusive-root second-call refusal, first-child failure preventing later starts and completion,
and resource termination reaping the child. The shared limit helper distinguishes RSS, CELL_WALL
and TOTAL_WALL and is used both while monitoring and after successful child exit. Its tests cover
exact accepted limits and each strict exceedance. Source and lock hashes, platform/Python and Git
HEAD are recorded before measured cells; fixtures are generated and hashed before any measurement.
The fixed resource geometry, canonical order and one-attempt/non-retry semantics remain unchanged.

I independently ran from backend/:

    ./.venv/bin/python -m pytest tests/unit/test_fsds_capacity_protocol.py -q --no-cov

Closed exit 0: **9 passed in 7.42 seconds**, one existing anyio/pytest deprecation warning.
This scoped command received escalation for ps monitoring only its own spawned children.
All fixtures were tiny invented inputs in pytest temporary paths, never the fixed attempt root.
I inspected the retained driver RED: 5 failures (missing resource_reason and four absent helper
cases), 4 passing controls; parent reports 9 GREEN after repair. Formatting/hooks preceded this
exact-byte approval.

The approved experiment is precisely six fresh children for one/four quarters at
10k/50k/100k NUM rows per quarter, four known facts per unique invented filing, the current
private-copy/hash/readback and full _read_fsds path, fixed 1 GiB/60s/600s budgets and 0.1s polling.
Parent fixture generation occurs before measured children; each child's peak includes imports,
whole-member decode, parsing, SIC and retained lists. Absolute high-water RSS is measured; baseline
subtraction is not exact allocation. Stop at first failure, retain it and leave later cells
NOT_STARTED. No rerun, replacement, increased scale or extrapolated aggregate from an incomplete
attempt is authorized.

A COMPLETE result certifies only these generated geometries under these budgets. It does not
qualify the actual 70-quarter corpus, infer its decoded size or row distribution, certify a future
worker, accept any source, authorize a freeze or lift exposed-role ADR-454/successor abstention.
No actual archive/content/metadata, price, rank, economic return, account or calibration was read.
Zero economic experiments, strategy selections or new OOS windows. Alpha evidence is unchanged.
Final results/code/receipt review and full software/publication gates remain required.

## Exact reviewed SHA-256 identities before the attempt

- `docs/adr/ADR-482-generated-fsds-parser-capacity-envelope.md`: `f640c9c8b8d02f0d3168f2ed0d9840e923bddcf4e4045ff8548885128bdbfdc2`
- `docs/evidence/ADR-482/capacity.py`: `76ad9a534dacd164516858d7c6b4dcc93b2a3a40ae1519a5170b623e5b34f10f`
- `backend/tests/unit/test_fsds_capacity_protocol.py`: `4d9bd6b30a493637b294d23b7eb652e6030bce5434f32b62d40a157396181976`
