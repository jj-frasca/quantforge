# Independent exact-file final review — FINDING-386

Decision: APPROVE the bounded production finding and durable replay at the exact hashes below. No new experiment, source policy, recovery or alpha claim is approved. This extends the independent raw-log/Git review retained as independent-review.md; its scientific qualifications remain binding.

Replayed the current check.py with backend/.venv/bin/python, exit 0, then exact cmp against receipt.json, exit 0. Replayed test_receipts.py: 8/8 PASS. Ran my separate independent raw-log/Git audit earlier, exit 0. Compared all 20 root durable coverage and summary records against my independently extracted records: exact agreement. Reviewed current workflow.json assertions against authoritative run metadata; schedule, workflow path, run/attempt, head and terminal failed status agree. Reviewed the updated finding's retained-research-input wording and README.

Audited run-extract.log as a line subset, allowing only trailing whitespace normalization, of the full 413,060-byte raw log with SHA256 a6089958704f71e76b07032fb5dbfb67d377ec8c47bc9f9cefe4a28cf8cea084. Repository hooks mechanically removed trailing whitespace from run-extract.log and added exactly one terminal newline to artifacts.json. README now discloses both normalizations. I refreshed this review and hashes after hooks, compared the extract against full raw using rstrip(), and verified artifacts.json is exactly its retained raw bytes plus one newline. All values, timestamps and receipt output remain unchanged. Only these two evidence files and README changed from my prior hash list. Every actual pass banner, coverage receipt, summary, normalization diagnostic, low-yield failure, retry status and terminal failure output is retained. Full raw checkout/publication records independently reproduce the extract's conclusions. No omitted setup/dependency/command-echo content changes those conclusions. My first extract-completeness assertion also counted ten literal ANSI-marked echoed shell banner commands; it failed before conclusion and was corrected to match actual anchored timestamped banners. Evidence bytes and criteria were unchanged.

Finding accurately limits H1 to the observed not_reached branch and H2 to NOT EVALUATED without publication. Twenty completed shell receipts, zero provider calls, zero returned experiments, no artifact upload/download/incoming/publication, exact unchanged five scorecard objects all reconcile. Repeated shell passes are not pooled into unique instruments/trials. Aggregate failed-attempt diagnostics cannot identify newest-row timestamps or per-symbol cause; ADR-468's independent live acquisition is expressly not reproduced or certified here. No candidate search, economic window, costs or threshold was changed. Alpha evidence did NOT improve.

The root's three new parser assertions' RED sequence is root-observed, not independently witnessed; I independently verified current eight-test GREEN and final raw/durable agreement. Full repository gate and hosted verification remain root shipping responsibilities; my replay is not substituted for them. The finding's statement that those are recorded in the ledger must be true at publication.

No sealed/interim prices, quarantined pilot, ADR-454 inputs or historical shared handoff were inspected; no network/provider, dispatch, credential or data writes occurred. My audit executed only exact pure pinned loader/sharder source and read Git identities.

## Exact reviewed SHA256 identities

- `docs/evidence/FINDING-386/README.md`: `7edd89f2222d9ceeab3dce2b049b3a83c37aac5c421ddd1ff7e0fb85c3250916`
- `docs/evidence/FINDING-386/artifacts.json`: `d3ad979d01443a9d7342e7fbe39064b41ebdb340029293f1b099bcfb6c493c42`
- `docs/evidence/FINDING-386/check.py`: `b30d6a9899bf9647214f39ef93b217b06ccd306be5272bcc386be0955d352de9`
- `docs/evidence/FINDING-386/identity.json`: `70efb9e5ac1707b2a33dedc002bd11e2c4c411ef649e1620a0155a24470f82bc`
- `docs/evidence/FINDING-386/independent-audit.json`: `2fc274c9e251a64c16065b95dcbfe00355e8ec4147d867ecf16dc9129a9f8638`
- `docs/evidence/FINDING-386/independent-audit.py.txt`: `322dc1f93f83fdecd5c040bf1850c009466903b5d2ce49491b447f1abc85fda4`
- `docs/evidence/FINDING-386/independent-review.md`: `68865892732683c366d1127434bb61971793add10be291e354ccfe1e0d0c3ca5`
- `docs/evidence/FINDING-386/pre-review.md`: `0a653cf0bcc7ed3a3d0679b847782853898ebd21cde18b5a3993d3e0492a7e56`
- `docs/evidence/FINDING-386/receipt.json`: `08568388b8a52b538e1ec53ceac1b20630978ec745115c007db86924c5b80bc8`
- `docs/evidence/FINDING-386/receipts.py`: `280223dac9abc2877fa7bd4ae8588187e77b6dcceb7eac8c907faf5dec9fced7`
- `docs/evidence/FINDING-386/run-extract.log`: `e9a6d2e948220106d952b0aa760dc1b6aa1f509a931913df03a7548b028daa8b`
- `docs/evidence/FINDING-386/run.json`: `021c0972f77d4c68766c40f6ff58c24ffa767dc408fc01c725dcde9d5d137426`
- `docs/evidence/FINDING-386/test_receipts.py`: `ce72eb994fd5fea92c723671ccb7fb8c719fdb2f4931ca4bb6a464d6d820e29e`
- `docs/evidence/FINDING-386/workflow.json`: `4c072052e9b0f1f6457da2be44ccceb4e63a8b1fd45c005545dcbbfdf9d6aa3c`
- `docs/findings/FINDING-386-first-ordinary-fundamentals-coverage.md`: `b96c6f76f8f9c9bc333fb95dc291f48f477222ec87208c873f87de8110f13215`
