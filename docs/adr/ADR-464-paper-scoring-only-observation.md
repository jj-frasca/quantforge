# ADR-464: Observe paper scoring without any path to orders

- **Status:** Proposed. The paper lane belongs to Dot, who decides whether to merge and when to run.
- **Date:** 2026-12-15
- **Deciders:** Dot (paper lane owner); proposed by autonomous session 405
- **Relates to:** ADR-153 (broker follows accrual), ADR-463 / PR #128 (kept open and unmerged)

## Context

The paper book has not advanced since 2026-12-10. PR #128 would restart it, but a successful accrual
also starts the broker workflow, and the open questions about order state are not settled. Dot asked
for a way to see one clean scoring baseline that cannot reach orders (QF-PAPER-ACCRUAL-ONLY-01).

The hosted workflows at `fb8c40495` offer no such path:

| Event | Broker job starts | Book check | Orders, Slack and equity steps |
|---|---|---|---|
| Accrual succeeds, book changed | yes | passes | run |
| Accrual succeeds, book unchanged | yes | fails | skipped |
| Accrual fails | no | - | - |
| Broker dispatched by hand | yes | skipped | run |

The accrual workflow also posts its own scoreboard to Slack from an `always()` step. Its Alpaca key
reads market data and is the same key the broker uses to place paper orders, so a hosted run that
uses it is never separated from order access by permission.

## Decision

Add `backend/scripts/paper_observe.py`, a local command that runs the production scoring and
lifecycle code (`manage_portfolio`) on a copy of the book.

- **No hosted workflow.** It emits no GitHub event, so the broker's trigger cannot see it. No
  workflow may call it, and a test enforces that.
- **No credentials.** It uses yfinance directly. It does not load `app.config`, the Alpaca data
  adapter or anything in `app.execution`.
- **No write to the repository.** Results go to a new directory outside the checkout. The command
  refuses an existing directory, so an observation cannot be overwritten by a second attempt.
- **The session is named in advance.** The operator passes `--session YYYY-MM-DD`. The command
  refuses to start before 16:15 New York on that date, and its data ends at the next New York
  midnight.
- **Inputs are bound.** It refuses uncommitted changes under `backend/` or `data/`, so one commit
  identifies the code, the book and the pool. The receipt adds the commit that last published the
  book, its accrual attempt if recorded, clocks, and SHA-256 of the book, each input frame and the
  result. The receipt is written last; a directory without one is not an observation.

Every row active before the run, and every promotion, gets exactly one label:

| Label | Meaning |
|---|---|
| `added` | promoted during this run |
| `later_session` | scored through a later session than before |
| `revised` | same session, but the score or curve changed |
| `evidence_only` | same session and score, new acquisition evidence |
| `carried_forward` | not rescored; the old score was kept |

The baseline is **complete** only if there is at least one such row and every one was rescored
through the named session with at least as many forward bars as before. Carried-forward, stale and
shortened rows make it incomplete, and the command then exits with status 3. Rows that disappear,
closed rows that change, and changes to a frozen rule are errors.

## Alternatives considered

- **A condition on the order step only.** Dot ruled this out: the broker's Slack and equity steps
  have their own conditions.
- **Disable the broker workflow, then run accrual.** This changes hosted state, must be checked for
  queued runs and undone, and still writes the production book and posts to Slack.
- **A separate hosted workflow without Slack or write access.** It would avoid the trigger, but it
  would need the Alpaca key or use yfinance, which is unreliable from cloud addresses.

## Consequences

- **The source differs from production.** Stored scores come from Alpaca's IEX feed, and yfinance
  has a longer history and different adjustments. A changed score can be a vendor difference, so
  rows record whether the source changed. This observation tests the path and session coverage. It
  does not reproduce production numbers.
- A label equal to the named session does not prove that the vendor's bar is final.
- The command does not check the exchange calendar. If the date is a holiday, no row reaches it and
  the result is incomplete.
- Each symbol is fetched once per observation. Production fetches once per position.
- Input frames stay in the local output directory and are not for publication.
- Nothing here is evidence of alpha, and it does not authorize resuming orders. That remains a
  separate decision.

## How to reverse

Revert the commit. Nothing else depends on it.
