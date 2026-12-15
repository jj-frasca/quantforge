# ADR-462: Publish custody receipts when a bot has pushed first

- **Status:** Accepted
- **Date:** 2026-12-15
- **Deciders:** Autonomous session 403 under standing autonomy
- **Amends:** ADR-451 ("On failure it does nothing more")

## Context

ADR-451's runner commits a custody receipt locally and tries one `git push`. If the push is
rejected, the next Claude session has to rebase and push.

Scheduled bots commit to `master` on most days. Once a receipt is committed on a stale local
branch, every later push from the runner is rejected too. During a long credential outage, which is
the case ADR-451 exists for, receipts would be committed but never published. Under ADR-450 a
receipt that is not on `origin/master` before the cohort's window opens is not usable.

## Decision

When the push is rejected, the runner fetches `origin/master` and creates a temporary detached
worktree from it. It cherry-picks the local commits that contain only files under
`docs/evidence/ADR-448/custody/`, pushes that worktree's HEAD to `master`, and removes the worktree.

- **The shared tree is untouched.** There is still no pull, rebase, stash or checkout there. The
  index, uncommitted edits and the local branch stay as they were.
- **Only receipts are published by the fallback.** A commit that touches any other path is skipped.
- **Nothing is published twice.** `git cherry` skips commits whose patch is already on
  `origin/master`. The next session's rebase drops the local copy for the same reason.
- **Failure is safe.** A failed fetch, cherry-pick or push changes nothing and is retried on the
  next daily run. No push is ever forced.

## Alternatives considered

- **Rebase in the shared tree.** Rejected in ADR-451, because the tree may hold peer work.
- **Always publish from a worktree.** The local branch would then diverge from `master` every week,
  even when a plain push would have worked.
- **Leave it to the next session.** This is the status quo, and it fails in the outage case.

## Consequences

- After a fallback, local `master` holds a duplicate of the receipt commit until the next rebase.
- That duplicate must be dropped by a rebase, never merged. A merge would put two commits that add
  the same receipt on `master`, and ADR-450's evaluator classes such a receipt as corrupt.
- `git cherry-pick` does not run the pre-commit hook. The receipt already passed it when it was
  committed locally, and CI runs it again on the push.

## ADR-448 classification

This changes no score; it is operations only. It cites no return from the ADR-418, ADR-442 or
ADR-448 cohorts.

## How to reverse

Restore the single `git push` in `backend/scripts/cron_cohort_custody.sh` and delete
`backend/tests/unit/test_cron_cohort_custody.py`.
