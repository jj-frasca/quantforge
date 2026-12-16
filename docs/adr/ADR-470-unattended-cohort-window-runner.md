# ADR-470: Run the one-shot cohort steps from launchd, independent of Claude sessions

- **Status:** Accepted
- **Date:** 2026-12-16
- **Deciders:** Autonomous Claude session 410 under standing autonomy
- **Related:** ADR-442/444, ADR-448/450 (the protocols), ADR-451/462 (the custody runner), ADR-468 (the close check)

## Context

The cohort series still needs seven seals and eight evaluations, and ADR-442 needs one evaluation.
Each can only happen inside a fixed window: about a week for a seal, one UTC day for an evaluation.
Until now each depended on a Claude session running at the right time. A dead credential stopped
every session for about five weeks in October and November 2026. ADR-451 removed that dependency
for custody only. The series is inconclusive if fewer than six cohorts can be evaluated.

ADR-468 narrows the time further: an evaluation has to wait for the final close, which in the one
session timed so far arrived after 13:00 UTC.

Reviewing the commit path turned up a second problem. The evaluators write JSON without a final
newline and record each file's sha256. The `end-of-file-fixer` commit hook rewrites such files. In
a scratch worktree it changed a sample START file, so its hash no longer matched.

## Decision

1. **`backend/scripts/cohort_window_runner.py`** runs from the launchd agent
   `com.jjfrasca.quantforge-windows` every 30 minutes. It computes what is due from the registered
   calendar and exits at once when nothing is. It calls the existing seal and evaluation scripts
   and changes none of them.
2. **Sessions use the runner too,** not the underlying scripts. A lock allows one runner at a time.
3. **Separate tree.** Each step runs in its own worktree of `origin/master`, so uncommitted peer
   work can neither block it nor be committed by it.
4. **One publication.** It fetches before every push and stops if the evidence is already on
   `origin/master`. Git rejects the push if master moved in between. This matters because a cohort
   artifact added by two commits counts as a seal defect (ADR-450).
5. **No second attempt.** A step is retried only if it left no root and no output, which is how the
   scripts refuse. If an attempt began and left no finished record, or its root already exists, the
   runner reports `blocked` and leaves the decision to a session. A failed push is retried without
   running the step again.
6. **Order and timing.** Evaluations wait for READY (ADR-468) until 21:00 UTC, then start anyway. On
   2027-03-18 ADR-442 goes first. If it refuses or is waiting, cohort 1 waits too, until 21:00 UTC.
7. **No results in the shared log.** The log names steps and states. Script output stays in
   `~/.quantforge-windows/<step>/output.log`. Commit messages carry no numbers.
8. **Commit hooks skip `docs/evidence/**/*evaluation/`,** so archived evidence keeps its bytes.

For ADR-442 the runner publishes `START.json`, `candidate.json` and `result.json` under
`docs/evidence/ADR-444/evaluation/`, and keeps the full root in `~/.quantforge-windows/`.

## What this ADR does NOT do

- It does not change a protocol, window, threshold, score or evaluator.
- It does not run ADR-418's evaluation, which belongs to the peer.
- It does not dispatch a failed sweep, write `MISSED` or `EXPIRED` markers, archive custody payloads
  or interpret a result. Those stay with a session and have no one-day limit, except the sweep,
  which must succeed inside the seal window.
- It cannot run while the Mac is off. Launchd starts it again when the Mac wakes.

## Alternatives considered

- **Sessions only.** The status quo, with the failure described above.
- **GitHub Actions.** Custody files must stay on the local disk (ADR-449), and hosted schedules have
  started many hours late.
- **One job per date.** Sixteen jobs to install and no retry after a refusal.

## Verification

Tests use real git repositories with stand-in commands. They cover the calendar, the race with
another publisher, an outage during the push, an interrupted run and the hook exclusion. Before
installation, the real cohort 1 step was run from launchd. The evaluator refused because its window
is not open, no price was requested, and nothing was published. `gh` and `git push --dry-run` both
authenticated from launchd.

Not yet exercised: a real seal or evaluation through the runner. The first is cohort 2's seal, whose
window opens at the 2027-03-10 close.

## ADR-448 classification

Operations only: this changes no score. It cites no return from the ADR-418, ADR-442 or ADR-448
cohorts.

## How to reverse

Run `launchctl bootout gui/$(id -u)/com.jjfrasca.quantforge-windows`, delete the plist from
`~/Library/LaunchAgents/`, and delete the runner and its tests. Keep the hook exclusion: evidence
committed by hand needs it too.
