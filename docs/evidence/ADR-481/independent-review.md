# W51 session 22 independent research-expert review

Verdict: APPROVE SCOPED SYNTHETIC CUSTODY CAPABILITY.

## Scope and preregistration

Reviewed ADR-454, ADR-479, ADR-480, the research-expert instructions, adr480_once.py and Dot's current archive snapshot custody checkpoint before implementation. Approved the narrow capability after parent proposed it, then independently reviewed ADR-481 before fixtures. Prior approval required copying and verifying private snapshot bytes before claim, parsing retained handles only, ordered archive/hash receipt identities, cleanup on all exits, pathname replacement and in-place mutation cases, preclaim mismatch refusal and preserved one-shot semantics. ADR-481 records the hypothesis, comparison, acceptance criteria, zero economic trial/selection accounting, untouched evaluation geometry/costs and continuing abstention before new fixtures. No real archive or economic payload was opened by this reviewer.

## Implementation and constructed evidence

The context-managed _fsds_zips copies each canonical manifest archive to an anonymous TemporaryFile owned by ExitStack. It hashes the copied bytes, compares the pin and rewinds before yielding snapshots. run_once opens its exclusive claim only after all snapshots verify. _read_fsds passes each same snapshot.handle to ZipFile and never reopens the external source path. The receipt records ordered quarter/hash pairs, while its existing pins bind the manifest. ExitStack encloses preclaim verification, claim refusal, parsing, assembly/evaluation, receipt replacement and return, so exceptions also close the snapshot handles. The original source files are never modified by production code.

I inspected the retained red log: the original path-based runner fails the added receipt assertion and both mutation cases, each mutation consuming changed SIC and returning NOT_RUN_INPUT instead of reaching the synthetic evaluator; the preclaim mismatch control passes. These are controlled integrity observations, not strategy outcomes.

Independent command from backend/: ./.venv/bin/python -m pytest tests/unit/test_adr480_once.py -q --no-cov. CLOSED exit 0: 28 passed in 10.85 seconds, one existing anyio/pytest deprecation warning. The tests cover original synthetic assembly under pathname replacement and in-place overwrite, original receipt hashes, mismatch before parsing/claim/evaluation, later-quarter mismatch cleanup, injected copy failure cleanup, existing claim refusal cleanup, postclaim interruption cleanup, and retained ordinary one-shot and launcher controls. git diff --check also exited 0.

## Limits and remaining work

Approval is for these exact reviewed capability files, not ADR-479 source acceptance, ADR-480 adoption, operational custody sign-off, a freeze, input qualification or actual execution. It does not certify hostile-account immutability, crash/power-loss durability or resource availability at full corpus size. Copying all snapshots adds approximately 5.64 GB transient disk and 70 open handles for a future admitted run; no such copying was performed here. Existing owner/reviewer still must designate one execution account/host and canonical result location, finish source/construction/estimand review and accept the freeze. Exposed Codex abstention from ADR-454 and same-rule successor remains permanent. Zero new economic experiments, selections, strategy trials or untouched OOS windows. Alpha case is not improved; one known software custody boundary is repaired. Full local gate and publication/CI verification remain parent duties.

## Reviewed file SHA-256

- docs/adr/ADR-481-bind-fsds-parsing-to-verified-snapshots.md: 31d07d9af2a65618efc8bdf448824eae7be0a943c1a06b6e3496e9ef51990ed3
- backend/app/research/cross_sectional/adr480_once.py: ec4292ab1c59be46f95159ec64b230453ea72bd78b3c772e3994e1443d5c448a
- backend/tests/unit/test_adr480_once.py: da5abdc10bb69d28c8bfff2ecb814bc01717b157a7adf9909a6f7a37563708c9
