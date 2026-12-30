# Daily market refresh pilot

Review date 2026-12-30. The scheduled run maintains the existing catalog. The independent proposals below have no production reader.

## What still runs

The weekday 08:00 UTC trigger, manual universe option, ten round-robin shards, current-attempt artifact checks, retry policy and low-yield floor stay in place. The request time says nothing about the most recent completed trading session. Each symbol still gets fresh market data and the same fundamentals path. A retry may produce a genuinely separate observation with another experiment ID.

`shard_hunt.py` reads the prior pool and the shard's own records for the maximum lifetime trial count. `run_search` adds each evaluated configuration, including refinement. The final selection and validation rules are unchanged. With `DISCOVERY_REUSE_VALIDATION=1`, the search consumes the ordered in-sample Sharpe values and returns already computed by validation for that family. The series stay in memory for this search. No data is reused across dates, symbols, families or jobs. With N candidates this removes N of 2N in-sample backtests. The one finalist evaluation, walk-forward splits, purged folds, whole-search PBO, deflation and approval gates still run.

Switch the shard step's flag to `"0"` or remove it to restore the second pass. Reverting the pilot restores the old reporting and merge behavior too. No migration or history rewrite is needed. The extra pre-merge read of the retained pool costs time and memory. Measure that overhead separately from shard runtime before scaling.

## Decision report

Consolidation compares the retained snapshots immediately before and after **this consolidation attempt**. The UTC dates are creation dates. The report precedes publication, so check the actual pushed commit and its parent for a durable comparison, especially after a retry. Recompute with `scripts.consolidate_pool.refresh_delta(prior, current)` on two lists of ordinary validated experiments. The ignored replay count separately requires the incoming shard files.

* Count a finalist by normalized symbol, family and sorted numeric parameters. Count identical keys within this batch once. Compare the resulting set with the immediately preceding retained set. Older rejected settings may have aged out. Absence proves neither first-ever use nor a new economic mechanism.
* Report candidate configurations separately from finalist rows. Settings revisited plus settings absent equal distinct settings. Distinct settings plus repeated rows equal all finalist rows.
* Compare graduate settings and symbol/family pairs separately. A first graduate on a familiar pair may merely change parameters. Even a new pair requires paper-forward's existing admission checks. More input bars may reflect a backfill. Neither bar counts nor request dates establish independent forward evidence.
* Any duplicate ID already in the retained pool stops consolidation before writes, even across partitions or between identical rows. An exact incoming replay is ignored. A conflicting incoming ID fails before any partition is changed. A later experiment with the same settings remains eligible for the ordinary retention rules. All graduates persist without age expiry. Each symbol keeps its five newest nongraduates plus the maximum lifetime-count witness when needed.

## Independent review

Run `python -B -m pytest -q -p no:cacheprovider tests/unit/test_discovery_refresh.py` from `backend` with existing dependencies. The fixtures are entirely invented. Require equal serialized scientific fields on both paths, including tied optima and refinement. Only creation time and experiment UUID may differ. Verify full-catalog call counts, the same lifetime burden, both daily input calls, ID conflict refusal, replay stability and retention. Stop the pilot if any scientifically material field, symbol coverage, validation outcome or promotion eligibility changes.

Paper-forward independently reads all committed graduates and deduplicates open and closed symbol/family pairs. Its fresh-price, exposure and exit checks do not depend on a discovery completion trigger. Reducing refresh frequency would delay first-time admissions and change later selection penalties. This pilot changes no paper workflow, account writer, risk rule or X1 interface.

## Separate research queue

These proposals are untested. Check economic overlap with existing registrations before allocating compute. For either proposal, pre-register the point-in-time membership, source rights, first-public timestamps, split and restatement treatment, costs, exact comparison and rejection rules before evaluating outcomes. Retain existing validation, multiplicity and promotion requirements. Missing comparable filings mean no signal. Neither proposal enters the scheduled catalog or the paper book.

| ID | Proposed mechanism and signal | Prospective comparison |
| --- | --- | --- |
| AR-01 | Delayed customer collections may make sales less durable. For profitable nonfinancial issuers with positive sales growth, rank year-over-year change in quarterly days sales outstanding within industry. Use trade receivables divided by quarterly sales times days in the quarter. | After each filing, compare the lowest quartile with the same industry's positive-growth cohort over 63 sessions, equal weighted. |
| REP-01 | Actual retirement of shares may distinguish effective buybacks from dilution offsets. Among nonfinancial issuers reporting cash repurchases, rank the year-over-year decline in split-adjusted diluted weighted shares within industry. Require positive trailing free cash flow. | Compare the top quartile with industry peers also reporting repurchases but flat or rising share counts over 126 sessions, equal weighted. |

Both proposals start no earlier than the next regular session following the first verifiable public disclosure and a frozen decision. No retroactive entries or funded allocations are authorized.
