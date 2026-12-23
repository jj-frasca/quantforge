# FINDING-404 — The monthly launcher reads financial inputs before its runtime size check

2026-12-23 · Open for pre-freeze review · Synthetic control flow only

The proposed monthly GP/A test can spend its only attempt on input parsing
without reaching the size decision. This holds on master at `d5a9e8f86` and
on the reviewed draft of PR #140 at `e33791ab4`. Changing the estimator alone
leaves this order intact.

ADR-454 §6 says the calibration decides the branch before real data are read.
Master's proposed ADR-480 §1 inherits the calibration. The draft makes the
timing explicit in §2.12 even with one estimator. The draft already includes
a separate synthetic size check in `docs/evidence/ADR-480/fixed_b_size_check.json`.
That is advance evidence. The launcher does not use it to decide whether
parsing may begin. Its own decision comes later.

## Where the order changes the record

In both trees, `backend/app/research/cross_sectional/adr480_once.py` passes
the default evaluator from `launch` to `run_once`. After pin verification,
ADR-481 snapshot custody and the exclusive claim, `run_once` calls
`_read_fsds`, the membership and class readers, `read_steps` (monthly returns),
the family and acquisition readers, then `build_adr480_inputs`. Only successful
assembly reaches `adr480_runner.evaluate_adr480`. That function checks the
calendar, membership and length before calibration. The issue is financial
decoding after claim, distinct from copying and hashing opaque bytes.

| Injected condition | Master after claim | Draft after claim | Saved result on both |
|---|---|---|---|
| Readers and assembly succeed, every invoked size check refuses | Readers → assembly → calendar → HAC → bootstrap | Readers → assembly → calendar → reference → fixed-b | complete, `NOT_RUN_SIZE` |
| First filing reader raises ValueError | Filing reader only | Filing reader only | complete, `NOT_RUN_INPUT` |

In the second row the receipt contains no runtime size decision. In the
first row the financial reader calls have already happened by the time
size rejects. Neither path reached portfolio schedules. There is no evidence
here of outcome-dependent method selection, a failed empirical calibration,
a computed portfolio return or a spent **real** claim.

## Reproduction and limits

Independent research review approved the following comparison before the
four traces. For each revision, extract only `backend/app` with Git archive
and import it in a fresh interpreter. Call the unmodified `run_once` with
its default evaluator and a separate temporary output per case. Stub pin
verification, archive custody (empty context), calendar identity and all
financial readers. Record each call and require the on-disk state to be
`claimed` at each. Return empty filing and SIC lists, stub assembly with
two formation keys matching the mocked dates, and supply 180 expected
months. Stub calendar validation. Inject one sentinel cell
`{(0.0, "t5"): 0.07}` per size call, with a stub draft reference (lag 17,
critical value 1.84). In the second case raise at the first filing read.
Require the exact order and terminal receipts above and fail on any
`_schedules` call. All four traces passed. The sentinel solely forces
control flow. No draws, calibration rerun, market input or frozen root
was used.

Before freeze, the outside reviewer should specify which decision is
binding. For a runtime pre-read gate, derive the fixed 180 months from
the pinned calendar, retain custody and the exclusive claim, and require
a failing size check to write its terminal receipt with **zero financial
reader calls**. Pass the same successful decision into evaluation. If an
advance check is intended to bind instead, specify its provenance and
what happens on disagreement before opening inputs. No policy is adopted here.

The July 2011–June 2026 retrospective top fifth versus scorable equal
weight comparison at 10 bp per unit of one-way turnover remains unrun.
No new strategy selection, economic trial or untouched window. The 0.06
size limit, strict p < 0.05 and all three Sharpe conditions stand.
