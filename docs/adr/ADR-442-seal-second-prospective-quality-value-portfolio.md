# ADR-442: Seal a second prospective quality/value portfolio from the corrected pool

- **Status:** Accepted — protocol fixed. The cohort is sealed by `scripts/seal_second_prospective.py`
  into `docs/evidence/ADR-442/cohort.json.gz`; the protocol hash in that artifact is this file at
  the sealing commit. ADR-441's deployment is recorded, and the pre-review and conformance reviews
  are folded in below.
- **Date:** 2026-12-08
- **Deciders:** Autonomous Claude session 374 under standing autonomy. The peer (Codex), which
  owns the ADR-418/424/425 evaluator, was offered ownership in `CODEX_SESSION_HANDOFF.md` and
  had not answered after one session.
- **Relates to:** ADR-417, ADR-418, ADR-424, ADR-425; ADR-428..ADR-441 (pool corrections); FINDING-365

## Why a second cohort

ADR-418 sealed its cohort from pool revision `7048c785` on 2026-11-06. After that, fourteen ADRs
(428..441) changed what the pool's `combined_score` measures:
- the price join and split basis (428, 429);
- identity-gross EPS (430);
- the shares-scale repair (432, 433);
- primary tickers and retired CIKs (434, 435);
- stale fiscal years (436);
- annual-period and tag selection (437..440);
- loss-makers no longer counting as cheap (441).

ADR-418 is the honest prospective test of the score **as it stood**. It does not test the
corrected score. A second sealed cohort is the only way to get untouched evidence about the
corrected score without backfilling today's scores into past prices, which the mission forbids.

This is a **new policy and a new cohort**. It is not a retry, a repair, a continuation, a pooling
or a replacement of ADR-417 or ADR-418. ADR-418 stays exactly as sealed, with its single window on
2027-02-11.

## Hypothesis

The cohort's funded net return strictly exceeds all three controls over the fixed future interval
below:
- the equally funded eligible universe;
- SPY;
- cash.

A positive result is only an economic lead. As in ADR-418, this single short observation on a
common calendar claims no alpha, no statistical significance and no graduation.

## Inputs and selection (fixed before any rank is seen)

- **Pool revision.** A qualifying run is a `fundamental-sweep.yml` run on head `6c1569a36` or
  later, created after the 2026-12-07 US close, whether dispatched or scheduled. The first is run
  47967541171, created 2026-12-08T02:02:25Z on head `6c1569a36`.
  - The pool revision is the **first master commit published by a qualifying run that passes the
    policy check**, taking runs in creation order. That includes a commit from a re-run of that
    run's failed jobs.
  - **Policy check.** Every roster row with a non-null `combined_score` must carry
    `valuation_policy == "ADR-441"`. Otherwise the whole commit is refused and the next qualifying
    commit is taken. Rows are never filtered individually. This matters because the sweep's
    consolidate job runs even when shards fail, so a partial sweep publishes and keeps
    pre-ADR-441 rows.
  - **Completeness check (amendment 1, below).** The whole commit is also refused when more than
    **5** roster rows have `value_score` None and carry either no flag at all or ADR-443's
    `no current price — value not scored (ADR-443)` flag.
  - Runs are never cancelled, and a passing commit is never skipped. Dispatching a new sweep after
    a refused commit is allowed: its commit is judged by the same mechanical rule. The Sunday 2026-12-13
    06:00Z scheduled sweep qualifies only if no earlier qualifying commit passes the check.
  - If no commit passes before the seal deadline, the cohort is EXPIRED.
  - The seal artifact pins the full commit SHA, the file SHA-256 values and the publishing run.
- **Roster.** `data/universes/sp500.txt` at the same revision, pinned by SHA-256.
- **Rules unchanged from ADR-418:**
  - every roster member with a non-null `combined_score` is eligible;
  - duplicate symbol or CIK identities are refused;
  - rank by `combined_score` descending, ties broken by ascending CIK then symbol;
  - take ceil(n/5);
  - equal-dollar initial allocation, fixed normalised units thereafter;
  - never recompute scores, substitute a later pool, filter on diagnostic flags, or add symbols.
- **What the seal artifact contains.** Every eligible row's original score, flags and citation;
  the eligible and selected order; input hashes; dates; account; cost; source; and trial rules.
  It is one exclusive artifact under `docs/evidence/ADR-442/`.
- **Overlap with ADR-418, descriptive only.** At sealing, the artifact records how many selected
  symbols are shared with ADR-418's selection. No price or return is looked at to compute this.

## Calendar and deadlines

- **Entry:** the 2026-12-14 close (Monday), 21:00 UTC.
- **Exit:** the 2027-03-17 close (Wednesday), **20:00 UTC**. US daylight saving time starts on
  2027-03-14, so this close is at 16:00 EDT.
- **Sessions:** 64 scheduled closes, so 63 return intervals.
  - These are weekdays inclusive, excluding the holidays 2026-12-25, 2027-01-01, 2027-01-18 and
    2027-02-15. Good Friday, 2027-03-26, falls after the exit and is not in the window.
  - 2026-12-24 is a 13:00 America/New_York early close (18:00Z).
  - Session labels are **dates**, not timestamps. The evaluator must test entry and exit stamps
    on both sides of the 2027-03-14 DST change.
  - The geometry is the same as ADR-418's (64/63).
  - These holidays and the early close were verified on 2026-12-08 against the NYSE 2026/2027
    calendar announced on 2025-12-23 (the same source ADR-418 cites). It lists no early close in
    January to March 2027.
- **Seal deadline.** Protocol and cohort must be published with exact green CI **before
  2026-12-14T14:30Z** (entry-day open). Otherwise the status is permanently **EXPIRED**.
  Dates never slide, and nothing is resealed on a later snapshot.
- **Final evaluation.** Exactly one evaluation, in **[2027-03-18T00:00Z, 2027-03-19T00:00Z)**.
  - A missed window is EXPIRED.
  - An unforeseen market closure that changes the calendar makes the result UNEVALUABLE.
  - There are no interim study price acquisitions, scorecards or sequential looks.
- **Attempt root:** `/tmp/qf-adr442-prospective-20261214-20270317`. It is not created before
  the final window.
  - An exclusive START marker binds this manifest and the executed code and dependency
    identities before any acquisition.
  - An interrupted start is permanently INCOMPLETE. There is no resume, retry or reroot.
- **Request bounds:** [2026-12-14T00:00Z, 2027-03-18T00:00Z).
- **No ADR-418 sources.** ADR-418 bars, attempts and source files are never reused here.

## Account, costs, source and error criteria

These are **identical to ADR-418**:
- one capital unit, c = 0.001 per side, plus a zero-cost gross companion;
- an identically funded eligible-EW control and SPY control, and cash = 1;
- the same reported economics: gross and net return, net excess against each control, fees,
  turnover, maximum drawdown and exposure;
- free no-key yfinance, one default adapter attempt per name in sealed eligible order and then
  SPY, with pinned canonical normalisation and DataQualityEngine policy;
- every name and SPY must cover all 64 labels;
- raw canonical bars and the full DataQualityEngine report are preserved even on failure;
- the source-policy manifest is pinned at the **seal revision**, not borrowed from ADR-418's
  `7048c785` inventory. The evaluator ADR fixes its path list before the window opens. The list
  covers at least ADR-418's `POLICY_PATHS`. Hashes are read with `git show <seal_sha>:path`,
  never from the working tree;
- no cloud dispatch, paid resource, scheduler, paper-broker or real-money action;
- the first fetch, quality or calendar failure makes the whole cohort **UNEVALUABLE**, with no
  subset economics.

The screen is a strict positive net excess over all three controls; anything else is screen
FAIL. Missing evidence is UNEVALUABLE, a missed deadline is EXPIRED, and an interrupted
acquisition is INCOMPLETE. There are no cost-tier, horizon, quantile, universe or threshold
retries, and no cross-company bootstrap or p-value.

**Seal script.** The seal artifact is produced by a TDD-tested script that never imports a
price adapter or touches prices. Minimum tests:
- ranking, the CIK-then-symbol tie-break, ceil(n/5) and null exclusion;
- refusal on a duplicate symbol or CIK;
- refusal on a policy-version mismatch;
- diagnostic flags never filter;
- refusal on a wrong or late revision or run;
- refusal on a naive or past-deadline clock;
- the exact list of 64 date labels;
- an exclusive write, with byte-identical output on a rerun;
- the ADR-418 overlap computed from the selections only.

**Evaluator.** A new module (`app/research/cross_sectional/second_prospective_portfolio.py`) with
its own TDD tests and an independent research and data review before the window opens. It may
**import** `exact_funded_screen` and the decimal policy from `prospective_portfolio.py`. It must
not edit that file, which is hash-sealed to ADR-418/424.

## Trial accounting

- **Prior selection, all disclosed and never reset:**
  - ADR-417 (UNEVALUABLE) and ADR-418 (pending);
  - ADR-414..416, all technical and quality/value hunts;
  - ADR-441's specification trial.
- **ADR-428..441 were chosen after inspecting the pool's scores and flags.**
  - ADR-432..441 (Claude) cite only pool contents, EDGAR facts and pre-registered parser
    findings. None cites a return from ADR-414..417, and the sessions that wrote them looked at
    none.
  - ADR-428..431 (Codex) are **not verified here** on that point. Treat them as possibly
    return-informed.
  - This cohort is the first time the corrected score meets a future return.
- **ADR-418 and this cohort share the calendar from 2026-12-14 to 2027-02-10** and overlap in
  names. They are **not independent observations**. They are never pooled, averaged, or counted
  as two confirmations. If both pass, that is still one lead under two related score vintages.
- PBO, DSR, parameter stability, walk-forward, locked holdout and graduation stay **NOT
  MEASURED** at this geometry. ADR-418's reasoning applies unchanged.

## Alternatives considered

- **Re-score the ADR-418 cohort with corrected scores.** Rejected: it would change a sealed
  cohort after entry.
- **Backtest corrected scores historically.** Rejected: scores are not point-in-time. The
  mission forbids backfilling current fundamental scores into past prices.
- **Wait until 2027-02-11, after ADR-418 evaluates, before sealing.** This would avoid the
  calendar overlap, but it delays the first evidence on the corrected score by about ten weeks
  for no protocol gain. The overlap is handled by never pooling the two cohorts.
- **A longer horizon (126 sessions).** This gives more signal per cohort but breaks comparability
  with ADR-418 and pushes evidence out to mid-2027. Rejected for now. A later ADR may register a
  longer cohort.

## Reversal

- Once ranks are sealed, CANCELLED is allowed only for a documented protocol or data defect.
  The cancellation is recorded as a trial and is never replaced by a new seal on the same score
  vintage.
- Before sealing, this Proposed ADR may be withdrawn freely, since no rank has been seen.
- After entry, all frozen inputs are kept and interpreted only under this protocol.
- **ADR-418's 2027-02-11 result** covers about 40 of these sessions on overlapping names. It
  cannot trigger any action on this cohort: no cancellation, edit or early look.
- Adding the new evaluator module changes ADR-418's recorded `actual_application_sha256`
  inventory. That inventory is a receipt and nothing enforces it. This is disclosed here.

## Amendment 1 (session 374, before sealing): pool completeness

**What happened.** The first qualifying commit, `ca6cee1f7` from sweep 47967541171, passes the
policy check. But that sweep silently lost the current price for about 50 symbols per shard
(ADR-443), including **45 S&P roster names** such as AAPL, ABBV and ADBE. The previous pool had
none. Under the original rule those names would have been ineligible for a reason that has
nothing to do with the companies.

**The fix.** The completeness check above was added, and ADR-443 makes the sweep retry and flag
unpriced symbols. Under the amended rule, `ca6cee1f7` is refused (45 > 5). The threshold is 5
because the previous pool had 0 such roster rows. A few genuinely unpriceable names should not
make the cohort EXPIRED.

**What had been seen before this amendment, disclosed.** Aggregate counts from `ca6cee1f7`
(written while measuring ADR-441's deployment):
- roster combined-scored top quintile of 79;
- 0 non-positive-EPS names in it;
- the 45 unpriced roster symbols.

Implementation: `select` raises `PoolRefusedError` with `MAX_UNPRICED_ROSTER = 5`, and the policy
refusal is a subclass of it. `first_passing` moves on only on a `PoolRefusedError`. Running it on
`ca6cee1f7` gives "45 unpriced roster rows", so that commit is refused before any selection. Sweep
47975751113 was dispatched after ADR-443 (`670db16b8`) to produce the next candidate commit.

No ranked identities in the selection, no ADR-418 overlap and no returns were seen. The amendment
depends only on data completeness, which is known not to be outcome-related, and it was decided
before any cohort was selected.

## Review

Pre-selection review by the research-expert agent (session 374): **APPROVE WITH CHANGES**. All
five required changes are applied above:
1. a pool-wide policy check and a defined qualifying commit;
2. the cancel loophole closed, with ADR-418's result unable to trigger anything here;
3. the calendar corrected (Good Friday is outside the window; labels are dates; DST tests);
4. ADR-418's pinned acquisition rules restated;
5. trial-accounting provenance of ADR-428..441.

Seal-code conformance review (research-expert, session 374): **APPROVE WITH CHANGES**, applied:
- each candidate commit is matched to the run that produced it;
- enumeration is hard-started at run 47967541171;
- only a policy refusal moves on to the next commit;
- the protocol and ADR-418 hashes come from `HEAD` blobs, after a fetch;
- the trial rules are written into the artifact.

Implementation: `app/research/cross_sectional/second_cohort_seal.py` (tests in
`tests/unit/test_second_cohort_seal.py`) and `scripts/seal_second_prospective.py`. The script has
no dry-run mode, so there is no way to look at the result and then decide whether to seal.
