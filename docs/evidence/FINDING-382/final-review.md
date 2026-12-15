# Independent final research review — FINDING-382

Decision: APPROVE the bounded production novelty/admission finding, with the attribution and limitations below. This is independent raw-Git and artifact reproduction, not approval of a new economic experiment or evidence of alpha.

## Method and reproduced result

Used a separately written Python script that enumerated the raw pool paths with `git ls-tree`, loaded each parent/publication object with `git show`, built complete UUID maps, and compared original JSON values. Did not invoke the root reconciliation or use its receipt as the computation input. The root receipt was then checked against the independently computed results. The script completed successfully; all local review processes are closed.

The actual parent of `839d7d9e2` is `d2cb5989e14c219d60b6f90d55db2d04e1a6264f`. Raw pool rows are 3,332 before and 3,333 after: 595 added UUIDs, 594 removed UUIDs, zero changed common UUIDs. No removed row is a graduate. There are 607 distinct symbols. Every added manifest names the exact parent checkout.

Independently summed all new trial `n_evaluated_configs`: 118,709. Independently calculated per-symbol lifetime maxima: total 9,254,521 before and 9,373,230 after, difference 118,709. Every one of the 595 added rows equals its symbol's parent maximum plus its own current evaluation count. Repeated evaluations and historical lower-bound qualifications remain; these are neither independent tests nor distinct hypotheses.

Loaded the ten saved shard JSON files independently, recomputed their individual SHA256 values and row counts against the receipt, required unique incoming UUIDs, and compared the entire UUID-to-original-record mapping with all added Git rows. Exact equality holds for all 595. A separate process validated every artifact row through `Experiment.model_validate`: all 595 pass. No search, strategy execution or price-panel construction was required.

Graduate counts are 297 to 298, while distinct retained `(symbol, strategy, canonical parameters)` counts are 44 to 44. The sole new graduate is `938ca433-050b-4afd-be8d-c5960602b6d5`, COO/williams_r with window 2, oversold -99 and overbought -1. It exactly matches 77 parent graduate configurations. The parent paper book contains that symbol/strategy key with status closed. Exact checkout `manage_portfolio` excludes both open and closed keys before promotion, so it supplies no new automatically promotable key. This concerns retained parent history, not the full ever-evaluated candidate set.

The experiment's `n_bars=9306` is TOTAL history, as independently confirmed in exact checkout `search.py` (`n_bars=len(frame)`). Exact `split_holdout` uses `max(int(0.2*N),252)`, giving 1,861 holdout bars and 7,445 search bars. The draft's initial search-label error was corrected before this approval. The new row has 194 current and 15,332 lifetime evaluations. Recomputing the existing best-of-607 annotation gives bar 1.3174108974422585, above stored holdout Sharpe 0.40339453216664606. All published graduate rows fail their corresponding 607-symbol bar; hence the best-per-symbol leaderboard also has zero survivors. This is a current annotation, not an invented promotion-time verdict.

Exact paper bytes agree across publication, with SHA256 `e1bde1931def08fb992e9ab91e285923b4faef9ba2c2cb7703754ef162a91d92`. Cross-sectional pool, fundamentals pool and equity-curve Git objects are unchanged too. No actual admission, account state, intended order, fill, holding or broker recovery follows.

## Runtime attribution and costs

The saved logs independently bind prepare and scientific checkouts to `d2cb5989e`, consolidation's 595 incoming/3,333 retained/298 graduate counts and the successful `d2cb598..839d7d9` publication. The saved log contains nine actual first-pass banners and final shard summaries; shard 5's saved stream stops after dependency setup even though its artifact is present. The saved metadata has top-level success but some stale nested step states. The finding correctly attributes the all-ten-first-pass recovery statement to the existing Dot/Claude receipt rather than claiming that this final review reproduced all ten runtime summaries. Artifact-to-added-record equality is independently complete. No root cause for preceding red nights is established.

Exact executed `search.py` instantiates `BacktestEngine()`, whose exact checkout default is 0.001. The engine charges `abs(position.diff())` (initial absolute position for the first observation) times that rate, with previous signal earning current return; holdout scoring invokes the same default engine. Same-name buy-and-hold uses raw close percentage changes without turnover charges. These are internal configuration costs, not full self-financing-account/execution/financing/borrow reconciliation. The finding computes no new gross/net return account or exposure/turnover/drawdown statistic.

## Interpretation and scope

The new production batch did not add a distinct retained graduate configuration or an unseen paper key and created no untouched return window. The negative production result does not improve the credible alpha case and is not a new economic negative result. Existing PIT input/role restrictions, frozen cohorts, costs, thresholds and future evaluation dates remain intact. No alternative strategy or study is selected from these outcomes.

Only this review document was written. No provider, network experiment, broker/credential access, workflow dispatch/retry, generated-data edit, source adoption, ADR-454 input, quarantined pilot or sealed interim economics was accessed. Permanent ADR-454 abstention remains in force. Full local publication gates and exact hosted CI remain the root worker's separate shipping obligation.
