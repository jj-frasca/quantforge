# FINDING-371: A prospective result needs durable economics before its final decision

Date: 2026-12-08. Decision: ADR-445. Status: reproduced evaluator defect corrected;
constructed conformance only, no new market evidence.

Pre-rebase preregistration and review receipts used Finding367. The peer published
a different Finding367 while this work was interrupted; this finding is renumbered
371 at recovery rebase. Original receipts and their historical labels are preserved.

The retained scorecard has 3330 experiments, 607 symbols and 9007936 represented
lifetime trials, with zero ADR018 survivors. Paper/XS bytes are unchanged from
the retained negative scorecard. The practical task is honest evaluation of the
already sealed quality/value portfolios, not another selected historical backtest.
A peer published the missing second-cohort evaluator during our design review;
we withdrew the unpublished duplicate and reviewed that implementation instead.

## Reproduced defect and fixed comparison

ADR444 checked time before assembling, serializing, writing and fsyncing its
COMPLETE economic result. A delayed economic write could finish at/after the
sole window's upper endpoint while returning COMPLETE. The actual collected
regression failed before implementation: expected INCOMPLETE, received COMPLETE.
The original peer source, exact test and RED receipt are retained.

Independently reviewed ADR445 fixed the contract before code: finish the full
UNCOMMITTED candidate's arithmetic, exact verdict, serialization/hash, exclusive
write, file fsync and directory sync before sampling the final decision clock.
An outside-window sample leaves an INCOMPLETE receipt with no economics. An
in-window sample permits only a small metadata commit afterward. The CLI returns
that receipt; read-only readers bind its START, candidate hash, protocol, cohort,
synthetic status and aware in-window decision before exposing the candidate.

Expanded tests also demonstrated that an INCOMPLETE/UNEVALUABLE receipt could
expose an added exact_net_returns field. A fixed metadata allowlist now refuses
those malformed receipts. Both collected failures and subsequent passing tests
are retained. This is the same publication-boundary contract, not another strategy.

## Frozen experiment and complete conformance

No market acquisition, new cohort, economic trial or effective-N reset occurred.
ADR442 remains 468 eligible / 94 selected, 64 scheduled DATE labels/63 intervals,
Dec 14,2026 entry through Mar 17,2027 exit, and March 18-only evaluation. The funded
account still starts with one unit, buys equal dollars once, pays 10bp on entry
and actual liquidation notional, and compares selected versus eligible EW, SPY
and cash using unchanged funded_hold and exact Fraction screening. Prior hunts,
414–418 attempts and441 specification selection remain disclosed. The 59 shared
selected names and shared calendar prohibit pooling or two-confirmation claims.
Original418 source/tests/protocol and both sealed artifacts remain unchanged.

The retained complete software examples each attempt all 469 required sources in
sealed order, with 64 constructed native New York daily-midnight labels. These
are 05 UTC before DST and 04 UTC after; they are not execution-close timestamps.
Original DQ UUIDs, actual check times, warnings and passing dataset evidence remain.
Independent Fraction oracles reread the canonical Decimal source files and
reconcile all 66 account marks, gross/net return, fees, turnover, drawdown and exact
contrasts. The package contains 7,520 files in a lossless archive.

| Constructed case | Exact selected net return | Strict result |
|---|---:|---|
| Flat prices | -2/1001 | FAIL; zero EW/SPY excess and negative cash excess |
| Deliberately dominant selected prices | 62737/100100 | PASS versus all three controls |
| All-name identical100 → 101 | 799/100100 | FAIL; exactly zero EW/SPY excess |
| Final SPY request fails after 468 names | not computed | UNEVALUABLE; no candidate/accounts |

Delayed-candidate tests now yield INCOMPLETE; timely durable candidates followed
by late metadata bookkeeping can COMPLETE without new finance. Full 469-source
instrumentation verifies all three accounts and the exact screen finish before
the final decision. File/directory fsync errors, missing/corrupt evidence, digest/
identity/time mismatches, and failed cleanup have explicit tests. Existing source
acquisition, pacing, defaults, account and exact-screen AST regions are unchanged.

## Interpretation and limits

**The alpha case did not improve.** The correction makes a future economic screen
more honest; the examples establish conditional software behavior only. PBO, DSR,
stability, walk-forward, holdout and graduation remain NOT MEASURED. Adjusted-price
units remain total-return proxies, not actual shares/fills or vendor truth. Daily
label/DST agreement does not prove the source's close matches a modeled execution
instant, particularly under the separate market-hours uncertainty in Finding366.

Structural readers cannot prove that a past fsync succeeded or that no writer
error occurred. Successful writer/storage operations remain explicit assumptions.
A known failed commit is permanently INCOMPLETE, even if failed invalidation leaves
valid-looking forensic JSON. Such bytes must never be recovered/promoted/retried.
The metadata observation is before its write, never proof of final fsync time or
a hard bound on blocked OS I/O. Only metadata may follow the scientific decision.

Evidence: `docs/evidence/ADR-445/` retains preregistration, independent reviews,
RED/GREEN receipts, full source/report/account archive, executed driver and hashes.
No actual registered root was created. The next actual economic experiment remains
the original ADR418 final screen on February 11,2027 UTC, followed by442 on March 18
under its own frozen policy. Their reports must remain separate and no result
may alter another sealed cohort or trigger an extra look.
