# ADR-454: Pre-register one literature rule at N = 1: long-only gross profitability against the equal-weight universe

- **Status:** Accepted (blind research-expert pre-review: APPROVE WITH CHANGES; all 10 required
  changes and 3 optional ones applied) — pre-registration only. Nothing is run by this ADR. The run waits for the
  point-in-time input named under "Input requirements" and for the implementation record.
- **Date:** 2026-12-10
- **Deciders:** Autonomous session 382 under standing autonomy
- **Trigger:** FINDING-376 step 2. FINDING-379 (the coded gate conditions at N = 1 are not a
  test with a known size).
- **Related:** ADR-024 (cross-sectional gate, equal-weight benchmark), ADR-029 (fundamentals
  division), ADR-046/104 (cumulative trial denominator), ADR-417/418 (long-only top-quintile
  funded account), ADR-431 (offline original-filing panel), ADR-447 (financials excluded),
  ADR-452 (long-only construction in the graduating path)
- **Number:** ADR-453 is left for the peer's original-filing pilot, which is still numbered
  ADR-452 in its own worktree and must be renumbered.

## Author blindness (stated first, because the test depends on it)

The author (session #382) has **not** opened FINDING-375 to 378, `docs/evidence/FINDING-37[4-8]/`,
ADR-452's document, `.claude/STEP2_SEALED_CONTEXT.md`, the Codex handoff or Codex ledger, or
any commit body that quotes their outcomes, and has not listed `docs/findings/`. The author read
`RUNNING_STATE.md` sections that were blinded by sessions #379 to #381, the outcome-free summary in
`validation-methodology.md` "Author blindness", FINDING-379 in full, and the code below.

What the author *does* know, disclosed so a reviewer can judge it:
- FINDING-375/376 as summarised in the ledger: the gate's search penalty requires a true Sharpe
  of about 1.8, while the published large-cap quality/value premium is about 0.28. That is a
  statement about the literature, not about this rule on this data.
- The project's static-snapshot `xs_quality` factor failed MinTRL. That result used a
  non-point-in-time score with a large search denominator. It says nothing about the sign of a
  point-in-time gross-profitability tilt.
- No outcome of gross profitability, measured point in time on this universe, has been seen by
  anyone in this project. As far as the record shows, it has never been computed.

## Context

FINDING-376 showed that the deflation bar is the price of searching. Its step 2 asks for exactly one
rule from the cited literature, frozen before any evaluation, read once at N = 1. FINDING-379 then
showed that the gate's three evaluable N = 1 conditions (in-sample Sharpe > 0, holdout Sharpe > 0,
holdout Sharpe > equal-weight Sharpe) pass synthetic nulls 8 % to 39 % of the time, depending on
construction, drift and turnover. So step 2 must name a **primary test with a known size**, and
keep the gate conditions only as necessary conditions.

Historical point-in-time fundamentals do not exist in this repository at scale. Today's
`run_cross_sectional_search` takes static score snapshots broadcast over every date
(`search._build_report` flags this). Running a historical test on current scores would be
look-ahead, and the mission forbids it. So this ADR fixes the rule, construction, test and
accounting **now, before the input exists**. That is the cleanest available timing: no one can
have seen the outcome, because it cannot be computed yet.

## Decision

### 1. The rule: Novy-Marx (2013) GP/A signal, project construction

The **signal** is the paper's. The **construction is not**. The paper's headline portfolios are
value-weighted, use NYSE breakpoints over all NYSE/AMEX/NASDAQ stocks, and are top-minus-bottom.
This ADR departs from that in three stated ways: equal weight, breakpoints from this universe
(S&P 500 ex-financials), and a long-only top quintile (§2 argues the last).

- **Signal:** GP/A = gross profit / total assets, from the same annual 10-K (the existing
  `fundamentals.quality.gross_profitability`). **Gross profit is the reported `GrossProfit` fact
  if present in the original 10-K; otherwise `Revenues − CostOfRevenue` from the same filing and
  annual context; otherwise unscorable.** Negative gross profit is scorable. Higher is better. No
  winsorising, no industry adjustment, no combination with any other signal.
- **Exclusions:** financial firms (SIC 6000–6999), as in the paper and ADR-447. Firms with
  missing or non-positive total assets are unscorable for that formation.
- **Formation timing:** one formation per year at the last NYSE close on or before 30 June (the
  paper's June formation). A firm's score uses its most recent annual 10-K whose filing date is at
  least **five complete sessions** before the formation close (ADR-431's disclosure lag), and
  whose fiscal year ended no more than 18 months before the formation close. Otherwise it is
  unscorable that year. This is a point-in-time refinement of Fama-French's "fiscal year ending
  in calendar year t−1" rule, not the paper's rule. 10-K/A amendments are ignored
  (as-first-filed values).
- **Share classes:** one line per issuer (CIK). Keep the class with the larger formation-date
  dollar volume.
- **Ties:** symbols are sorted lexicographically before `rank(method="first")`.
- **Portfolio:** long-only top quintile of scorable eligible firms, equal weight
  (`long_only.long_only_weights`, `quantile = 0.2`, `k = max(1, int(0.2 · n_valid))`). Held
  until the next formation.
- **Delistings (both book and benchmark):** a holding that delists between formations earns the
  vendor's delisting return if the input supplies one (Shumway 1997). Otherwise it is sold at its
  last close and flagged. The proceeds are reinvested pro rata to the remaining holdings' current
  values.

**Why this rule and not the other two named candidates.** The FINDING-376 brief named Piotroski's
F-score, Novy-Marx gross profitability and book-to-market. The choice is made on methodology only:
1. **Fewest free choices.** GP/A is one ratio of two audited line items. The F-score is nine binary
   signals, and FINDING-324 already records that the project's version departs from Piotroski's
   (same-row assets for ROA). Book-to-market needs a point-in-time market capitalisation and a
   book-equity definition (deferred taxes, preferred stock), which means more inputs and more
   forks.
2. **The paper's own scope is closer to this universe.** Piotroski's F-score was built and tested
   within the highest book-to-market quintile, which a large-cap universe sort does not reproduce.
   GP/A is defined and sorted over the whole cross-section. (No claim about the size of the
   paper's large-firm subsample result is made or relied on here.)
3. **Its input is already bound.** ADR-431 binds gross profit and total assets as original
   US-GAAP concepts, so the point-in-time route does not need new concept policy.

### 2. Construction: long-only (option b), on benchmark comparability

The gate's benchmark is the equal-weight long-only universe (ADR-024: "why not just hold it?").
The question that benchmark asks is: **does tilting the held universe toward high-GP firms do better
than holding all of it?** A long-only top-quintile book minus the equal-weight universe is
exactly that tilt. Both legs are fully invested in the same universe, so their difference is
mostly the selection. It is not purely the selection: high-GP firms may have a market beta below
or above the universe's. **H₀ is about raw active return, including any beta difference.** That
does not affect the test's size, but it does affect what a result means. So the active beta and
an OLS alpha of a_m on the EW return are reported as descriptive numbers, not as a second test.

A dollar-neutral book answers a different question. Its return has roughly zero market beta,
and the benchmark has beta near one. Comparing their Sharpe ratios mixes the equity premium into
the verdict, and that holds whatever the signal does. The long-only difference has no such
mismatch. That is the whole argument. It does not depend on any pass rate, and the primary test
below is constructed so that market drift does not enter its size (FINDING-379 reading 2 is about
the gate conjunction, not about an active-return test).

The construction is ADR-452's long-only path. No threshold, gate field or hash-pinned ADR-418/442
file changes.

### 3. Universe and survivorship

- **Universe:** S&P 500 constituents **as of each formation date** (point-in-time membership),
  minus financials. Firms added between formations are not bought until the next formation.
- **Prices:** daily split- and dividend-adjusted closes for every member, **including firms
  later delisted or acquired**, through their last trading day.
- A run on today's roster, or without delisted prices, is **not authorised** by this ADR. Survivor
  conditioning biases both legs of the difference in an unknown direction, so there is no honest
  correction. A later ADR may argue for a labelled survivorship-conditioned run; this one does
  not allow it.

### 4. Evaluation window

- **Out-of-paper-sample only.** Novy-Marx's sample ends in 2010. Evaluate daily returns from the
  first formation on or after 2011-06-30 through the last complete formation year in the input.
  Any earlier data the input contains is not read, not even for warm-up (the rule needs none).
- **Minimum length:** 60 complete calendar months. Shorter input means the rule is **not run**
  (recorded as `NOT_RUN_SHORT`); it is not run on a shorter window instead.
- There is no in-sample/holdout split. There is nothing to fit, so the whole window is out of
  search. The gate's `split_panel_holdout` tail is still computed and reported, because the gate
  conditions below read it.

### 5. Costs and account

- **Primary:** 10 bp per unit of one-way turnover at each formation and each forced sale
  (`cost_rate = 0.001`, the engine default and ADR-418's per-side c). The equal-weight universe is
  charged the same rate on its own membership turnover.
- **Drift:** the primary account holds share quantities between formations (buy-and-hold within the
  year, as in the paper's annual rebalance). It does **not** use the engine's daily constant
  target weights, which rebalance to equal weight daily without charging for it. The equal-weight
  benchmark is held the same way: equal weight at each formation, buy and hold within the year.
- **Sensitivity (descriptive, not tested):** net results at 25 bp and 50 bp. They are reported
  alongside the primary result. They are not a second test and cannot change the verdict.

### 6. The primary test (known size)

- **Statistic:** a_m = (Π(1 + r_book,d) − 1) − (Π(1 + r_EW,d) − 1) over the trading days d of
  calendar month m, both legs net of costs, with costs deducted on the day incurred. Partial first
  and last months are dropped. H₀: E[a] ≤ 0. H₁: E[a] > 0.
- **Test:** one-sided t-test with the Newey-West (1987) HAC variance, Bartlett kernel, lag
  L = floor(4·(M/100)^(2/9)) for M months (the Newey-West 1994 rule), compared to the
  Student-t(M − 1) critical value at **α = 0.05**.
- **Size check before the run (part of the implementation record):** a frozen synthetic
  calibration at the realised M, under zero-mean AR(1) active returns with φ ∈ {0, 0.2, 0.4},
  and innovations that are Student-t(5) or GARCH(1,1) (α₁ = 0.10, β₁ = 0.85, Gaussian), with
  10,000 replicates per cell. Branches:
  1. HAC-t empirical size ≤ 0.06 in every cell → the primary p-value is the HAC-t one.
  2. Otherwise the stationary block bootstrap (Politis-Romano, mean block length 6 months, 10,000
     resamples), which resamples the centred a_m, studentises each resample with the same HAC
     variance, and takes one-sided p as the share of bootstrap t ≥ observed t. The bootstrap goes
     through the same calibration grid. If its size is ≤ 0.06 in every cell, it is the primary.
  3. If neither passes, the verdict is `NOT_RUN_SIZE`, and both calibrations are published.
  The branch is decided by the calibration, before the real data are read. The size is then
  stated as "≤ 0.06 by calibration", not as exactly 0.05.
- **Secondary, reported but not a separate verdict:** the same p-value Bonferroni-adjusted for
  the three candidate rules (threshold 0.0167). This prices the choice among the candidates in
  case a reviewer does not accept §8's argument for N = 1.

### 7. Gate conditions (necessary, not sufficient)

On the same net daily series, report the coded `GraduationGate` conditions with
`n_trials = 1` and the default `GateConfig`:
- in-window Sharpe > 0 (`dsr_ok` at N = 1; MinTRL is 0 years at N = 1 and is reported as such);
- holdout-tail Sharpe > 0 (`holdout_ok`);
- holdout-tail Sharpe > equal-weight Sharpe (`beats_buy_and_hold_ok`), where the equal-weight
  series is §5's buy-and-hold benchmark, not the engine's daily-rebalanced one.

PBO and parameter stability are **undefined for a single configuration** (`_MIN_CONFIGS_FOR_PBO
= 2`). They are reported as `NOT_APPLICABLE`, and the reason is stated. They are not treated as
passed. That is why the result is called a lead and never a graduate (§9).

### 8. Why N = 1 against the cumulative denominator (ADR-046/104)

ADR-046 counts every evaluated configuration because the reported strategy is the **maximum over
outcomes the search saw on this data**. The denominator prices that selection. It does not apply
here, for three reasons:
1. **No outcome-dependent selection on this data.** The rule, timing, quantile, universe, costs,
   test and window are fixed in this document before any point-in-time GP return on this universe
   exists. None of the 3,672 prior trials is this rule on a point-in-time panel, and none can have
   informed its parameters, which come from a 2013 paper. Disclosure: GP is one leg of the
   static, non-point-in-time `quality_score` composite behind `xs_quality`/`xs_quality_value`,
   and that composite's failed MinTRL is known to the author. No standalone GP return and no
   point-in-time GP return has been computed.
2. **The choice among candidates was blind.** It was made on the methodology in §1 by an author
   who had not seen FINDING-377/378. In case that is not accepted, §6 reports the Bonferroni
   line for the three candidates.
3. **The cumulative count would price the wrong thing.** Adding 3,672 technical and static-score
   configurations to a hypothesis they did not select would demand a Sharpe of about 1.8 for a
   premium the literature puts at 0.28. FINDING-376 shows that this makes the question
   unanswerable rather than more careful.

What N = 1 does **not** price is selection inside the literature: publication bias and the factor
zoo (Harvey, Liu & Zhu 2016), and post-publication decay (McLean & Pontiff 2016 report returns
about 58 % lower after publication). §4's post-sample window and §10's power, which is planned
on a decayed effect, are this ADR's answer to that. At N = 1 MinTRL gives no protection at all, so
the protection rests entirely on this document being frozen before the input exists. **If any
outcome of this rule on point-in-time data is seen before the freeze commit, the pre-registration
is void** and must be redone by a blind author.

### 9. Verdict classes (exhaustive)

- `LEAD`: primary p < 0.05 **and** all three gate conditions in §7 hold. This is an economic lead
  on one historical window. It is not a graduate and not alpha. It earns a prospective
  confirmation under its own ADR. It is never added to the paper book on this evidence.
- `TEST_ONLY`: primary p < 0.05, but at least one gate condition fails. Report which one.
- `NULL`: primary p ≥ 0.05. Report the point estimate and the one-sided 95 % upper confidence
  bound on the annualised mean active return, from the same HAC standard error (or from the
  bootstrap, if §6 branch 2 was taken), and say that the effect is **not distinguishable from
  zero at this power**, not that it is absent.
- `NOT_RUN_SHORT` / `NOT_RUN_INPUT` / `NOT_RUN_SIZE`: the input fails §4 or the requirements
  below, or §6's calibration fails. No real-data return is computed.

All verdicts also report: gross and net annualised return of book and benchmark, the active return,
tracking error, information ratio, turnover per formation, maximum drawdown of both, the number of
names per formation, the number of unscorable firms per formation, and the cost sensitivity lines.

### 10. Power (computed before any data, stated honestly)

[ASSUMPTION] Tracking error of an equal-weight large-cap GP top quintile against the equal-weight
universe is 4–8 % a year (GP sorts carry sector tilts, so the upper end is plausible).
[ASSUMPTION] A window from 2011-07 to 2025-06 gives M = 168 months (14 years). Then the standard
error of the annualised mean active return is about 1.1–2.1 %, and the 80 %-power detectable
effect (one-sided α = 0.05, about 2.49 SE) is **about 2.7–5.3 % a year**.

The literature's long-short GP spread, cut by about half for post-publication decay, and then
roughly halved again because a long-only tilt captures only the top leg against the average, is
on the order of **1 % a year** [ASSUMPTION]. **So this test can detect only an effect several times
the size the literature leads us to expect.** The likely honest outcome is `NULL`, with an upper
bound. That is still worth having: it bounds the premium net of costs on this universe, which
nothing in this project does today. This paragraph is written before any result, so that a
`NULL` cannot be called a surprise, and a `LEAD` will be read against a prior that says it is
probably too large to be true.

## Input requirements (the run is blocked until these are met)

A point-in-time panel, under its own data ADR, providing for every formation from 2011-06-30:
1. S&P 500 membership as of the formation date;
2. for each member: SIC code, and gross profit and total assets from the as-first-filed annual
   10-K with its filing date (ADR-431's original-concept binding and five-session lag);
3. daily adjusted closes for every member from formation to the next formation or to delisting;
4. the same, passed through `DataQualityEngine` with its report retained. Flags are reported; no
   row is dropped unless a data ADR frozen before the run says so.

**Blindness of the data builder.** Validation of that panel is restricted to price and
fundamentals integrity checks. **No portfolio sorted on any fundamental may be formed from it
before this ADR's run**, by any session or the peer. Doing so voids this pre-registration (§8).

Candidate routes, none chosen here: the peer's original-filing historical pilot (ADR-431 family,
to be renumbered from its uncommitted ADR-452), or the SEC Financial Statement Data Sets, which are
free, quarterly, as-filed and carry filing dates. Membership and delisted prices are the
expected hard part. yfinance does not serve most delisted tickers, so a second free source would
need its own data ADR. **If none can be found, the blocker is recorded and this ADR stays
unrun.** It does not fall back to anything else.

## Implementation record (a separate file, added before the run)

This ADR is frozen as committed; it is not amended. The implementation goes in
`docs/evidence/ADR-454/implementation.md` and the code it names: a point-in-time score strategy
that consumes a dated (formation × symbol) GP panel; the annual buy-and-hold account for book and
benchmark; the HAC one-sided test, the bootstrap, and their frozen size calibration; and a runner
that refuses to run unless the SHA-256 of both this ADR and the implementation record match the
values recorded in the freeze commit. All of it is tested on synthetic data first. The runner
writes its result exclusively, and runs once.

## Alternatives considered

- **Dollar-neutral through the unmodified gate.** Rejected on comparability (§2), not on pass
  rates.
- **Read the coded gate conditions as the test.** Rejected: FINDING-379 shows they have no fixed
  size.
- **Charge the cumulative denominator.** Rejected (§8). It would make the question unanswerable,
  which does not make it more rigorous.
- **Run now on current scores.** Forbidden by the mission (look-ahead).
- **Prospective only.** ADR-448's series already does this for the combined score. It cannot detect
  less than about 2.5–3 % a quarter. A historical point-in-time window is the only route to a
  14-year sample, and this ADR is that route.

## Consequences and reversal

No code, threshold or data changes. Reversal before the run: mark this ADR `Withdrawn`, and say
why. Reversal after the run: impossible by design. The result stands as published, whatever it is.
A different rule needs its own ADR, and the two are counted together (N = 2) from then on.
