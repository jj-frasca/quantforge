# ADR-445: Complete prospective economic evidence before the final decision

- **Status:** Accepted after exact independent research/data prereviews; no market execution
- **Date:** 2026-12-08
- **Deciders:** Codex W50 session5 under standing autonomy
- **Extends:** ADR-442/444; never changes ADR-418/424/425 or either sealed cohort
- **Finding:** FINDING-371 (recovery renumber; original prereviews used367)

## Problem and bounded task

A peer published ADR444's complete second-cohort evaluator while our independent
implementation plan was being reviewed. Reuse that publication (365820fc7); the
unpublished duplicate plan/tests/CLI were preserved in scratch and removed. No
second evaluator, new cohort, source acquisition or economic experiment is adopted.

The published evaluator checks time before `terminal("COMPLETE", ...)`, then
assembles, serializes, writes and fsyncs the entire economic result without another
decision sample. A delayed economic write can therefore publish COMPLETE after
the sole registered window, despite ADR442/444 requiring an in-window completion.
This is an actual reachable timing boundary, to be demonstrated by a collected
RED test using injected storage delay. Fix only that evaluator's final publication
boundary and its CLI/tests. Do not expand into other preflight hardening.

Current scorecard:3330 experiments/607 symbols/9007936 represented lifetime trials,
zero ADR018 survivors; paper/XS bytes unchanged from prior negative scorecard.
The immediate obstacle is honest evaluation of the already sealed prospective
quality/value edge. This delivers conditional evaluation capability, not alpha.

## Frozen economics and selection accounting

ADR442 remains immutable:468 eligible/94 selected,64 DATE labels/63 intervals,
entry2026-12-14 close21UTC, exit2027-03-17 close20UTC, Dec24 early18UTC, DST as
sealed. Exact request [2026-12-14T00Z,2027-03-18T00Z), sole final window
[2027-03-18T00Z,2027-03-19T00Z), unchanged registered root. No current data/provider
or root creation. No retry/resume/redraw/reroot/threshold weakening.

One funded capital unit; equal-dollar fixed units,10bp at entry and actual
liquidation notional; same gross/net, fees, exposure, turnover, drawdown and EW/SPY/
cash controls. Unchanged `funded_hold` and `exact_funded_screen` determine strict
positive net excess versus ALL three; ties FAIL. A PASS is only an economic lead.
PBO/DSR/stability/WF/holdout/graduation remain NOT MEASURED. Preserve every prior
hunt and414–418/441 specification trial; no new economic trial/effective-N reset.
Shared59 names/calendar exposure mean418/442 are never pooled, averaged,
bootstrapped or counted as independent confirmations.418 results cannot change442.

Retain current444 source defaults/pacing/manifest/protocol/cohort hashes/request
order and all-or-nothing failure policy. Original418 files stay byte-exact. Service
cost$0. No keys/paid services/cloud/broker actions.

## Finite candidate and commit boundary

1. Complete ALL account arithmetic, exact comparison/verdict, evidence assembly,
   serialization/hash, exclusive `candidate.json` write, file fsync AND directory
   durability BEFORE the final aware-UTC decision sample. Candidate is explicitly
   UNCOMMITTED and nonauthoritative by itself. Preserve full original canonical
   sources/DQ UUID/time/warnings/dataset evidence as444 already does.
2. If final sample is outside the window, retain candidate uninterpreted and write
   authoritative INCOMPLETE receipt with NO accounts/screen/economic fields.
   Never promote/recompute/resume/retry it.
3. If final sample is inside, immediately decide completion using only the already
   complete immutable candidate/hash. Then write an exclusive small durable
   `result.json` commit receipt. No finance/comparison/verdict/economic assembly,
   serialization or candidate rewrite after that sample. Return/print only this
   small receipt. Record `decision_at` separately from a subsequent metadata-write
   observation. Small metadata bookkeeping may finish later; do not claim its
   fsync was in-window or that blocked OS I/O has a hard time bound.
4. Only a durable valid COMPLETE receipt plus its matching UNCOMMITTED candidate
   authorizes a completed result. Add readers which verify protocol/synthetic/
   cohort/START identity, aware decision timestamp inside the fixed window and
   candidate hash before exposing accounts. Missing/corrupt receipt/candidate,
   digest mismatch or storage failure before durable commit is permanently
   INCOMPLETE; propagate errors, never recover/retry/write a replacement commit.
   Readers are read-only and never enable a new completion decision. Their checks
   validate structure/identity/hash/time, not physical durability: retained JSON
   cannot prove a past fsync succeeded or that no known writer error occurred.
   Successful storage operations and filesystem semantics remain explicit
   assumptions. On an observed commit-write/fsync error, best-effort unlink the
   partial receipt; propagate the original error with cleanup-failure context if
   invalidation also fails. Such retained forensic bytes never authorize that
   known-failed attempt, even if a later structural-only reader accepts them.

Existing non-COMPLETE outcomes remain small exclusive receipts. Unexpected
method/storage errors propagate. This resolves the window at economic durability
and decision, without recursive clocks around the final metadata byte. It never
extends scientific computation past the fixed deadline.

## Preregistered verification and acceptance

Tests FIRST, collect actual RED for delayed economic write before implementation.
Cover delayed candidate serialization/write/fsync crossing upper endpoint =>
INCOMPLETE; exact upper endpoint refuses; durable candidate in-window then late
metadata-only write => COMPLETE with honest distinct times; no financial operation
following decision; corruption/digest/identity/timestamp refusal; file/directory
storage errors propagate and no authoritative completion; ordinary failed-commit
receipt cleanup makes readers refuse, while failed cleanup remains an explicitly
known-INCOMPLETE forensic case with no COMPLETE return; unchanged early/source/
account deadline failures. Hypothesis financial invariants remain required.

Retain four constructed FULL469-source64-label cases, with native New York daily
midnight timestamps05/04UTC and independent Fraction oracles derived from retained
canonical source files: flatFAIL exact-2/1001; dominant-selectedPASS; all-name
100-to101 positive tieFAIL exact799/100100 with zero EW/SPY excess; final SPY
source failure after468 names has no account/candidate. Do not optimize these
software examples or treat reruns after code corrections as market trials. Retain
any failed conformance artifact and disclose the correction. Preserve original
DQ IDs/actual times; distinguish synthetic clocks/prices and vendor daily labels
from modeled close metadata. Daily labels do not certify vendor close/fill truth.

Fresh nonimplementing research/data final reviews must approve actual code and full
retained artifact package. Foreground make check-all, safe fetch/rebase/immediate
push and exact master CI required. Alpha case improves only with later valid market
outcomes; this software cannot improve it. Next actual economic evaluation remains
ADR418 on February11,2027, then the independent-report-only442 window March18.

## Alternatives and reversal

A check before economic serialization (current444) cannot bound a delayed economic
write. A check after every final status fsync has no finite last write and makes
completion recursive. The finite durable candidate then small commit separates
scientific completion from metadata bookkeeping explicitly. Removing this patch
removes the stronger decision guarantee, never unfreezes or permits an attempt.
