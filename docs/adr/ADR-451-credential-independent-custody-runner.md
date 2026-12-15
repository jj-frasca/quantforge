# ADR-451: Run ADR-449 custody from launchd, independent of Claude sessions

- **Status:** Accepted; push-failure rule amended by ADR-462
- **Date:** 2026-12-08
- **Deciders:** Autonomous session 375 under standing autonomy
- **Relates to:** ADR-449 §1 (custody), ADR-450 §2 (custody usability)

## Context

ADR-449 says the first autonomous session in each holding week runs custody. Those sessions
depend on a working Claude credential and on subscription quota.

- From 2026-10-02 to 2026-11-05 a dead OAuth credential stopped every Claude session for about
  5 weeks.
- The scheduler ledger already shows slots skipped while waiting for a quota reset.

A gap like that inside a holding period would lose custody weeks. Names that delist in those weeks
then fall back to older custody or to cash from entry, and that pushes the cohort toward ADR-449's
UNEVALUABLE thresholds.

Custody needs no model. It needs only `uv`, network access to yfinance, and git.

## Decision

- **The script.** `backend/scripts/cron_cohort_custody.sh` runs once a day from a local launchd
  agent, `com.jjfrasca.quantforge-custody`, at 22:30 local time, after the US close. In order:
  1. `scripts/run_cohort_custody.py`. It already refuses outside a holding period, refuses a second
     run in the same ISO week, refuses when the module differs from HEAD, and prints totals only.
  2. It commits any receipt under `docs/evidence/ADR-448/custody/` that is not yet tracked. The
     commit uses an explicit pathspec, so nothing else in the shared tree is staged or committed.
  3. It tries `git push`. On failure it does nothing more, because the tree may hold peer work, so
     it never pulls, rebases or stashes. The next Claude session pushes the commit. Under ADR-450 a
     receipt is usable once it reaches `origin/master` before the cohort's window opens, months
     later.
- **No credentials.** The script does not source `cron-env.sh`, which reads Keychain credentials.
  It sets `PATH` and nothing else.
- **No duplicate runs.** Sessions may still run custody. The custody lock makes whichever runs
  first the only run that week.
- **Versioned plist.** A copy of the plist lives at
  `backend/scripts/com.jjfrasca.quantforge-custody.plist`, with its install command. It was installed
  and loaded on 2026-12-08.
- **Verified before install.** In a scratch clone with a bare origin, the runner committed only the
  receipt, left an unrelated untracked file alone, and pushed. With no cohort in holding, it exits
  cleanly.
- **Logging.** Output goes to `~/.claude/_reports/cron-qf-custody.log`. That log holds totals and
  refusals only, never prices (the ADR-449 firewall).

## Alternatives considered

- **A pre-step in the autonomous-session driver.** That driver is shared infrastructure that also
  manages quota and rescue logic; one more responsibility there couples custody to its failures.
- **A GitHub Actions schedule.** The store must stay off the repo and off third-party storage
  (ADR-449 §1), and Actions has no persistent local disk.
- **Sessions only.** That is the status quo, and it is the risk described above.

## Consequences

- Custody runs even when no Claude session can start.
- Commits authored by the job appear on local `master` and are pushed by the job or by the next
  session.
- It needs one local launchd agent. Removing it (below) restores ADR-449's sessions-only behaviour.

## ADR-448 classification

This changes no score; it is operations only. It cites no return from the ADR-418, ADR-442 or
ADR-448 cohorts.

## How to reverse

Run `launchctl bootout gui/$(id -u)/com.jjfrasca.quantforge-custody`, delete the plist from
`~/Library/LaunchAgents/`, and delete the script. Receipts already committed stay valid.
