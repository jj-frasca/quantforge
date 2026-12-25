# FINDING-395 retained-publication evidence

The [finding](../../findings/FINDING-395-discovery-publication-retained-novelty.md)
evaluates exactly `661bad4f0` → `0f4a3bd9a`. The committed
[pre-detail review](pre-review.md) preceded any new row payload read.
[receipt.json](receipt.json) retains counts, identities and graduate novelty, not
another generated-data copy. [reconcile.py.txt](reconcile.py.txt) is a network-free
offline recipe adapted from FINDING-388's completed recipe, restricted to this
new Git boundary. It writes only stdout:

```sh
PYTHONPATH=backend backend/.venv/bin/python docs/evidence/FINDING-395/reconcile.py.txt > /tmp/qf-f395-replay.json
cmp /tmp/qf-f395-replay.json docs/evidence/FINDING-395/receipt.json
```

All parent and published records validate through the current existing model.
The receipt separately checks the production leaderboard and direct ADR-018
formula. Parent-max arithmetic and declared manifests do not certify executed
prior lineage. No workflow logs or artifacts were audited; unknown stays unknown.
Other four scorecard blobs remain exact and were not rerendered. Existing frozen
study/source policies and all original selection accounting remain intact.

Read-only GitHub metadata identifies scheduled discovery run 50861444571, attempt
1, event SHA `661bad4f0`, created 2026-12-21T17:45:49Z, completed SUCCESS by
18:01:50Z. Event SHA is not proof of an actual checkout. No dispatch or provider
request occurred. This observation adds no economic experiment or OOS window.

Independent reproduction/final review and full foreground gate receipts accompany
publication. No new production implementation or test behavior changed.
