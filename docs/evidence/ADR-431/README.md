# ADR431 complete constructed conformance evidence

CONTRACT.md and the accepted ADR fix the offline comparison; no actual issuer,
vendor request, market trial or frozen cohort/root is involved. All financial
gates remain NOT MEASURED; alpha_improved=false. Results are software evidence.

input.json.gz/result.json.gz/summary.json.gz retain the final21UTC source-to-account
execution, including actual DQ UUID/timestamps. Gzip headers use mtime0; decoded
hashes are in summary. Both252-close funded accounts have exactnet return-2/1001
vsEW/SPY same andcash0. The complete earlier midnight-clock run is retained under
pre-fix-midnight; it failed exact contract conformance and is never final evidence.
The correction is test-first normalize=False, not changed criteria or source retry.

Prereviews and original RED logs retain inherited ADR430 labels. Renumbering431
avoids a peer's published ADR430 collision; the scientific protocol is unchanged.
Raw RED logs are losslessly compressed with deterministic gzip metadata; the
empty interrupted integration log is omitted (fresh four-test GREEN is retained).
The timestamp RED/GREEN and independent artifact reviews preserve the discovered
fixture defect, explicit correction and complete independent arithmetic checks.

Reproduction from repository root (SOFTWARE fixtures only):

    PYTHONPATH=backend backend/.venv/bin/python docs/evidence/ADR-431/run_constructed.py /tmp/NEW-EXCLUSIVE-SCRATCH-DIRECTORY

Do not use any frozen study root. The reproduction creates a new directory and
never acquires sources; quality UUID/time metadata is freshly generated, so complete
result byte equality is not promised. Current scorers may evolve: original source
hashes identify exactly what ran and later conformance must retain this receipt.
The executed fixture source is retained in executed-source/original_panel.py.gz;
final fixture differs only by Ruff whitespace wrapping, verified AST EXACT. The
executed data-module snapshot preserves its old ADR430 docstring; final tree
corrects only that label to431. All other
consumed files matched final recovery tree at execution. No evidence hash is
rewritten to pretend later source formatting/code executed earlier.

Independent audit scripts are historical exact checks of the indicated retained
artifact paths in /tmp; adjust only their artifact input locations for portable
replay. They do not acquire data. Their source extraction/account/scoring oracles
supply independent verification, not an alternative market experiment.

Raw summary JSON, exact executed-source snapshots and independent reviewer
scripts are losslessly gzip-compressed to preserve original bytes against
repository formatter/end-of-file hooks. Decompress these archives to scratch
before inspection/replay; do not execute compressed bytes directly. The main
run_constructed.py stays normal reviewed source and emits raw summary.json in
its new scratch destination. No archived script/source bytes were reformatted.

The written finding is now FINDING-362 (peer361 is its independent revenue
study). Historical review labels361 and draftADR430 remain unchanged. The
postrebase directory retains complete merged-code conformance and exact green
recovery CI receipts; it does not replace either earlier artifact.
