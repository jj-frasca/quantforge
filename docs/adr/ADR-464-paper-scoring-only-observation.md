# ADR-464: Observe paper scoring without any path to orders

- **Status:** Proposed. The paper lane belongs to Dot, who decides whether to merge and when to run.
- **Date:** 2026-12-15
- **Deciders:** Dot (paper lane owner); proposed by autonomous session 405, revised by session 406
  after Dot's review (QF-PAPER-OBSERVE-129-REVIEW-01)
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
| `unchanged` | the score is identical; this does not show whether it was rescored |

Labels are descriptive. The receipt makes these claims separately, because none implies another:

| Claim | Values | Evidence |
|---|---|---|
| Source reached the session | yes / no | last bar of the input fetched in this run |
| Session measured | `measured` / `not_yet_measurable` / `not_shown` | a dated point for that session in a changed score |
| Dated history | `preserved` / `lost` / `unverified` / `none` | every earlier curve date, compared one by one |
| Expected session sequence | always `unknown` | no exchange calendar is consulted |
| Vendor finality | always `unknown` | not checked |

- `not_yet_measurable` means the position was frozen at or after that session's bar, so production
  has nothing to score. The score's own `as_of` still shows the session, which is why `as_of` is not
  used as evidence of measurement. Every promotion made by the run itself is in this state.
- `unverified` means the earlier score had a bar count but no dates. `none` means there was no
  earlier forward bar.
- Missing dates, dates inserted into the known span and weekdays without a bar are listed. The
  weekdays include holidays and are for a person to check.
- Dates that survive with different equity values are counted as revised. A vendor difference
  revises them all, so this is reported and does not affect the verdict.

The command prints **ACCRUAL SHOWN** and exits 0 only if there is at least one active row and, for
every one, the source reached the session, the session was measured, and the dated history was
neither lost, unverified nor inserted into. Otherwise it exits 3. One promotion is enough to
prevent it; the separate claims then show what the other rows did. Rows that disappear, closed rows
that change, two bars for one session and changes to a frozen rule are errors.

The first version called a run complete when `as_of` matched the session and the number of forward
bars had not fallen. Dot showed that it passed when one known session was replaced by the new one,
and when a position frozen after the session had no forward bars. Both are now tests, beside a
control in which the history is preserved.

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
  does not reproduce production numbers or show that Alpaca's scores would match.
- It does not exercise #128's cutoff code, because the session is named instead of derived from the
  launch time. It is not evidence that ordinary accrual has recovered.
- A label equal to the named session does not prove that the vendor's bar is final.
- The command does not check the exchange calendar. If the date is a holiday, no source should reach
  it. A session skipped between the old history and the named one does not block the verdict; it
  appears only among the weekdays without a bar.
- Each symbol is fetched once per observation. Production fetches once per position.
- Input frames stay in the local output directory and are not for publication.
- Nothing here is evidence of alpha, and it does not authorize resuming orders. That remains a
  separate decision.

## How to reverse

Revert the commit. Nothing else depends on it.
