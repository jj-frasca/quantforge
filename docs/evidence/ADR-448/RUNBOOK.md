# ADR-448 series runbook (seal, custody, evaluation)

This is the operator procedure for the pre-registered cohort series, so it does not depend on any
local, gitignored state. The rules themselves are in ADR-448, ADR-449, ADR-450 and ADR-451. Run
all commands from `backend/` as `PYTHONPATH=. uv run python …`.

## Automatic runner (ADR-470)

The launchd job `com.jjfrasca.quantforge-windows` performs every seal and evaluation below, and the
ADR-442 evaluation, every 30 minutes while its window is open. To do a step by hand, run
**`scripts/cohort_window_runner.py`**, never the underlying script: two published seals of one
cohort cancel it. The log, `~/.claude/_reports/cron-qf-windows.log`, gives one state per step:

| State | Meaning | What to do |
|---|---|---|
| `published`, `done` | The evidence is on `origin/master` | Check CI. Write up an evaluation |
| `waiting` | The final close is not published yet | Nothing |
| `refused` | The script refused and wrote nothing | Read `~/.quantforge-windows/<step>/output.log`, fix the cause |
| `unpublished` | The step ran, but its commit or push failed | The next run retries. The commit is in `~/.quantforge-windows/<step>/tree` |
| `blocked` | An attempt began and did not finish, or its root exists | Never rerun it. Inspect the root and record the outcome |
| `not sealed` | The cohort has no artifact | Check for a `MISSED` marker |

Sections 1 and 3 describe what the runner does, and what is left for a session.

## Calendar

| # | Entry close | Seal deadline (09:30 New York on entry day) | Evaluation day (UTC) |
|---|---|---|---|
| 1 | 2026-12-14 | sealed `04cf0e87b` | 2027-03-18 |
| 2 | 2027-03-17 | 2027-03-17 | 2027-06-17 |
| 3 | 2027-06-16 | 2027-06-16 | 2027-09-17 |
| 4 | 2027-09-16 | 2027-09-16 | 2027-12-16 |
| 5 | 2027-12-15 | 2027-12-15 | 2028-03-17 |
| 6 | 2028-03-16 | 2028-03-16 | 2028-06-16 |
| 7 | 2028-06-15 | 2028-06-15 | 2028-09-18 |
| 8 | 2028-09-15 | 2028-09-15 | 2028-12-15 |

A seal window opens at the close 5 sessions before entry.

## 1. Seal (each cohort, inside its seal window)

0. **The sweep.** The seal needs a green `Fundamental sweep (sharded)` run inside the
   window (created in it, or still running when it opened). The Sunday 06:00Z schedule always falls in it. If that run failed, dispatch
   `gh workflow run "Fundamental sweep (sharded)"` inside the window and wait for the bot's pool
   commit.
   Before dispatching it on a weekday, run `scripts/vendor_close_ready.py <last session>` and wait
   for READY (ADR-468). READY comes no earlier than 09:30 New York the next day (ADR-472). To sweep
   the same evening instead, all six ETFs must say `published` and the sweep must finish before
   20:00 New York. While the newest close is empty, the sweep's price fetch is rejected for
   every affected company, which then gets no value score. Too many of those and the seal refuses
   the pool.
1. `scripts/seal_cohort_series.py <i>`.
2. Commit `docs/evidence/ADR-448/cohort-<i>.json.gz` and push.
3. Push CI must be green **before the deadline**. The evaluator later proves this from CI
   `createdAt`.
4. **Disclose dead eligible names (FINDING-393), after the push.** The pool keeps a company until
   SEC drops its ticker and the next weekly sweep runs, so a seal can admit a name that no longer
   trades. That name later uses one of the 5 eligible cash-from-entry slots (ADR-449). Do not
   select by ticker-map absence: a ticker can linger after the stock stops trading, and a
   successor can reuse the symbol under a new CIK. Check every eligible issuer by its pool CIK
   instead (~10 min, SEC metadata only, no prices or scores), from `backend/`:
   ```
   PYTHONPATH=. uv run python scripts/seal_exit_disclosure.py ../docs/evidence/ADR-448/cohort-<i>.json.gz
   ```
   It looks at filings accepted in the year before the seal and prints every name that is not
   `none`: `same_symbol_successor` (SEC's map now gives the symbol another CIK),
   `equity_removal_filed` (a Form 25/25-NSE for an equity class; whether holders got cash is NOT
   read), `possible_issuer_succession` (an equity removal on the same CIK 0–30 days after an
   8-K12B/8-K12G3, i.e. a successor issuer's registration; exchange ratio and price continuity
   are NOT read; ADR-485). If the same equity removal also matches a transfer,
   report possible succession first and review all matching filings (ADR-486). Other flags include
   `possible_venue_transfer` (an issuer-filed Form 25 within three days of an 8-A12B
   on the same CIK; matching security classes and the venue are unverified, and the removal
   class may be unread), `notice_only` (8-K Item 3.01 or Form 15 without such a removal),
   `unknown` (no CIK, a failed fetch, an unpaired removal whose class is unclear, or a
   symbol missing from the map). Copy its
   output into `RUNNING_STATE.md`. Acceptance time is filing metadata, not when the market knew.
   This is a disclosure only. It never changes the seal.
   Cohort 1 had two such names, AES and TECH. Both went private on 2026-12-02, six days before the
   seal. Run on cohort 1 after the fact (session #429, 2026-12-20; 382 eligible): 370 `none`;
   `equity_removal_filed` AES, TECH, OKE; `same_symbol_successor` SYY; `notice_only` BMY, CCL,
   EXE (warrants only), TTD; `unknown` GM, HLT, KHC, WMT (issuer Form 25s filed as HTML, after an
   8-K Item 3.01). Rerun with `venue_transfer_filed` (session #430, 2026-12-21): those four are
   now `venue_transfer_filed` (each filed an 8-A12B minutes before its issuer Form 25), all other
   names unchanged. A removal or 3.01 can still be a transfer the pairing misses, so read each
   flagged filing before calling a name dead; OKE was not read further. ADR-484 qualifies
   that historical `venue_transfer_filed` label as `possible_venue_transfer`: filing proximity
   alone never verified class continuity or the venue. No new cohort collection was run.
   Rerun with ADR-485 (session #434, 2026-12-21): OKE moves to `possible_issuer_succession`
   (8-K12B 2026-09-10, 25-NSE on Common Stock 09-18; Dot's source review found a one-for-one
   common-for-common succession with uninterrupted trading); all other 381 names unchanged.

Not sealing is allowed only on a mechanical failure. Record it as
`docs/evidence/ADR-448/cohort-<i>-MISSED.json` with receipts.

## 2. Custody (every ISO week of each holding period)

- **Automatic.** The launchd job `com.jjfrasca.quantforge-custody` (ADR-451) runs
  `scripts/cron_cohort_custody.sh` daily at 22:30 local. Its log is
  `~/.claude/_reports/cron-qf-custody.log`.
  If a bot pushed first, it publishes the receipt from a temporary worktree (ADR-462). Local
  `master` then holds a duplicate commit, which `git rebase origin/master` drops.
  Never merge it: a receipt added by two commits counts as corrupt (ADR-450).
- **Manual,** if this week's receipt `docs/evidence/ADR-448/custody/cohort-<i>/<YYYY-Www>.json` is
  missing: run `scripts/run_cohort_custody.py`, then commit only that receipt and push.
- **Never** open, move or delete `~/.quantforge-custody/`, and never print a price from it.
- **Before cohort <i>'s evaluation window,** every receipt must be on `origin/master`, with a push
  CI run.

## 3. Evaluation (the evaluation UTC day only; run before any other work)

0. **Wait for the last close (ADR-468).** Yahoo can leave the newest session's close empty for
   hours, and no evaluation can be retried. ADR-442 becomes `UNEVALUABLE` at the first rejected
   fetch. An ADR-448 cohort does if SPY fails, or if too many names do. Run
   `scripts/vendor_close_ready.py <last session before the evaluation day>` (2027-03-17 for
   cohort 1 and ADR-442) and start only when it says READY. While it says NOT READY, repeat it every
   30 minutes. If it is still NOT READY at 21:00 UTC, start anyway, so the window is not missed.
   The probe never says READY before 09:30 New York on the evaluation day (13:30 UTC in summer,
   14:30 in winter). Do not start earlier because the ETFs say `published`: the 2026-12-16 close was
   served all evening and withdrawn around 01:00 UTC (ADR-472).
1. **On 2027-03-18 only:** run ADR-442 first, with `scripts/second_cohort_study.py`, which takes
   about 16 minutes. FINDING-393 expects it to end UNEVALUABLE at AES, because AES went private
   on 2026-12-02. Run it anyway, exactly once, so that its status comes from the protocol.
2. `scripts/evaluate_cohort_series.py <i>` takes about 13 minutes. It needs `gh` auth and a full
   (non-shallow) clone, and no uncommitted change in the ADR-448/449/450 docs or the series
   modules.
   - **Environment refusals** (shallow clone, fetch, gh, dirty rule paths) write nothing. Fix the
     cause and rerun inside the window.
   - A **seal defect** writes `cohort-<i>-CANCELLED.json`. Commit it.
   - After the window, the run writes `cohort-<i>-EXPIRED.json`. Commit it, with the mechanical
     cause.
3. Commit `docs/evidence/ADR-448/cohort-<i>-evaluation/` and push.
4. **After the window closes:** `scripts/evaluate_cohort_series.py <i> --archive-custody`. Commit
   `cohort-<i>-evaluation/custody/`.
5. **Report the cohort excess** next to the candidate's `floor`, the rescaled FINDING-370 critical
   excess and MDE. Report an |excess| below the critical value as "indistinguishable from a random
   selection of the same size". Compute no cross-cohort statistic before 2028-12-15.

## 4. Aggregate (once, after cohort 8)

Run `cohort_series_stats.aggregate(excesses)` on the evaluable cohorts' excesses. It is
INCONCLUSIVE if n < 6. FINDING-372: the test is conservative under positive skew.
**FINDING-373 (binding, SIZE_MARGINAL):** print the estimated size next to the p-value:
"estimated size 0.061 at nominal 0.047 under a negatively skewed profitability-tilt proxy
(FINDING-373); 0.028–0.039 under positively skewed value/profitability factors (FINDING-372)".
Also print the sample skewness of the n excesses (descriptive). This changes no PASS/FAIL reading.
`cohort_series_stats.size_disclosure(excesses)` returns all four numbers to print.
**FINDING-374 (binding, POWER_INADEQUATE):** also print "power against a premium of the
post-2000 historical large-cap size (0.41% per quarter): 0.085 (0.084 without selection noise;
0.079 since 2010); MDE at 80% power 2.8%". Write a FAIL as "not informative against a premium
of the post-2000 historical size (power 0.085)", never as evidence that the premium is absent.
Report the 95% upper bound as the series' main contribution.
`cohort_series_stats.power_reading(aggregate_result)` returns these numbers and the FAIL sentence.
