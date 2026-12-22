# FINDING-391: Six generated full-parser capacity points, not real-corpus qualification

- **Date:** 2026-12-18 (W51 Codex session 22; operator checkpoint December 19 UTC)
- **Protocol:** ADR-482, independently reviewed before its single attempt.
- **Executed source:** fc18a0170 plus the exact pre-execution runner/protocol hashes in
  `docs/evidence/ADR-482/pre-execution-approval.md` and `evaluation/frozen.json`.
- **Disposition:** COMPLETE_GENERATED_ENVELOPE_ONLY. No economic result or alpha improvement.

## Question and fixed comparison

Dot's capacity checkpoint measured `_rows` materialisation alone. Does the complete current
private-copy/hash/readback → whole ZIP-member decode → annual filing parser → SIC parser path
complete within declared budgets while retaining earlier quarters' records? ADR-482 fixed one/four
quarters at 10k/50k/100k numeric rows per quarter before any measured cell. These are six deterministic
software geometries, not random draws or strategy candidates.

Each invented filing has four standard US-GAAP facts with fixed known values and one submission.
Accession and CIK identities are unique across quarters. ZIP timestamps and generation are deterministic;
all fixtures and code hashes were frozen before the first measured child. Fields/counts were tested
first at tiny geometry. Review held execution until driver-state controls and final total-deadline
checks passed; the original HOLD is retained alongside subsequent approval.

## Observed result

All six fresh child processes completed once in canonical order. Both returned lists have exactly the
expected count; all four financial fields and SIC values match the invented oracle, with no CIK
collapse. Every cell stayed
below the fixed 1 GiB RSS and 60-second child wall ceilings. The driver's 600-second total-deadline
checks did not fire. No total-elapsed scalar was persisted, so the sum of child times must not be
reported as measured whole-attempt time; it omits parent generation and other overhead.

| Quarters | NUM rows per quarter | Filing records and SIC records, each | Total decoded member bytes | Peak process RSS, MiB | Child wall, seconds |
|---|---:|---:|---:|---:|---:|
| 1 | 10,000 | 2,500 | 804,588 | 129.71 | 1.924 |
| 1 | 50,000 | 12,500 | 4,057,088 | 205.25 | 2.500 |
| 1 | 100,000 | 25,000 | 8,169,588 | 301.49 | 3.050 |
| 4 | 10,000 | 10,000 | 3,218,352 | 135.47 | 2.285 |
| 4 | 50,000 | 50,000 | 16,228,352 | 234.06 | 4.611 |
| 4 | 100,000 | 100,000 | 32,678,352 | 358.93 | 7.319 |

MiB means 2^20 bytes. Pre-parse imported-process peak was 112.77–113.30 MiB. The final RSS high-water
mark includes imports, copied snapshots, decoded strings, full parsing and accumulated lists. Fixture
generation was streamed by the parent before measurements. Subtracting high-water marks is not an
exact allocation estimate. The parent's 0.1-second samples are supplemental; acceptance also checks
the child's final `ru_maxrss`, normalised for OS units. Polling is not a hard OS memory sandbox.

At the same 100k rows per quarter, retaining four quarters reached a higher peak than retaining one.
That is the requested measured distinction between quarter-size and accumulation effects under this
law. It is not an isolated causal allocation measurement. Dot's component fixtures have different row
contents and lengths, so no numeric memory overhead is inferred by subtracting its `_rows` readings.

## Limits and next action

The largest generated decoded quarter is only 8,169,588 bytes; the largest total decoded input is
32,678,352 bytes. Repeated fixed fields and empty optional fields make these ZIPs highly compressible.
No real archive, ZIP-directory metadata, row/tag distribution or financial payload was opened. These
points are neither a worst-case bound nor a maximum supported size. Compressed size is never used to
predict real decoded memory. This does not qualify the 70-quarter corpus or its 5.64 GB staging copy,
its accumulated records, or the future execution worker's quota and descriptor budget.

The eligible owner/reviewer still needs real input geometry under an approved source boundary,
capacity matched to that geometry, a designated execution account/host and canonical receipt,
outside source/construction/estimand review and an accepted freeze. The next economic comparison
remains ADR-480's single 180-month July 2011–June 2026 GP top quintile versus equal-weight account,
10 bp one-way turnover and unchanged calibrated test/strict conditions, only after those prerequisites.
This exposed Codex role cannot adopt or run that successor. Original ADR-418/442/448 dates and roots stay.

## Accounting and retained evidence

Six capacity cells; zero economic experiments, strategy trials, selections or new untouched OOS windows.
Earlier trial counts remain. There is no account return, turnover, drawdown or benchmark statistic to
report from this software check. Alpha evidence did not improve; operational capacity evidence did.

Exact protocol, source/fixture pins, starts/completions, raw numerical receipts and independent reviews
are in `docs/evidence/ADR-482/`. Original generated archives and per-child outputs remain at
`/tmp/qf-w51-s22-fsds-capacity`. That attempt is closed and frozen: never rerun, resume, reroot, change
its ceilings or add a scale. Reproduction of software controls uses only the tiny TDD fixtures.
