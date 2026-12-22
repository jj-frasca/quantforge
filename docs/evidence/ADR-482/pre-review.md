# W51 session 22 independent capacity pre-review

Verdict: APPROVE WITH CONDITIONS, before implementation or new cells.

## Why this is useful

Dot's new 2026-12-19 checkpoint closes ADR-481's archive-identity issue and requests a generated end-to-end parser envelope. Its existing _rows-only receipt omits ZIP decode, complete sub/num parsing, SIC records and records retained across quarters. The proposed slice measures those concrete components together. It is distinct from the completed mutation study and contains no economic experiment or source qualification.

I reviewed the exact current fsds_filings.py: _rows materializes dictionaries, parse_fsds_quarter retains sub dictionaries while materializing numeric rows, constructs AnnualFiling records, and sic_records materializes submissions again. adr480_once._read_fsds retains decoded sub/num strings and accumulating filing/SIC lists. Thus quarter size and quarter count address different resource contributions.

## Fixed proposed geometry

Six fresh subprocess cells in canonical order: quarter count 1 then 4, each with 10,000, 50,000 and 100,000 num rows per quarter. Each invented filing has exactly four approved facts: gross profit, revenue, cost of revenue and total assets. One sub row and one SIC record per four num rows; every filing is an original 10-K with a valid annual or instant context, USD and standard US-GAAP taxonomy. Unique synthetic accession and CIK identities must avoid accidental dictionary collapse across and within quarters. No actual identifiers or financial values.

Each child runs current private-copy hash verification followed by _read_fsds, retaining both returned lists until measurement. ZIP creation streams valid rows. Record quarter and num/sub geometry, actual compressed and decoded byte lengths, exact expected/actual filing and SIC counts (q*n/4 each), executed code and fixture hashes, ordered archive/hash identities, wall time and process peak RSS. Confirm parsed fixture fields at tiny TDD geometry so counts cannot mask all values being absent. Compare only the six fixed generated geometries, not the real corpus.

## Required conditions before runs

1. Record the ADR before fixtures/implementation; final source/fixture/runner review precedes the six cells. Tests first for schema, count identities and receipt/runner states. The fixture/measurement scripts and generated inputs are pinned before any measured cell. No after-result geometry or acceptance changes.
2. Exclusive fixed root /tmp/qf-w51-s22-fsds-capacity. Canonical cell starts are durable before process launch. One invocation per cell, no retry/reroot/replacement or tuning after failure. A failed/interrupted resource-limited cell is retained honestly. Stop the suite after a failed cell and mark remaining cells NOT_STARTED rather than silently changing the run plan. No rate or envelope inference from partial completion.
3. Sixty seconds per child and 600 seconds absolute suite; monitored RSS threshold 1 GiB for the entire child, including imports and fixture work if done there. Poll only owned child PID at a fixed interval, terminate and reap it on exceedance, record timeout/memory termination separately from parser failure, and stop if final reported peak exceeds the cap even if polling missed the peak. A polled threshold is not a guaranteed instantaneous hard limit; describe it accurately.
4. Record baseline imported-process RSS/peak and final absolute peak, with operating-system units converted explicitly. Do not describe subtraction of two high-water marks as an exact allocation estimate. Keep list references alive through final memory measurement.
5. Acceptance means all six generated cells complete once, exact schema/count checks pass, and each fits the fixed budgets. It does not mean the actual 70-quarter, 5.64-GB corpus fits. No extrapolated PASS or invented source-size distribution, decoded size, record count or future worker qualification. These remain absent.
6. No real archive content or archive metadata is opened, no source acquisition or actual launcher is invoked, and no ranks, GP ratios, account, calibration or economic statistic is computed. Ordinary synthetic AnnualFiling values are allowed. Zero economic trials, selections or untouched market windows. ADR-480's proposed 180-month geometry and costs and all original frozen windows stay unexecuted. Source/method review, host/account/receipt designation and freeze remain outstanding; exposed-role abstention remains permanent.

## Interpretation

A fully passing result is a bounded generated resource envelope. A failure is a useful software capacity constraint for its exact geometry, never proof that the actual dataset is impossible or that a strategy lacks edge. The next economic comparison remains eligible-owner GP top quintile versus EW on the unchanged 180-month, after-cost protocol only after the independent input and operational prerequisites and accepted freeze.
