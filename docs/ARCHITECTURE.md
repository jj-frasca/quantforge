# QuantForge — Project Architecture Reference
> **This document is a human reference document, not a Claude Code prompt.**
> It lives at docs/ARCHITECTURE.md in the repository.
>
> How to actually use it:
> - Humans: read this to understand every decision made in this codebase
> - Claude Code sessions: start with a SHORT session playbook from .claude/playbooks/
>   The three-tier context system (CLAUDE.md + agents + cold memory) handles
>   everything Claude needs to know persistently between sessions.
>
> Sources: Anthropic official docs (code.claude.com), Vasilopoulos (2026) arXiv:2602.20478,
> Bailey et al. (2015) SSRN:2326253, López de Prado (2018) Advances in Financial ML.

---

## 0.5 Resolved Decisions (post-spec, 2026-05-27)

These resolve inconsistencies in the original spec and are authoritative. Where they
affect a section below, the section has been edited inline to match.

1. **Project location**: `~/claude-work/quantforge/` — standalone, its own git repo
   (default branch `master`). NOT inside `repos/` (that holds UMich coursework).
2. **Primary data source (Phase 2)**: yfinance. No API key, full OHLCV history,
   exercises the adapter pattern when Polygon is added as the second vendor in Phase 3.
   `POLYGON_API_KEY` is Phase 3+ optional (moved out of required Phase 1–2 env — see §10).
3. **CI vs live-data tests**: CI gates on deterministic synthetic fixtures ONLY.
   Live-data tests are marked `@pytest.mark.live` and excluded from the standard CI run.
   (Phase 2 exit criterion in §9 edited accordingly.)
4. **Workflow skills in Phase 1 (hybrid)**: Pre-create only `commit-writer` and
   `tdd-cycle` — they provide execution value beyond a template (draft commit body from
   the diff; run the RED→GREEN→coverage loop). Defer `adr-creator` (ADR-000-TEMPLATE.md
   is sufficient) and `validation-runner` (Phase 4 is months out — speculative now).
   Build the deferred two on demand when the pain recurs.
5. **Citations are load-bearing and verified**: Vasilopoulos (2026) arXiv:2602.20478,
   "Codified Context: Infrastructure for AI Agents in a Complex Codebase" (submitted
   24 Feb 2026; 283 sessions, 19 agents, 34 cold-memory docs; ">50% domain knowledge"
   from the paper body) is real. Path-scoped `.claude/rules/*.md` (YAML `paths:`
   frontmatter) is a native Claude Code feature — build as designed.
6. **vectorbt** — RESOLVED 2026-05-28: rejected. It fails to install on Python 3.12 here
   (numba → llvmlite 0.47.0 native build fails). The backtest engine uses plain vectorized
   pandas/numpy instead (ADR-007). The buy-and-hold oracle test uses an analytic closed-form
   baseline, not a vectorbt comparison.
7. **MVP milestone**: Phases 1–4 + a minimal frontend that renders a real
   `ValidationReport`. Do not build breadth inside a phase before advancing. First
   working ValidationReport is the milestone that matters.
8. **Storage access** — RESOLVED 2026-05-28 (ADR-009): **synchronous** stack on the psycopg
   (psycopg3) driver — SQLAlchemy 2.0 sync engine/sessions, FastAPI DB routes as sync `def`
   (threadpooled). Rationale: localhost DB + low concurrency + blocking yfinance mean async
   adds complexity for no real gain (async wins on *remote* I/O under *high* concurrency).
   This supersedes the "async" detail of ADR-002; psycopg3 keeps an async migration path open.
9. **Frontend = React 19** (Phase 5, 2026-05-28): the spec said React 18, but `npm create vite`
   and the current stable ecosystem are on **React 19** (with TS strict, Vite + Vitest, Tanstack
   Query 5, Zustand 5, Recharts 3, Zod 4). Component code is materially identical; using the
   current stable is the better engineering choice. Frontend tests run on Vitest + RTL + MSW;
   coverage gate ≥ 75%.

## 0.6 Implementation Status (as of 2026-06-30 — SUPERSEDED IN PART, see §0.6.1)

The §4 tree below is the **target** layout; not all of it is built yet. Authoritative reality:

**BUILT & tested (100% backend coverage; frontend ≥75%):**
- Data layer: PriceBar / FundamentalData / quality models; `DataSourceAdapter` ABC +
  `YFinanceAdapter` + `OHLCVNormalizer`; `DataQualityEngine` (6 active heuristic checks — see
  below); `DataIngestionPipeline` + in-memory `PriceBarRepository`; SQLAlchemy ORM models;
  **TimescaleDB sync repository (psycopg3) + Alembic migration** (hypertable + index),
  integration-tested via Docker (`make migrate`, `make test-integration`).
- Research: vectorized `BacktestEngine` + metrics + §8 oracle tests; **11 strategies** in
  the catalog (`STRATEGY_CATALOG` in `app/research/strategies/catalog.py`, ADR-010 is the
  single source of truth) grouped into Trend / Mean Reversion / Breakout / Combination —
  SMA, Momentum, Mean Reversion z-score, RSI Mean Reversion, Donchian Breakout, Bollinger
  Bands, MACD, Vol-Targeted SMA, Keltner Channel, Trend-Filtered Mean Reversion, Triple MA
  Alignment; `BenchmarkComparator`; `MonteCarloSimulator`; `ExperimentManifest`.
- Validation: `deflated_sharpe`, `pbo` (CSCV), `walk_forward`, `purged_cv`,
  `parameter_stability`, `regime_analysis`; `ValidationEngine` → `ValidationReport`.
- API: 7 endpoints — `GET /health`, `GET /api/v1/strategies` (catalog: each entry has
  category + label + description + citations + ParamSchema, ADR-010), `POST /api/v1/ingest`
  (runs `DataIngestionPipeline` behind DI), `POST /api/v1/validate` (**cache-aside** through
  the repo; auto-generated grids per catalog entry; returns plain-English `Interpretation`s
  per metric), `GET /api/v1/bars` (read-only projection of cached bars — float `ChartBar`
  for charting), `POST /api/v1/backtest` (single-config backtest, cache-aside; customizable
  `initial_capital` + `cost_rate`; returns equity + buy-and-hold + drawdown + rolling-Sharpe
  curves + daily-return distribution + **trade_markers** for the chart overlay + **nullable
  `benchmark_comparison`** (alpha/beta/IR/tracking-error vs SPY, ADR-013); discriminated
  `StrategyConfig` over every catalog entry), `POST /api/v1/monte-carlo` (ADR-014 Phase 0 —
  runs the strategy then GBM-simulates forward risk: P(terminal loss > X), P(max drawdown > X),
  terminal-return percentiles; deterministic under `seed`; wires the previously-dead
  `MonteCarloSimulator`).
  Frontend: **Data Explorer** (form → `/ingest` → `IngestResultView` + Recharts price chart
  from `/bars`), **Backtest Results** (catalog-driven per-strategy param form with inline
  hints → `/backtest` → metrics + four canonical charts: equity-with-buy-and-hold AND
  trade-marker triangles, underwater drawdown, rolling Sharpe, return-distribution
  histogram + a **benchmark-vs-SPY panel** (alpha/beta/IR, ADR-013) below the equity curve),
  **Validation Report** (symbol/strategy/range form → `/validate` → metrics +
  Interpretations panel + flags), **About** (live-rendered catalog grouped by category +
  validation methodology + ADR links — the project's own self-documenting page). Strategy
  dropdowns on the form pages are grouped by category via `<optgroup>`. 4-way primary nav
  (Data Explorer default); CI gates backend + frontend.

**DEFERRED / NOT YET BUILT (documented in the target tree but absent in code):**
- **Redis cache** — only a `redis_url` config field exists; no client/cache code. The
  cache-aside store today is TimescaleDB itself; Redis is for hot-path/intra-request memoization.
- **`experiment_store.py`** — not built; `ExperimentManifest` lives in `backtesting/manifest.py`.
- **Polygon adapter** — Phase 3+; only the `Source` enum value exists, so **vendor
  cross-validation** (check #8) cannot run. **Corporate-action detection** (check #3,
  ADR-113/114) needed no second vendor and is now implemented. Active `DataQualityEngine`
  checks: `insufficient_data` (error), `survivorship_risk` (info), `missing_bars`,
  `price_anomaly`, `stale_data`, `split_dividend_consistency`, `corporate_action`
  (warnings). Timezone (#7) is enforced at the PriceBar boundary (raises), not as a soft flag.
- **Frontend pages**: `validation-report`, `data-explorer`, and `backtest-results` are built;
  `strategy-config` is still an empty dir (Backtest Results already takes per-strategy params
  via its discriminated form — the separate page may be unnecessary).
- **`Portfolio`** is NOT a separate class — position/cost/equity math lives in `BacktestEngine`.
- Deferred skills (`adr-creator`, `validation-runner`) and the `database-migrations.md` rule
  are listed in §4 but intentionally not created yet.

Synthetic fixtures are a **single `tests/fixtures/synthetic/builders.py`** module (functions
like `clean_series`, `with_split`, `regime_shift_series`), not the per-file layout in §4/§8.

## 0.6.1 What changed since 2026-06-30 (read this before trusting §0.6)

§0.6 above is a **historical snapshot** and is now materially out of date — it predates the entire
autonomous-research half of the project. Read this section for current reality; ADRs are the
authority, and `docs/adr/` is complete.

**The autonomous research loop (the biggest change).** QuantForge now searches on its own, in the
cloud, for free:
- **`app/research/lab/`** — `run_search` (coarse-to-fine parameter search), `GraduationGate`
  (DSR / PBO / parameter stability / MinTRL / locked holdout / beat-buy-and-hold), `run_universe_hunt`
  across a symbol universe, the `Experiment` research pool, `hunt_and_promote`, and the managed
  paper book (`portfolio_manager`, ADR-019/020). **34 strategies** in `STRATEGY_CATALOG`, not 11.
- **`app/research/cross_sectional/`** (ADR-024/025) — a second, orthogonal dimension: rank the whole
  universe each period into dollar-neutral long/short legs, judged by the SAME gate. Includes
  forward-testing and a lifecycle book.
- **`app/research/fundamentals/` + `app/research/valuation/`** (ADR-022/023/029) — EDGAR-sourced
  quality (Piotroski F-score, Novy-Marx gross profitability), valuation scoring, a financial-distress
  screen, and a weekly sweep over ~10.4k SEC filers.
- **`.github/workflows/`** — the loop runs itself: `daily-discovery.yml` (10 sharded jobs over a
  610-name universe, weekdays), `cross-sectional-hunt.yml`, `paper-forward.yml`, `paper-broker.yml`
  (Alpaca **paper only**, ADR-021), `fundamental-sweep.yml`. Public repo =
  unlimited Actions minutes, so discovery is token-free (ADR-026).

**Data files under `data/` are generated state and part of the record** — `research_pool/` (per-symbol
partitions, ADR-032), `paper_portfolio.json`, `equity_curve.json`, `cross_sectional_pool.json`
(frozen; later hunts are pieces in `cross_sectional_pool/`, sealed by
`cross_sectional_pool.frozen.json`, ADR-473), `fundamentals_pool.json`. **The cloud workflows are
their single writer** (ADR-030); never add a second one.

**Operational invariants learned the hard way (2026-08-18):**
- yfinance rate-limits GitHub-runner IPs at the session bootstrap. Every cloud driver must use the
  shared `CLOUD` retry policy in `app/data/sources/retry.py`, and a shard whose yield collapses must
  **fail loudly** rather than report a green no-op (ADR-031).
- The research pool is partitioned per symbol because a single JSON file hit GitHub's 100 MB push
  limit (ADR-032). Retention lives in the store, so every writer is bounded.
- The honest headline is `scripts/pool_report.py`: as of 2026-08-18, **0 of 40 graduates clear the
  ADR-018 universe-deflation bar**. The paper book records that verdict per position (ADR-033) and
  the dashboard leads with it. Meta-labeling is declined until a primary graduate clears it (ADR-034).
- Every cross-sectional trial records its **rank IC** — the per-date Spearman correlation between the
  signal and next-period returns (ADR-035). A dollar-neutral Sharpe cannot distinguish a factor from
  two lucky names; the IC can. Diagnostic only: nothing gates, selects, or sizes on it.

**The gate's Type-I error is measured, not assumed (ADR-050 refresh landed 2026-08-20, run
32354284731).** `null-calibration.yml` runs the UNMODIFIED search over 200 symbols per null mode
with no edge by construction (ADR-036/037), and commits the answer to `data/null_calibration/`.
Under the production-parity ADR-046/047/048 procedure **with ADR-050's IQR dispersion**, and judged
at the hunt's own 5400-bar history rather than the old 3000 (ADR-051), measured Type-I error is
**0/200 on both nulls**, with max DSR **-0.415** (iid) and **-0.269** (bootstrap). The earlier 1.0%
/ max +0.92 result describes the pre-accounting, uncapped selector only. The repaired composite is
conservative on known-false series; power determines what that conservatism can actually detect.

**Longitudinal walk-forward and purged CV are evaluated as of 2026-08-19 — they used to be counts.** `ValidationReport`
carried `n_walk_forward_splits` / `n_purged_folds` and nothing was ever trained or scored on those
splits. Now `walk_forward_evaluate` (ADR-038) selects on each expanding train block and scores
the chosen config's continued return path on the forward block. These causal fixed-config
window scores include supplied internal turnover costs, but do not reconcile the entry or
switching trades of a self-financing account adopting successive configs (ADR-293 / FINDING-246).
Train-only selection is causal conditional on the supplied grid. Longitudinal
refinement chooses that grid using the whole search handle before resampling;
these scores do not evaluate nested adaptive candidate construction (ADR-391 / FINDING-332).
Their headline is an equal mean of window Sharpes, not Sharpe on stitched policy returns.
`purged_cv_evaluate` (ADR-039) scores purged folds with an embargo sized from the grid's longest
lookback instead of a fixed 2 bars; its selection deliberately sees later training observations.
Both remain diagnostics with explicit revisit triggers and no separate graduation threshold.
Nondefault `select_by="walk_forward"` can rank families by the WF statistic (ADR-069); default
observed selection is unchanged. Both are recorded per longitudinal `Trial` and summarized by
`scripts/pool_report.py` against the null. Their null distributions put
"indistinguishable from noise" at roughly **+1.0 annualized**, and purged CV sits above walk-forward
because its selection sees the future — read them side by side, never averaged. Details:
`.claude/context/validation-methodology.md` §3–§5.

**Cross-sectional family walk-forward is measured in new backend producers
(ADR-321 / FINDING-265).** Each allocated family's full return matrix is evaluated
with train-only config selection and a search-only equal-weight universe benchmark
on the same forward windows. Compact trial means persist with a common benchmark,
method and actual search/split geometry; historical absent evidence stays null.
The winning family is still selected on the whole search sample, so its diagnostic
does not measure train-only cross-family selection. Static fundamental maps remain
conditional snapshots, not historical point-in-time evidence. Continuation-window
means include internal config costs without reconciling account switching trades;
the benchmark has no extra turnover-cost model. Unmeasurable diagnostics now refuse
the search, while existing gate-bearing results remain on measurable controls.
ADR-322 publishes the exact persisted WF scores, paired benchmark, method and
geometry through the read-only API and existing panel. Missing scores read as
not measured; historical method-null scalars are explicitly unpaired.
Longitudinal null/power evidence supplies no panel calibration.

**Restricted cross-sectional purged evaluation is measured in new backend
producers (ADR-325 / FINDING-265).** Only the three audited direct-shift price
families on native Float64 panels and shipped parameter domains are supported.
Known stable factory identity and the actual allocated maximum net-return price
lag determine an honest family embargo. The unchanged evaluator uses the existing
return matrix and a family-specific benchmark on its actual retained test folds.
Frozen per-trial method/status/geometry and paired means bind the inherited score;
unsupported/no-fold branches carry no fabricated scores and leave primary candidate
eligibility unchanged. Original integral metadata and kept ordinals validate
without allocating arrays from persisted counts. Real measurement failures refuse;
no embargo is reduced to fit. This is intentionally noncausal fold reselection,
with existing internal costs and no account switching reconciliation or independent
calibration claim. F272's rolling numerical-history limit remains, static maps
are deferred, and source support does not prove independence or PIT availability.
ADR-327 publishes the exact stored per-trial PCV scalar and nested status,
method, geometry and family-specific paired means through the read-only API.
Public views enforce scalar binding, complete same-request outcomes and attributed
WF-bar agreement while full source reconstruction retains finalist/domain checks.
Historical absence stays absent or unpaired. ADR-328 preserves the evidence in
Zod and displays family-specific means/controls with native Fold evidence
disclosures and distinct unsupported/no-fold/historical states. Safe parsed
JavaScript integer counts use exact internal BigInt geometry; unsupported larger
integer geometry refuses without count-sized allocations. Client checks do not
recompute scientific scores or graduation. Unsupported-family measurement remains
open. Thresholds, selection, longitudinal v14 and frozen/generated evidence stay.

**Trailing-high panel PCV has a separately attributed runtime domain (ADR-348).**
ADR-347 installed versioned mixed-family readers first. New high-proximity
measurement now requires its stable factory, native Float64 panel, shipped
windows and matching per-config generation-time pandas3.0.6/Cython receipts.
Saved runtime metadata travels with the matrix; later globals cannot silently
relabel its engine. Other versions/engines remain explicitly unsupported, and
inconsistent/missing receipts raise. The reviewed rolling maximum selects local
operands; previous weights/current turnover give D=max(actual allocated W),
with no embargo shrinking. Its v2 evidence pairs actual retained folds; the three
shift families keep v1. No primary formula, engine option, threshold, v14,
generated file or frozen cohort changes. This does not certify other reducers,
Numba/future builds, independence, PIT or an executable switching policy.

**Alpha9 panel PCV has a separate captured-runtime recipe (ADR-349/350).**
Stable factory identity and v3 readers preceded restricted producer adoption.
Only native Float64 complete positive panels, shipped windows3/5/10 and matching
per-config generation-time pandas3.0.6/Cython receipts support measurement.
Runtime observations are consistent within each family; different matrices can
have different saved domains. Missing/inconsistent receipts raise, unaudited
domains remain unsupported, and later globals cannot relabel execution. The
difference/extrema chain plus previous weights gives D=max(actual W+1), unlike
high's W. Early -d trading, primary formulas and existing high/shift evidence stay.
Distinct v3/rule attribution and actual kept-fold benchmark pairing do not certify
independence, PIT, arbitrary builds, executable switching or panel calibration.
Other unsupported families and FINDING-272's rolling-sum/variance limits remain.
No thresholds, longitudinal-v14, generated files or frozen cohorts change.

**Those validation claims are now durable after construction (ADR-159).** The report, split/fold
records, flags, interpretations, and regime map are defensively copied into immutable JSON-shaped
containers. Every scalar is finite, split/fold summaries are bound to their nested evidence, and
present diagnostic counts agree with the report headline. The graduation gate and `/validate`
response reconstruct the report before use, so an unchecked in-process copy cannot change the
verdict or published evidence. No estimator, diagnostic, pass formula, or threshold changed.

**The deterministic gate verdict is one coherent claim (ADR-160).** `GateResult.passed` must equal
the conjunction of its six component verdicts, its reasons are immutable JSON-shaped evidence,
and its MinTRL/config/structured-holdout fields reject invalid or partial identity. Positive
infinity remains the intentional MinTRL requirement for a non-positive observed Sharpe. The
probability-DSR comparison reconstructs its enclosing artifacts before inference, so unchecked
gate copies fail closed. No component predicate, threshold, reason text, or MinTRL formula changed.

**Holdout split portions own separate numeric buffers and axes (ADR-304).**
Readonly pandas views still expose their full writable NumPy owner, allowing a
search slice to reach or alter held-out prices. Both splitters now materialize
independent copies through the shared existing dataset snapshot recipe, including
explicit axis copies. Dataset retention/copy-on-read semantics remain unchanged.
Logical values, geometry and scoring formulas stay; extra source-size allocations
are accepted. Direct constructors, arbitrary object/attrs graphs and hostile-code
sandboxing remain separate. No current catalog use or affected graduate/cohort is
established, and limited baseline matches are not universal bitwise equivalence
(FINDING-259).

**Categorical axis definitions own their numeric buffers too (ADR-306).**
Pandas deep copying retains categorical definition owners even when codes and
prices are independent. The shared snapshot recipe now copies category definitions
and every MultiIndex level through public APIs, preserving exact codes, names,
order, unused metadata and dtype. Ordinary datetime and other axis copying stays;
no category pruning, source validation, scoring, threshold or v14 change. Numeric
price buffers remain isolated, and no canonical production occurrence or affected
graduate/cohort is established. Bounded family checks do not certify arbitrary
extension internals or recursive Python objects (FINDING-261).

**Holdout floors are original counts and both portions are nonempty (ADR-305).**
Both splitters validate nonnegative nonboolean Integral floors after their existing
fraction/calendar guards and normalize them to Python int before arithmetic.
An unsigned maximum could otherwise wrap into full-source search and an empty
holdout. The original fraction/floor recipe and insufficient-search refusal remain,
followed by explicit nonempty-portion validation before copying/slicing. Zero floors
with nonempty fractional geometry remain valid. Default search callers already use
safe fixed floors; no production occurrence or affected graduate/cohort is
established. Scoring, thresholds, defaults and accounting-v14 stay (FINDING-260).

**Holdout chronology validates the whole source before splitting (ADR-302).**
Both public splitters require unique ascending original indexes, after fraction
validation and before positional slicing. Separate engine checks cannot detect
sorted halves in reversed time or shared timestamps across the cut. Normal
ResearchDataset protects vendor hunts; direct single-name DataFrame search could
complete the inverted case, while the cross-sectional full-panel kernel already
refused it. Original valid ordered slices, generic/naive compatibility, floors,
scoring, thresholds and v14 identity remain. No actual production occurrence or
false graduate is established (FINDING-257).

**Original holdout bundles are checked before gate predicates (ADR-301).**
The evaluator requires positive original integral history and finite nonboolean
real Sharpe, return and benchmark evidence, with original return greater than -1.
The complete bundle validates even when benchmark comparison is disabled; valid
configuration behavior and native comparisons stay unchanged. No field/schema,
threshold, hash, estimator or v14 identity changes. This prevents malformed scalar
acceptance (FINDING-255), without certifying source provenance or exact-real float
projection replay (separately governed by ADR-309 / FINDING-256).

**Cross-sectional holdout scoring refuses an insolvent scored period (ADR-315).**
Native returns at or below -1 refuse before benchmark preparation, products or
Sharpe; two negative gross factors cannot manufacture a positive terminal claim.
The raw kernel still reports leveraged losses, and out-of-slice warmup is unchanged.
Valid scoring arithmetic, thresholds and longitudinal v14 remain; this is no
liquidation policy or aggregate projection recovery. No affected production result
or false graduate is established (FINDING-266).

**Holdout predicates must survive their binary64 score projection (ADR-309).**
The evaluator preserves native comparisons and refuses either-direction
holdout/active-benchmark projection disagreement before issuing a verdict.
Coherent rounding remains valid; disabled benchmark, original return/count
contracts, thresholds and v14 stay. This checks evaluator-issued predicates
while source/config are available, not standalone result replay or provenance.

**Standalone MinBTL validates original Sharpe evidence (ADR-297).** After count
validation, the public primitive rejects nonfinite, boolean and non-real score
inputs before its nonpositive shortcut. Accepted operands retain original native
arithmetic; ADR-298 separately refuses invalid square/division evidence (FINDING-252).
Gate reports already supply finite Python floats; no estimator, threshold,
configuration hash, accounting-v14 or calibration procedure changes (FINDING-251).

**MinBTL refuses unmeasurable native arithmetic (ADR-298).** Positive-score
squares must have finite positive binary64 inspection; Integral squares must
also match exact Python-int arithmetic. Native division must yield a finite
nonnegative result. Caller NumPy policy/warnings and ordinary native operations
remain; unsupported Fraction/wider squares may conservatively refuse. No new
N=1 shortcut, numerical recovery, threshold, config hash, accounting-v14 or
historical calibration claim is introduced (FINDING-252).

**Available track-record history is finite original evidence (ADR-296).** The gate
requires a finite nonnegative nonboolean real duration after report/count validation,
retaining the original numeric comparison. Infinite available history cannot satisfy
MinTRL; its intentional infinite *requirement* for nonpositive Sharpe remains valid.
Zero history, estimator, thresholds, configuration hash and v14 accounting stay unchanged.
This guards direct input validity, not the provenance of elapsed years (FINDING-250).

**Trial and graduate leaves enforce their own evidence contracts (ADR-162).** Strategy parameters
are defensive immutable JSON mappings; statistics are finite and bounded where mathematically
required; and a graduate carries a passing gate, positive holdout length, wealth-preserving return,
and the same structured holdout evidence as that gate. Both search paths revalidate the concrete
trial subtype after whole-search repricing. This changes no statistic, selector, gate predicate,
threshold, candidate budget, or persisted JSON shape.

**Their revisit trigger has now fired, and the answer is no separation (ADR-051, 2026-08-20).**
The diagnostics were read only off gate passers while the null artifacts record the finalist of
every searched symbol — two different statistics — and ADR-046's repaired denominator then emptied
the gate-passer set entirely (603 experiments, **0 graduates**). `PoolReport` now summarizes both
windows. On the matched comparison (same search and gate fingerprints, both sides at 5400 bars) the
real universe's 603 finalists reach a median walk-forward OOS Sharpe of **+0.561** against
**+0.652** for the bootstrap null and **+0.414** for the iid-normal null; purged CV reads
**+0.597** against **+0.661** and **+0.475**. Mann-Whitney one-sided for real greater than null:
**p = 1.0000 versus bootstrap on both statistics, p < 0.0001 versus iid-normal on both.** Every
catalog strategy trades serial structure and the bootstrap null has none by construction while
preserving SPY's return shape exactly, so the search's advantage over the iid-normal null is
**distributional, not predictive**. This is not an argument about any threshold, and it is not
"the catalog cannot capture serial structure" — ADR-042 measured 42% detection on a planted
half-life-5 reversion. Four limitations are stated in ADR-051 §Measured.

**The gate's POWER is measured too, and it reframes "0 of 40" (refreshed 2026-08-20 at the hunt's
own history, runs 32355803804/32355806443).** A Type-I error alone cannot say whether "0 of 40
graduates clear the bar" is a fact about the strategies or about the bar. At production parity —
whole-search accounting, production refinement, the enforced candidate budget, ADR-050's dispersion
— and at 5400 bars, the gate detects a planted AR(1) edge **64% of the time at oracle Sharpe 3.9
(32/50 also clear the ADR-018 bar)**, 34% at oracle 3.97 in the reverting direction, 22%/14% at
oracle ≈ 2.6, and 0% at oracle ≈ 1.3 — which is what ADR-043's frontier predicts. **The intermediate
"0/50 in every cell" result was an artifact of measuring on 3000 bars** (ADR-051); it is superseded
and must not be requoted. The remaining zero is band reversion: 0% at every half-life at oracle
≈ 2.6, with DSR passing 0/50, while capture is 20.7–37.2% against 55.1% for AR(1) at the same
oracle. That is a capture gap — a statement about what the catalog can express, not about the
statistics — and it is the first calibrated result that points at a concrete strategy-design action
rather than at the gate. FINDING-005/ADR-049's per-component pass counts are what make it
attributable: DSR passes 0/50 in every band cell and 39/50 for AR(1) at the same oracle, so the
rejection is priced selection acting on a smaller captured Sharpe, not a different component
failing. FINDING-006 (dispersion contaminated by the planted signal) and its ADR-050 IQR repair are
included in every number quoted here. **ADR-053 commits both sweeps to `data/power_calibration/`
and serves them at `GET /api/v1/power-calibration`,** so this curve no longer survives only as
transcribed prose — which is how the superseded zero propagated.

**ADR-055 corrected the denominator those capture numbers are taken against.** The oracle was scored
cost-free while every catalog finalist pays 10bp on turnover, and the oracle is a *sign* strategy
turning over up to 1.19 per bar. Charged the same cost, two readings change. The zero-power cells at
|φ| = 0.10 have a net oracle of **+0.02 / −0.09** against a Sharpe standard error of ≈0.22 — they
are near zero for this fixed sign reference; they do not prove absence of tradeable edge
(FINDING-155). And at net accounting the
catalog's in-sample finalist *beats* a cost-paying oracle on AR(1) (net capture **104–126%**, the
illustrating a selected in-sample ratio rather than a fraction of an optimal edge achieved)
while reaching only **29–45% on band reversion at half-lives 1–5**. The band gap therefore survives
both corrections and gets sharper: those fast band cells have a HIGHER net oracle (+1.70) than the
AR(1) cell detected 22% of the time (+1.15), and capture rises monotonically with the horizon
(31% → 58%). A capture ratio is refused outright when the net oracle sits inside its own standard
error, so a denominator within its stated uncertainty refusal reports no fraction rather than a ratio against noise.

**ADR-308 adds an explicit conditional-mean AR reference opt-in.** Cells and
sweeps retain method/drift identity through collection, capture comparison,
reports, API and UI. Legacy defaults preserve their arithmetic and identify new
ordinary AR results as legacy; historical missing metadata stays unknown.
Conditional mode requires explicit known-law drift and stationary phi, then uses
the unchanged ADR-223 helper for gross/net scores. Incompatible reference
identities refuse capture deltas rather than attributing denominator changes to
a catalog. Detection-only joint-count semantics and gate/search identities stay
unchanged. This is supported wiring, not a new power measurement, cost-aware
optimum or sample maximum; historical artifacts and frozen cohorts remain intact.

**ADR-056/057/058 resolved what that gap actually is, and it is not what the wording above implied.**
ADR-056 added `two_timescale_reversion` — a strategy whose entire design is to estimate the level and
the deviation on independent timescales — and re-dispatched all three calibrations. Type-I error
stayed 0/200 on both nulls; net capture moved ≤ +0.7pp in every band cell; detection stayed 0/50.
ADR-057 then made the reading attributable by recording which strategy won each searched symbol, and
the answer is decisive: at half-life 1 the max-DSR search selects a **Trend** strategy 68% of the
time, and the share of *Mean Reversion* finalists (18% / 44% / 64% / 94% / 94% / 82% across
half-lives 1–20) tracks net capture (32% / 30% / 31% / 45% / 56% / 58%) almost exactly. The AR(1)
control recognizes perfectly. **The historical fast-half-life gap includes a recognition pattern:**
the tested reverting strategies were selected less often at half-life 1 (18%) than Trend
strategies (68%). This does not establish
that another strategy could not help (FINDING-159/164).
ADR-059 then split capture by the kind of strategy that earned it, and the fast cells change
meaning: at half-life 1 the headline 32% is carried by **Trend at 31%** (fitting the random-walk
level, 83% of return variance there) while everything aimed at the planted reversion keeps **22%**.
From half-life 3 the matched row is the headline. The 22% is a selected in-sample ratio to the
historical latent reference, not a fraction of all recoverable edge.
**ADR-061 introduced a separate historical filtered reference.** The band reference uses the
process's latent deviation, while only the level-plus-deviation sum is observed. The specified
Kalman recursion with true source parameters records net reference scores
−0.08 / +0.22 / +0.51 / +0.95 / +0.93 / +0.70 at half-lives 1 / 2 / 3 / 5 / 10 / 20,
while the historical latent-reference comparison quoted +1.70 to +2.21. Selected in-sample capture
against that filtered reference is **103–105% at half-lives 5–20**, 130% at 3, and refused at 1.
These ratios compare specified strategies; they do not show that all recoverable edge was captured.
The historical 0/50 detections remain pipeline observations. Comparing the largest recorded filtered
net reference, 0.95, with ADR-043's approximately 2.1 frontier contextualizes that reference;
it does not prove another causal, cost-aware strategy cannot graduate. The measured Kalman-versus-naive-EWM
residual correlations and tested selection-rule comparisons remain diagnostics for those methods,
without ruling out another estimator, position rule or selection method. FINDING-159 remains Open:
these measurements do not certify filter initialization or correct the conditional-log-mean/simple-return mismatch.
ADR-058 removed the probe strategy for failing its own pre-stated criterion (restoring
`search_config_version 3f36fda2…`, so the committed calibration artifacts apply unchanged) and
points the next unit at the selection step, judged against the finalist category mix.

**ADR-060 answers that on real data, and the answer is the same one.** The pool report now groups
every experiment's trials by catalog category and reports the winning category's median lead over
the runner-up against Lo (2002)'s Sharpe standard error. Over 3,255 pooled experiments: Trend
+0.569 (wins 53%), Breakout +0.495 (10%), Mean Reversion +0.469 (33%), Combination +0.316 (3%), and
the **median lead is +0.074 against an SE of 0.215 — inside one standard error**. The *kind* of
strategy the search selects has a small recorded lead over the kind it rejected on real symbols.
That observation motivated the historical **holdout length** investigation; neither this lead/SE
comparison nor ADR-061's reference scores prove that alternative selection methods cannot help.

**The first measured selection-rule alternative did not replace the default (ADR-069/070), and its
artifact extraction is repaired by ADR-071.** Ranking families by walk-forward OOS Sharpe moved
AR(1) detections only 63/200 → 66/200 across the four cells with recoverable edge and decreased one
cell, failing the pre-stated criterion; production therefore still selects by observed Sharpe.
FINDING-010 later showed that calibration correctly gated the walk-forward-selected family but
reported max-DSR finalist diagnostics and attribution. ADR-071 routes every finalist-level field
through the requested rule. Detection and Type-I counts from ADR-070 remain valid; its non-default
diagnostic observation requires a corrected rerun before reuse. No generated artifact changed.
ADR-079 closes the corresponding persisted-real-side gap: new experiments store the exact selected
trial index (a family name is ambiguous after refinement), and pool reporting uses that checked
identity for every finalist-level statistic. Legacy rows remain max-DSR rather than receiving an
invented selection identity.

FINDING-007 is **resolved** (ADR-054): the paper's probability-form DSR is implemented, every
user-facing claim now calls the stored value a selection-adjusted Sharpe *margin*, and every new
trial records both. What remains is the threshold question — whether the gate should switch to the
probability — which needs a fresh Type-I error and power curve for the new statistic and its own
ADR. `PoolReport.statistic_agreement` measures the two statistics' disagreement so that case can be
made with numbers. ADR-096 preserves the selected finalist's probability for every null symbol;
ADR-101 preserves the same selected-finalist statistic for every planted-edge power symbol. Future
ordinary calibration runs can therefore support matched Type-I and power curves without changing
the gate. **ADR-102 closes the joint-verdict gap before those values are read:** a probability alone
cannot reconstruct a conjunction with PBO, stability, MinTRL, holdout, and beat-buy-and-hold, and
aggregate component counts cannot identify the intersection. Future null and power artifacts now
carry one symbol-addressed record containing the probability, complete incumbent gate result, and
structured locked-holdout Sharpe/length. The candidate is pre-registered as strictly `P > 0.95`;
a switch requires zero composite false graduates on both null modes, no loss in either strong AR(1)
direction, and a one-sided paired McNemar improvement across those two cells. Passing only
authorizes a later gate-change ADR and recalibration. Historical artifacts remain explicitly
unmeasured through empty/nullable additive fields, and no calibration was dispatched for this
capture change. `compare_probability_dsr_gate` makes the pre-registration executable: it refuses
the wrong null modes, identity/history drift, incomplete legacy records, undersized samples, and a
missing strong-edge direction before computing the fixed per-cell counts and exact paired test.
ADR-103 also binds every deserialized power cell and embedded gate verdict back to its advertised
sweep/calibration identity and rejects duplicate strong-edge cells; producer call history is not a
trust boundary for persisted evidence.

**The detectable-edge frontier (ADR-043/292) describes a conditional single-bar model.** `app/research/lab/frontier.py`
solves `SR_true = bar(N, T) + z_p · SE(SR_true)` with Lo (2002)'s standard error — which at SR = 0
is exactly the `sqrt(1/T)` the ADR-018 bar already uses. ADR-292 certifies the open unique inverse
domain `abs(z_p) < sqrt(504*T)` with stable normal tails and signed root algebra, refusing
unsupported or unrepresentable requests instead of reporting a finite iteration result.
At the stated design (607 symbols, 4.3y holdout), this conditional iid-normal asymptotic
single-bar model requires a **true annualized Sharpe of 2.13** for 80% clearance probability.
It does not certify composite pipeline power; gaps from measured power cannot isolate
catalog capture from other model and pipeline differences. Shared standard-error, bar,
reference scoring and accounting remain unchanged. ADR-045 now
records the max-DSR finalist's in-sample Sharpe for every searched power-calibration symbol and
reports median finalist / median oracle as a **selected in-sample ratio** (FINDING-164). Measured
gross capture is 0.21–0.25 at 1–3 bar reversion half-lives and 0.37 at 5 bars (0.32/0.31/0.45 net of
ADR-055's cost correction); the 2-bar configs are searched but do not win, so the fast-reversion
weakness is estimation, not a missing short window.
The design lever this exposes: the bar moves as `sqrt(2 ln N)` in hypotheses but `1/sqrt(T)` in
holdout length, so **halving the universe buys ~4% while doubling the holdout buys ~29%** — history
is the stronger lever by an order of magnitude. `scripts/pool_report.py` and the dashboard print
the frontier beside the deflation headline; none of it licenses moving a threshold (charter §4).
**ADR-063 spends that lever.** The search window was a `datetime(2005, 1, 1)` literal copied into
nine drivers — `T` was a constant, not a property of the data. `app/research/lab/history.py` now
defines it once: `SEARCH_HISTORY_START` = 1990-01-01 for the single-name hunt and the calibrations
that must mirror it, `RECENT_HISTORY_START` = 2005-01-01 for the paper book and everything else that
only needs a recent tail, and `CALIBRATION_N_BARS` = 7,400 so the null cannot silently be judged on a
different length than the hunt (ADR-051). Median searched history 5,448 → 7,444 bars, holdout 4.3y →
5.9y, required true Sharpe **2.13 → 1.82**. Nothing in `GateConfig` moves and `gate_config_version`
is unchanged — the bar is recomputed from `(N, T)` per symbol on every run, and it rises again the
moment the universe grows.

**ADR-064 is the repair ADR-063 forced.** The real-vs-null comparison required the pool's *median*
history to equal the null artifact's exactly — a median that grows a bar per trading day never does,
so the report had been printing `NOT COMPARABLE -- history 5444 bars vs 5400` on all four rows while
2,427 of 3,028 experiments sat within 10% of the null. `compare_with_null` now summarizes the real
side over the experiments whose `n_bars` is within `HISTORY_TOLERANCE` of that artifact's, reports
`matched_n` beside every median, refuses below `MIN_MATCHED = 30`, and applies the search-family
test to the same subset. **The first formally valid comparison this project has produced says the
pool does not separate from either null**: matched walk-forward **+0.542** against a bootstrap
median +0.652 (p95 +0.983), purged-CV **+0.584** against +0.661 (p95 +1.003). It is the deflation
headline's conclusion reached by an independent route, and it is now a measurement rather than an
absence of one. Those figures are against the 5,400-bar nulls, which ADR-063's
re-dispatch briefly overwrote — **ADR-065 removed that failure mode**: an artifact is named for the
history it measured (`bootstrap_spy_5400.json` / `_7400.json`), both lengths coexist, and the pool
in transition is read against each cohort separately instead of being refused.

**ADR-068 attributes the level of that statistic, and the answer is drift.** The walk-forward OOS
Sharpe is denominated in the drift of the series it was computed on: each null's finalist median
equals its own generator's buy-and-hold Sharpe to within ±0.03 (iid-normal 0.397 → +0.414;
bootstrap:SPY 0.650 → +0.652), and the matched pool's 0.546 → +0.542. **ADR-064's −0.11 gap is the
gap between SPY's 33-year drift and the median pool symbol's**, not a difference between two
searches. `walk_forward_evaluate` now scores buy-and-hold across the SAME test blocks
(`mean_oos_hold_sharpe`), `Experiment.walk_forward_hold_sharpe` and
`NullCalibration.walk_forward_hold_sharpes` persist it, and `compare_with_null` emits a
`walk-forward excess` row beside each raw row — the raw row stays, because a published verdict is
not restated on a new statistic in place. **Measured pairwise on both nulls** (run 33287465013, 200
symbols per mode at 7,400 bars): median per-symbol excess **−0.006** (bootstrap) and **+0.000**
(iid), the finalist beats holding only 18.5% / 36.0% of the time, and `corr(OOS, hold) = 0.884` on
the bootstrap null. The excess is also a tighter instrument — bootstrap p95 falls from +0.968 raw to
**+0.096** — so the drift-controlled comparison is roughly an order of magnitude more sensitive than
the raw one. The verdict does not move; what moves is what the number means.

**ADR-072: the real side measured on 2026-08-31, and it is negative.** 77 experiments (66 symbols,
7,345 bars) now carry the paired benchmark and match the 7,400-bar nulls: median excess **−0.125**,
negative in **75.3%**, against −0.006 / +0.000 on the nulls. **What the search adds out-of-sample
over holding the same series across the same windows is less on real symbols than on data with no
edge by construction.** ADR-072 made the band two-sided for that row only — `null_p5` and
`real_below_null_p5`, the latter False *by construction* on the raw rows, whose lower tail is a
drift difference rather than a result — so the report can express a real median under the null
instead of printing the same sentence it would for one just above. The verdict is unchanged:
−0.125 sits inside both nulls' p5 (−0.233 / −0.251).

**ADR-075 fixed the comparison and the answer flipped.** That band is over INDIVIDUAL null draws —
it answers "could one symbol look like this", and one easily could. The row is asked whether the
pool's CENTRE differs from the null's, which needs an interval on the difference of medians with the
real side **clustered by symbol** (77 excesses from 66 symbols are not independent draws). Measured:
**−0.119 [−0.215, −0.061]** vs `bootstrap:SPY` and **−0.125 [−0.218, −0.063]** vs `iid_normal` over
66 clusters — **both exclude zero**. The project's central claim is therefore no longer "the search
does not separate from a no-edge surrogate" but **"it separates in the wrong direction"**: it
subtracts ~0.12 Sharpe more on real symbols than on data built to contain nothing. Reported BESIDE
the single-draw verdict, never in place of it (ADR-068's rule). Three qualifications are printed
with it and must never be dropped: the interval is a **lower bound on its own width** because the
symbols share one calendar window — FINDING-012 says the repair needs **independent correlated-panel
null replicates** (one correlated panel followed by symbol-level resampling repeats the independence
error). **ADR-081 now pre-registers, without running, an equal-symbol statistic, joint iid
resampling of complete calendar vectors, 400 independent whole-panel replicates, and a separate
manual workflow sharded only by complete panel index.** The single-draw verdict is unchanged; and
ADR-075 discloses that the point estimate was known before the scheme was fixed, so the
pre-registration covers the procedure, not the answer. Its first local implementation slice freezes
cohort and complete-panel artifact identity, derives seeds from global indices, and rejects partial
or mixed consolidation. Direct final-artifact construction cannot bypass those checks, and persisted
statistics reject NaN/infinity. The local generator now applies one deterministic iid sequence of
complete calendar-row indices to every symbol and reconstructs close returns plus same-row OHLCV
geometry from a validated aligned source panel. Pure inference reports inclusive tail counts, a
plus-one two-sided Monte Carlo p-value, and two 97.5% Clopper-Pearson intervals with at least 95%
simultaneous coverage (ADR-082); partial secondary diagnostics remain unmeasured. Source preparation
now freezes the explicit ordered cohort, exact most-recent complete-case UTC calendar, and a
canonical digest over ordered timestamps and OHLCV values before generation. Cohort
selection now matches exact search/gate identity and the history band, resolves the persisted
finalist, and collapses repeats to one median excess per canonically ordered symbol. ADR-084 also
requires every admitted experiment to state at least the exact target history before aggregation;
the former symmetric lower tolerance selected 50 symbols that could not supply the 7,400-row panel
and made preparation predictably fail. **ADR-085 prevents those pool medians from becoming the
observed test statistic:** after freezing the common source, preparation applies the same production
search once to each observed 7,400-row column that every null panel receives, then binds those
source-matched excesses into the cohort. The pool determines eligibility only. The fetch
boundary calls an injected provider once per frozen symbol in canonical order and aborts with every
provider failure before preparation; **this sentence originally flagged the network-adapter/end-date
wiring as pending, which ADR-085's production preparation command (described two sentences below,
and confirmed still current by session #95, 2026-09-22) closed — that clause was stale prose left
over from an earlier draft of this paragraph, not a live gap.** The binding
boundary now refuses ordered-symbol or target-history drift between
that selection and the prepared panel, then freezes their exact values/digest with the two version
identities, base seed, fixed 400 replicates, and the selected effective-symbol floor. Search
execution now has one local complete-panel unit: it jointly generates the frozen cohort, calls an
injected search once per symbol, rejects returned symbol/history/search/gate identity drift, retains
per-symbol failures, and emits equal-symbol primary/secondary panel statistics. Its production
adapter recomputes and checks the frozen search/gate fingerprints before returning a direct
`run_search` wrapper; tests alone inject a stand-in. Prepared sources now cross the future job
boundary through an exclusive-create, pickle-free compressed archive containing ordered symbols,
explicit UTC nanoseconds, dense float64 OHLCV values, and the stored canonical digest. Loading
requires the exact schema and recomputes that digest from reconstructed frames, so corrupted or
substituted source bytes fail before generation. A local batch boundary loads only that archive,
requires explicit unique in-range global panel indices, executes complete panels in canonical order,
and exclusively creates one validated scratch shard; malformed seeds, identities, error accounting,
or symbol floors fail again when the shard is loaded. A separate immutable JSON manifest preserves
the complete cohort identity across preparation and batch jobs through an exclusive writer and a
validating reader. A local production-batch driver loads that manifest together with the exact
source archive, verifies their shared identity, then builds the fingerprint-checked production
search and executes only explicit whole-panel indices. The manifest also freezes the 40-character
workflow-dispatch git revision, and every batch rejects a different declared revision before search,
so a later rebase of the generated commit cannot obscure the code that ran (ADR-083). A sole-writer
consolidation CLI revalidates
all scratch shards, requires the complete frozen panel-index set, prints the fixed ADR-081/082
inference, and optionally writes the final artifact. The production preparation command requires
one explicit UTC cutoff, uses `YFinanceAdapter(retry=CLOUD)` for the whole frozen cohort, drops the
cutoff date's still-forming bar, derives the current search/gate identity, and exclusively writes
only the source archive and cohort manifest to scratch paths; repository `data/` paths are refused
before any fetch. The batch command accepts exactly one explicit unique index set or half-open
global-index range, refuses existing and repository-`data/` outputs before production execution,
and exclusively creates one scratch shard through the checked driver. A dispatch-only workflow
freezes one input pair, covers the exact 400-index set with 100 disjoint four-panel batches, and
permits only successful full consolidation to commit the generated result. It has not been
dispatched; measurement remains pending. ADR-086 bounds each batch at 156 serial symbol searches
and gives ADR-085's observed-panel preparation 120 minutes; topology changes no panel seed,
statistic, or inference input. ADR-087 closes the rerun ambiguity before dispatch: failures before
consolidation require a full-job rerun, while a failed push after the 30-day final artifact exists
uses a mutually exclusive publish-only workflow mode that validates and commits those exact bytes
without another search or inference look. ADR-088 additionally binds recovery to GitHub's
authoritative source-run record: repository, run ID, workflow path, manual event, completed state,
and executed head SHA must match before the generated destination is touched. ADR-089 makes the
producing run attempt explicit in the final artifact name, recovery inputs, and attempt-addressed
metadata check; same-named artifacts from later reruns cannot silently replace the requested bytes.
ADR-090 attempt-qualifies the frozen-input pair and every scratch shard as well, so a full rerun's
consolidation cannot select or merge intermediate artifacts from an earlier attempt.
ADR-091 also stores the positive producing run ID and attempt inside the frozen cohort inherited by
every shard and the committed calibration. The durable generated record therefore retains its
one-look execution identity after Actions artifacts expire, and recovery requires exact agreement
among the payload, request, and authoritative run metadata.
ADR-092 requires every null replicate to search the complete frozen symbol cohort, matching the
observed panel's fail-closed statistic. The 30-symbol reporting floor can no longer turn a search
failure into a data-dependent partial-panel median.
ADR-097 makes the persisted per-panel identity executable rather than descriptive: execution,
scratch-shard loading, and final calibration validation all require the same SHA-256 derived from
the complete frozen cohort and global panel index.
ADR-098 makes final inference a validation boundary of its own: the complete calibration is
reconstructed and revalidated before either diagnostic is computed, preventing an unvalidated
in-process model copy from producing a partial or identity-drifted tail result.
ADR-099 enforces ADR-087's one-look stage rule before compute: normal-mode workflow execution
refuses to start once current master contains the fixed generated measurement, so a post-publication
rerun cannot expose a second inference before eventually losing a push race.
ADR-100 makes the remaining publish-only path idempotent. Recovery checks out current master after
validating the exact source run, refuses to replace a different durable measurement, treats an
identical destination as a byte-preserving no-op, and skips the generated commit when nothing
changed. Git conflict behavior is no longer the publication invariant.

**Refreshed 2026-08-31 (session #18) as the 7,400-bar cohort grew, and the effect held.** The
standing watch item on this row was what it would do as the re-searched cohort matured. It has more
than doubled — **n = 166 excesses over 89 symbol clusters**, up from 77 over 66 — and the answer is
stable while the interval TIGHTENS: real median **−0.127** (was −0.125), difference of medians
**−0.122 [−0.191, −0.067]** vs `bootstrap:SPY` (was −0.119 [−0.215, −0.061]) and **−0.127
[−0.194, −0.068]** vs `iid_normal` (was −0.125 [−0.218, −0.063]). Both still exclude zero, and the
bootstrap interval's width fell from 0.154 to 0.124. A point estimate that does not move while its
sample doubles is the behaviour of an effect, not of a fluctuation — contrast ADR-076's look 1,
where −0.074 at n=45 collapsed to −0.008 at n=200.

**But this row is a REPORT LINE, not a test, and the distinction is load-bearing.** It is recomputed
every time `pool_report.py` runs, against a pool that grows daily, so it is read an unbounded number
of times with no spending rule. Its band is therefore **descriptive**. Any *decision* taken on it —
changing a threshold, declaring the direction settled, acting on the sign — needs its own ADR with a
pre-stated criterion, an estimator, and a boundary, exactly as ADR-076 did for the window question.
Quoting the refreshed numbers is fine; treating them as a test that fired is not. ADR-075's three
qualifications above still apply in full, the width is still a lower bound, and the single-draw
verdict is still `does not separate`.

**ADR-074: ADR-063's second clause was unanswerable as phrased, and is now read paired within
symbol.** A holdout Sharpe lives on a graduate and the live family has produced one in 3,029
experiments, so "the pool's median holdout Sharpe must not fall" has no sample. `compare_search_windows`
differences each symbol's finalist across the 6,000-bar window split instead — the cross-symbol form
was measured and rejected, since `n_bars` tracks listing age under one family and the two cohorts
share zero symbols. On 368 symbols the OOS delta is **−0.038 [−0.060, −0.009]** against an in-sample
delta of +0.012 [−0.005, +0.034], and the finalist strategy changes on **257 of 368**. That is a
surrogate — both sides carry their own window's drift — so ADR-074 pre-stated a criterion and
`scripts/window_experiment.py` re-searched 45 symbols at `PRE_ADR063_SEARCH_START`: the
drift-controlled delta is **−0.074 [−0.157, +0.030]**, the interval includes zero, the criterion does
not fire and the window stays. Served at `GET /api/v1/window-comparison`. (That live row now reads
**−0.034 [−0.054, −0.005] over 422 symbols**, the finalist changing on 296 of them, as the pool has
grown — the same surrogate, moving barely at all. **ADR-076 is the answer to it, and ADR-076 is
frozen at its own 200 symbols**: do not re-derive the controlled number from the grown pool, which
would be a third look on a closed sequence. ADR-077's separate endpoint exists for exactly that
reason.)

**ADR-076 spent the second look, and the window change's OOS penalty turns out to be drift.**
ADR-074's n = 45 was under-powered *by choice* — the candidate set held 368 all along and 45 was a
command-line argument (FINDING-013). ADR-076 froze a 200-symbol sample to
`data/window_experiment/adr076_sample.json` and committed it before searching any of it, sized n
from look 1's dispersion (≈87% power), and pre-stated a **Pocock two-look boundary, nominal
two-sided α = 0.0294**, so the two looks together still spend 0.05. All 200 were searched on
2026-08-31 and all 200 carried the benchmark at both windows. **The drift-controlled excess delta is
−0.008 [−0.055, +0.022]: the criterion does not fire, ADR-063's window stays, and the sequence is
closed.** The informative part is the contrast on the same symbols — the raw OOS delta is still
−0.037 [−0.061, −0.008], excluding zero, and subtracting what holding the same series across the
same windows earned collapses it to −0.008 covering zero. **The longer window's apparent
out-of-sample penalty is an artifact of the two windows spanning different market history, not
something the search does**; the finalist still changes on 258 of 368 symbols. |δ|/SE ≈ 0.45 against
a boundary of 2.178, so this is a measured null rather than a failure to resolve.

**ADR-093: the null artifacts stopped describing the pool, and nothing was measuring that.**
`history.py` has told every reader since ADR-063 to *"bump `CALIBRATION_N_BARS` deliberately as
history accumulates"*. Nobody did, because nothing measured whether it was due — this was written
as WIP on 2026-08-31, sat stashed and un-landed for three weeks while the pool kept growing under
ADR-064/065's since-added second calibration length, and is measured fresh here rather than
requoting the stale 2026-08-31 figures.

Measured today (`scripts/pool_report.py` — data/research_pool/ has 3,275 experiments over 607
symbols; `data/null_calibration/` carries four artifacts, `{bootstrap:SPY, iid_normal} x {5400,
7400}` bars): the 5,400-bar artifacts match **63 symbols** and the 7,400-bar artifacts match **91**,
within `HISTORY_TOLERANCE`. **452 of 607 symbols — 74% of the pool — match NO artifact at all**, and
the largest shared length among them is **9,247 bars**, the saturation length of ADR-063's window
(every symbol listed before 1990 gets the whole window minus its holdout, so that mass keeps
growing by one bar per trading day and was never going to intersect a fixed 5,400/7,400 artifact).
Dispatching `null-calibration.yml` at `n_bars=9247` would put the calibration back in reach of most
of the pool with no re-search needed — a large sample available for free, and the tightening this
project's headline interval most needs (ADR-078's "buys precision" logic below).

`CALIBRATION_N_BARS` deliberately does NOT move (that would redirect the monthly run away from the
cohort the published numbers were measured on); the saturation length is dispatched explicitly and
ADR-065 lets both coexist. The durable half is `history_coverage`, printed above the null comparison
in every future `pool_report.py` run: per artifact, the symbols its band reaches, and beside it the
largest mass it misses — so the next time this drifts, the report says so instead of waiting for
someone to notice by hand, which is what let this sit unmeasured for three weeks. **It does not
repair FINDING-012** — more clusters do not make symbols independent, so the interval stays a lower
bound on its own width and every ADR-075 qualification stands. This buys precision, not validity.

**The `n_bars=9247` dispatch landed same-day and answers ADR-078's open question — with a caveat
about what it actually compares.** `null-calibration.yml` run `35691739293` committed
`{bootstrap:SPY, iid_normal}_9247.json` within the hour; re-running `pool_report.py` shows coverage
at 9,247 bars jumping to **276 matched symbols** (largest single cohort yet; 176 of 607 remain
unmatched, next shared length 6,075 bars — dispatching that is the natural follow-up, not done here).

ADR-078 asked *"whether purged CV's excess band collapses the way walk-forward's did"* on a larger
sample. On this new, much larger cohort (n=1,395 experiments, 276 symbol clusters — 3x ADR-078's
88-symbol reading): **purged-CV excess is a clustered difference of medians of
`+0.000 [+0.000, +0.000]` against both nulls** — indistinguishable from exactly zero at three-decimal
resolution, consistent with (and now measured on a far larger sample than) ADR-078's original
`−0.000`/`+0.000 [−0.048, +0.002]` reading. **Walk-forward excess at 9,247 bars is `−0.047 [−0.077,
−0.014]` vs bootstrap and `−0.050 [−0.078, −0.014]` vs iid-normal — still excludes zero**, same
qualitative read as the 7,400-bar cohort's `−0.122`/`−0.133`, but the point estimate is roughly a
third the size.

**That shrinkage is not "the same sample got bigger and the effect weakened" — it must not be read
that way.** The 7,400-bar and 9,247-bar cohorts are, by construction, two different, non-overlapping
populations (ADR-063's saturation split: 9,247 bars is the exact ceiling for every symbol listed
before 1990; 7,400-bar names are the younger, re-searched cohort that has not yet hit it), the same
distinction ADR-064 already forced onto the null-comparison rows. So the honest reading is: *walk-
forward's excess is real and excludes zero in BOTH the younger and the saturated-window cohorts, but
its magnitude differs by cohort* — `−0.05` in the long-history population vs `−0.12`/`−0.13` in the
shorter one. Purged CV's excess reads as zero in both. Whether that magnitude gap is itself
attributable to history length, or to whatever distinguishes companies old enough to predate 1990
from those that are not, is an open question this run does not resolve and no session should
overclaim an answer to from two cohort-level points.

**A third cohort (same day, `n_bars=6075`, run `35692337888`) changes the picture again: walk-
forward's excess does not reliably exclude zero either.** `history_coverage` named 6,075 bars as the
next-largest shared length among the still-unmatched (129 of 607 after the 9,247 dispatch); its
artifacts match 71 symbols, `n=355` experiments. Here **walk-forward excess's clustered interval
SPANS zero**: `−0.018 [−0.067, +0.008]` vs bootstrap, `−0.023 [−0.070, +0.009]` vs iid-normal — the
first of the three cohorts where it does not separate. Purged-CV excess again reads at zero
(`+0.000 [−0.001, +0.000]` / `−0.005 [−0.037, +0.000]`).

Lining up all three now-measured cohorts (bars / n / clusters / walk-forward excess CI):

| bars | n | clusters | walk-forward excess (vs bootstrap) | excludes zero? |
|---|---|---|---|---|
| 6,075 | 355 | 71 | −0.018 [−0.067, +0.008] | no |
| 7,400 | 448 | 91 | −0.122 [−0.185, −0.073] | **yes** |
| 9,247 | 1,395 | 276 | −0.047 [−0.077, −0.014] | **yes** |

**The magnitude is not monotonic in history length** — 7,400 bars shows the largest excess,
sandwiched between two smaller ones at both shorter and longer history — which rules out the
simplest story ("more history, smaller apparent edge") and makes cohort *composition* rather than
length the more likely driver, exactly the open question flagged above. Purged-CV's excess is zero
in all three, which is now the more robust half of this comparison. **This is recorded as measured
and unresolved, not analyzed further this session** — three cohort-level point estimates is enough
to say the relationship is not simple monotonic shrinkage, not enough to say what it actually is; that
needs either a within-symbol design or a stated hypothesis about what distinguishes the cohorts,
neither of which should be reached for just to close this paragraph out.

**ADR-094 supplies the within-symbol design, same day, and answers the length-vs-composition
question directly: it is composition, not length.** 100 symbols from the 9,247-bar cohort were
frozen and re-searched on nothing but their own most recent 7,400 bars, pairing each symbol's
natural excess against its truncated one. If length itself drove the gap, truncating an old
symbol should push its excess toward the 7,400 cohort's larger magnitude — the paired delta should
read near the raw cross-cohort gap of `-0.047 - (-0.122) = +0.075`. Measured: **drift-controlled
excess delta (natural minus truncated) `+0.000 [-0.028, +0.011]`** — tightly centered on zero,
excluding +0.075 by a wide margin. Holding the symbol fixed and handing the search less history left
its own excess unchanged, even though the finalist strategy itself changed on 52 of the 100 pairs.
The 7,400-vs-9,247 gap is therefore a fact about **which symbols populate each cohort** — plausibly
survivorship, sector mix, or size, none of which this project currently stores per symbol — not a
fact about how much history the search sees. (The raw, drift-confounded OOS delta does exclude zero,
`+0.024 [+0.001, +0.063]`, consistent with a shorter window's walk-forward folds missing SPY's later
higher-drift years — exactly the confound ADR-068's excess statistic exists to strip out, which is
why the excess row and not the raw row is the one read here.) Single unsized look (ADR-094 decision
4): rules out an effect of the ~0.075 size this design was built to detect, does not rule out
something much smaller. What actually distinguishes the cohorts remains open.

**ADR-078 finishes the audit ADR-076 implied, and finds exactly one uncontrolled headline.**
ADR-076 showed that on the SAME 200 symbols a raw statistic excluded zero (−0.037 [−0.061, −0.008])
while its drift-controlled version covered it (−0.008 [−0.055, +0.022]) — so every published number
was re-read against one question: *what does this read on data with no edge by construction, and is
that level subtracted?* Everything else is controlled — ADR-055/061 charge the capture ratios their
cost and their achievable oracle, ADR-060's category lead is differenced within symbol, ADR-075's
interval is built on the controlled statistic — but the **purged-CV row of `compare_with_null` was
raw**, next to a walk-forward row that ADR-068 had controlled. ADR-068 deferred it because
"purged-CV's folds are not a prefix-ordered benchmark window"; that reason does not survive, since
fold ordering is a fact about SELECTION and buy-and-hold has no config to select. `purged_cv_evaluate`
now takes the same `benchmark` and reports `mean_oos_hold_sharpe` over the folds it KEPT, and a
`purged-CV excess` row is emitted beside the raw one. Purged CV tests every index once, so its
control covers the whole searched window where walk-forward's covers a suffix — the two hold Sharpes
are separate fields and neither may stand in for the other. Nothing gates on either statistic and no
threshold moves. The 7,400-bar nulls and the first 88-symbol matched real cohort now carry the
control (FINDING-017). Real paired excess is **−0.000**; its clustered difference from bootstrap is
**+0.000 [−0.048, +0.002]** and from iid-normal **+0.000 [−0.048, +0.000]**. Both span zero: purged
CV adds no measured performance beyond holding the same series, and its real excess does not
separate from the null's. The retained 5,400-bar null cohort remains correctly unmeasured.

**External literature note (2026-09-24, session 106, research-only — no code/threshold change).**
The pattern above — purged-CV's excess reading flat at zero across every cohort measured so far,
walk-forward's reading negative and varying non-monotonically by cohort (session 94's 6,075/7,400/
9,247-bar sweep) — has an external analogue worth recording. Arian, Norouzi M. & Seco,
*"Backtest overfitting in the machine learning era: A comparison of out-of-sample testing methods
in a synthetic controlled environment,"* Knowledge-Based Systems 305 (2024),
[doi:10.1016/j.knosys.2024.112477](https://doi.org/10.1016/j.knosys.2024.112477), built a synthetic
environment with a KNOWN ground-truth edge (or lack of one) and compared K-Fold, Purged K-Fold,
Walk-Forward, and Combinatorial Purged CV (CPCV) as out-of-sample testing methods. Per the paper's
abstract and secondary summaries (the full text is paywalled — this project could not verify the
primary tables directly, so treat this as directionally suggestive, not confirmed against QuantForge's
own data): Walk-Forward showed "increased temporal variability and weaker stationarity" and "notable
shortcomings in false discovery prevention" relative to the purged/combinatorial methods, which the
paper found comparatively stable. That is an independent, ground-truth-controlled study finding the
SAME qualitative asymmetry (walk-forward noisier and less trustworthy than purged-CV-family methods)
that this project has now measured empirically three separate times (ADR-078, the 6,075/7,400/9,247
sweep, ADR-094) without a QuantForge-specific explanation for why. **This does not resolve "what
distinguishes the 7,400 vs 9,247 cohorts"** (ADR-094 already ruled out simple history length; sector/
size/survivorship remain unmeasured, still blocked on `sic_description` coverage per ADR-095) — it is
a separate, complementary point: it gives external grounding for *trusting purged-CV's flat reading
over walk-forward's noisy one* when the two disagree, rather than treating the disagreement as an
unexplained QuantForge-specific artifact. **Not acted on beyond this note** — the paper's top
performer (CPCV) is a materially larger build than this project's current simple `purged_kfold_splits`
(combinatorial path enumeration, its own Type-I/power calibration under this project's established
discipline — see ADR-096's explicit caution about exactly this class of change), and the evidence
doesn't obviously call for it: QuantForge's PBO gate is already CSCV/combinatorial (Bailey, Borwein,
López de Prado & Zhu 2015), separate from this `purged_cv_evaluate` diagnostic, and the diagnostic
that's actually unstable here is walk-forward, not purged-CV. If a future session wants to act on
this, the shape of the decision is closer to ADR-034's ("decide and record `Status: Accepted`, don't
leave it a standing `Proposed`") than a quick add — it would need its own full-budget session, per
this project's established discipline for new statistical machinery.

**ADR-146 (2026-09-28) closes the `sic_description`-coverage blocker named above, and reports a
directional lead without claiming to have tested it.** `sic_description` coverage reached 98.7% of
the fundamentals pool (4,190/4,244 rows) — enough to join against the 7,400-bar and 9,247-bar
null-calibration cohorts for the first time (58/91 and 227/276 symbols matched). The 7,400-bar
cohort's single largest sector by that join is Real Estate Investment Trusts at 13.8% (8/58, more
than 2.5x its next-largest category); the 9,247-bar cohort has no comparably dominant category (its
largest is 4.0%). **This is recorded as a lead, not a result**: the categories were inspected before
any bucketing scheme existed, so any grouping designed after that look cannot be trusted not to have
been shaped by it — precisely ADR-063/070's meta-lesson (state the criterion before you can see its
answer) applied to a composition question instead of a threshold. ADR-146 instead captures the raw
numeric SIC code (same EDGAR response, no extra network call) so a future session can run the actual
test against the SIC classification's own externally-defined division boundaries once `sic_code`
coverage builds on the two cohorts — that session should pre-register the division mapping and the
statistic BEFORE looking at either cohort's distribution under it, not after.

**ADR-063 is measured, and its own criterion failed while power rose.** At `n_bars=7400`: Type-I
error unchanged at 0/200 on both nulls (max DSR −0.261 / −0.368, `deflation_bar` 1.343 against
1.722), and AR(1) detection moved **34/22/0/0/14/64% → 40/36/0/0/24/66%** for φ = −0.3…+0.3 — four
of four cells that had an edge to find, none down, on a deterministic sweep. The cells ADR-063
named (φ = ±0.1, band half-lives 3–5) stayed at 0%, so the pre-stated criterion is recorded as
**failed**: it combined low-power cells with cells whose specified filtered reference had low net scores.
ADR-061 did not certify absence of recoverable edge (FINDING-159).
Band capture also *fell* (32/29/31/45/56/58% → 31/30/30/42/51/50%,
and 105/103/104% → 97/98/88% against the achievable oracle) — capture's numerator is an in-sample
maximum, so 1,600 more bars regress it toward truth. **The older, higher ratios were the more
selection-biased ones.**

**The backend gate runs in parallel (ADR-040).** `make test` uses `pytest -n auto`; `make check`
went 8:45 → 4:01. Tests must therefore be order-independent and must not write fixed paths.

**Cross-sectional shift counts cannot read future prices (ADR-314).** Direct
momentum lookback/skip, reversal lookback, residual skip and Alpha19 change_lag
require nonnegative nonboolean integers before panel access. Normalize to Python
int before adding momentum periods; zero shifts remain valid. Existing registry
int coercion is retained and does not certify original factory scalar identity.
Shipped grids already satisfy this contract; no affected production graduate is
established. Signal formulas, ranking, lag, costs, thresholds and longitudinal v14
identity stay unchanged (FINDING-264).

**DSR prices the whole search as of ADR-046.** The original StrategyLab reduced each family grid to
one stored finalist, counted those summaries as lifetime trials, and then compared family-local
DSRs. A 34-family full-catalog run therefore recorded 34 trials after evaluating 667 concrete
configs, and prior searches never reached DSR. New longitudinal and cross-sectional runs count every
evaluated config, use cumulative lifetime N plus the whole current search's Sharpe dispersion, and
apply one comparable haircut before the cross-family argmax. `Trial.n_evaluated_configs` preserves
the denominator without bloating the partitioned pool; historical longitudinal counts remain a
lower bound because generated records cannot be honestly reconstructed. FINDING-003 separately
recorded that `GateConfig.trial_budget=200` was inert.

**PBO prices the whole current search as of ADR-104.** ADR-046 intentionally left PBO family-local,
but that statistic was then used as a live gate after selecting across all family finalists and,
for longitudinal searches, an adaptive refined grid. A stable winner inside one family does not
show that the cross-family argmax retains its rank out of sample. Longitudinal and cross-sectional
searches now compute one CSCV PBO over every concrete candidate evaluated in the current run and
persist it on every compact finalist summary; parameter stability remains family-local because
unrelated strategy families have no common parameter neighborhood. The threshold is unchanged.
CSCV resamples the realized candidate matrix, including refined columns, without
rebuilding adaptive candidate generation inside each IS combination (ADR-391).
Calibration identity advances, so earlier null/power artifacts remain evidence for the former
family-local PBO procedure and require ordinary sole-writer refresh before component rates are
quoted for ADR-104. No refresh was dispatched as part of the code change.

**PBO ties are permutation-invariant as of ADR-105.** Exact in-sample Sharpe ties contribute the
equal-weight mean of their overfit indicators, and tied out-of-sample Sharpes receive their average
one-based rank. The old positional `argmax`/`argsort` behavior could move one unchanged candidate
set from PBO 0.167 to 0.500 when columns were reordered, crossing the strict live gate. No-tie cases
are unchanged, `pbo_max` did not move, and calibration identity advances without dispatching or
editing generated evidence locally.

**PBO evidence fails closed as of ADR-106.** The CSCV boundary rejects malformed dimensionality,
`NaN`/infinite returns, and split geometries with fewer than two observations in a balanced half.
Previously one `NaN` in an otherwise dominant candidate changed PBO from 0.000 to 0.829 because an
undefined sample Sharpe fell through the guarded division as zero. Missing evidence is never a flat
return. Finite constant candidates remain valid; no finite-input result, threshold, or calibration
identity changed.

**Corporate-action gaps use the adjusted-price contract (ADR-114).** Canonical OHLC has already
had `adj_factor` applied, so a factor jump cannot explain away a large move that remains in
`PriceBar.close`. The corporate-action and split/dividend checks therefore run independently and
may both warn on one pair; each remains a heuristic flag rather than a claim about the cause.

**Quality reports are bound to their bar symbol (ADR-115).** A non-empty input must contain only
the normalized symbol named by the report. Mixed or mislabeled series fail with a structural
`symbol_mismatch` error before pairwise heuristics, so the ingestion pipeline persists the failed
audit record but cannot store bars under a passing report for different evidence.

**Quality series have one calendar row and one adapter source (ADR-118).** Before any pairwise
heuristic, non-empty input must also have unique UTC timestamps and one bar source equal to the
ingestion adapter's declared source. Duplicate calendar rows and mixed/mislabeled sources fail
structurally, so production upsert semantics cannot silently choose different evidence than the
in-memory repository and ordinary ingestion cannot create multi-vendor rows at one instant.

**Ingested bars belong to the exact requested range (ADR-119).** The pipeline supplies its
half-open `[start, end)` request to the same structural preflight. Any returned timestamp before
`start` or at/after `end` fails as `range_mismatch` before heuristics and storage, so vendor
overfetch, inclusive-end, pagination, or timezone-boundary defects cannot pollute the shared cache.

**Single-name StrategyLab claims carry their quality evidence (ADR-137).** Production hunt drivers
no longer convert adapter bars directly into an un-audited DataFrame. They construct one immutable
`ResearchDataset` only after the ADR-006 structural and heuristic preflight passes, then persist the
complete report beside an `ExperimentManifest` whose experiment/report UUIDs, selected strategy and
parameters, source, adapter version, request dates, code revision, and gate version all describe the
same pool row. Legacy and synthetic rows remain explicitly nullable rather than receiving invented
vendor lineage.

**Cross-sectional panel claims carry every retained component's evidence (ADR-138).** The
production panel hunt consumes the same quality-gated `ResearchDataset` boundary per requested
symbol. After short-history and common-calendar filtering, the durable experiment embeds complete
reports for exactly the retained columns plus one ordered panel manifest binding each report UUID,
source, adapter version, and request range to the shared selected strategy, parameters, gate,
executed revision, and experiment identity. Fetch/quality failures remain skippable, but plain
frames and mixed code revisions cannot produce a pool row; legacy and synthetic panel rows remain
explicitly lineage-null.

**Experiment manifests enforce their own lineage identity (ADR-163).** Single-name and panel
manifests require timezone-aware UTC creation, full Git/SHA-256 identities, non-empty shared fields,
normalized symbols, and valid acquisition ranges. Panel components are reconstructed into an
immutable ordered JSON-shaped list, so evidence cannot disappear or reorder after validation.
Outer experiments still bind the manifest to selected trials and quality reports; no acquisition,
quality, methodology, threshold, workflow, or JSON shape changed.

**Single-name forward decisions carry fresh quality evidence (ADR-139).** Managed forward scoring,
lifecycle exits, and Alpaca paper target sizing accept only the same quality-gated
`ResearchDataset` boundary used by discovery. New durable forward scores embed the complete passed
report plus source, adapter version, requested range, and executed revision; plain frames,
mislabeled datasets, and failed quality checks cannot update a position or produce a paper target.
Legacy scores remain readable with explicitly absent evidence. Cross-sectional forward panels have
a separate fixed-universe identity and are not covered by this single-name decision.

**Dataset evidence validates instantiated provenance (ADR-164).** Direct dataset construction and
both forward-score evidence attachments share one identity boundary that revalidates unchecked
evidence copies and nested quality reports. Acquisition bounds require aware instants and normalize
to UTC before interval comparison. Existing report freezing, legacy absent evidence, persisted JSON
shapes, acquisition, and methodology remain unchanged.

**Cross-sectional forward factors keep their frozen universe (ADR-140).** A production update now
requires one quality-gated `ResearchDataset` for every symbol frozen at promotion, one executed
revision, and the exact same columns after common-calendar/history alignment. Any missing, failed,
mislabeled, short-history, or identity-drifted component defers the whole factor update rather than
silently changing its ranks or equal-weight benchmark. New scores persist the ordered evidence for
every component; legacy and direct synthetic scores remain explicitly evidence-null.

**Paper-book alpha is windowed to the benchmark's own inception, not the nominal $100k start
(ADR-141).** `alpha_since_start` now derives the book's own return from `history[0].equity` — the
same point `benchmark_return_since_start`'s SPY window starts from — rather than from
`return_since_start`, which is pegged to a fixed nominal $100k the book was never actually observed
at when tracking began (the real first snapshot was $92,488.99). `return_since_start` itself is
unchanged and still answers its own, separate "vs. the nominal $100k" question; only the excess-
return calculation was conflating the two windows. Historical `data/equity_curve.json` entries keep
their old-formula values; only appends made after this fix use the corrected one.

**Fundamental factor inputs freeze with the experiment (ADR-142).** New cross-sectional experiments
persist the exact panel-projected value and quality mappings used by their search. Forward promotion
copies those snapshots into the position and rebuilds value, quality, and quality-value signals from
them; it never substitutes a later fundamentals pool. A legacy fundamental graduate without its
required snapshot stays visible but is not promoted because its selected factor is unreconstructable.

**Fundamental snapshots are deeply immutable and finite (ADR-143).** Both experiment and forward-
position construction defensively copy score maps, require finite values, and require keys to be an
ordered subset of the frozen universe. The in-memory mapping rejects mutation while its durable
representation remains the ADR-142 JSON object, including `None` and absent-key semantics.

**Forward factor reconstruction identity is deeply frozen (ADR-144).** Cross-sectional positions
hold strategy parameters in an immutable mapping and their ordered universe in an immutable tuple.
Both are defensively materialized at construction and retain their existing JSON object/array
shapes, so scoring and evidence checks cannot drift under the same position identity.

**Cross-sectional experiment claims are deeply frozen (ADR-145).** The originating experiment now
defensively reconstructs and recursively freezes its ordered universe and strategy names, finalist
trials and parameters, selected graduate, gate verdicts and reasons, panel manifest, and embedded
quality reports including issue context. Construction and JSON reload also bind the ordered trial
names plus any graduate to the selected trial and exact best gate result. The durable JSON schema
remains object/array compatible, but a validated claim can no longer drift in memory under the same
experiment UUID and lineage hashes.

**Single-name experiment claims are deeply frozen (ADR-147).** The `Experiment` boundary now applies
the same defensive reconstruction to strategy/trial order, parameters, graduate, gate, fundamental,
valuation, manifest, and quality evidence. Construction and JSON reload bind ADR-079's selected
trial to the graduate and manifest, reject symbol or veto evidence drift, and preserve the legacy
max-DSR fallback when no selected index was historically recorded. Production valuation enrichment
returns through this validated boundary rather than using an unchecked model copy. JSON arrays and
objects retain their existing durable shapes.

**Paper-position claims are deeply frozen and internally coherent (ADR-148).** Construction, JSON
reload, managed lifecycle updates, and store writes validate one position boundary before a durable
claim can change. Parameters, close reasons, forward curves, and nested quality evidence are
defensive immutable copies. Lifecycle metadata, score evidence, counts, finite statistics, and any
non-empty equity curve must agree with the position identity and terminal returns. Legacy empty
curves and absent evidence remain readable without inventing history.

**Cross-sectional forward claims are deeply frozen and panel-coherent (ADR-149).** The position
boundary now protects lifecycle reasons, equity curves, and nested ordered component evidence in
addition to ADR-144's reconstruction identity. Construction, managed replacement, reload, and store
writes enforce open/retired metadata, finite cost and score statistics, unique universe identity,
one ordered complete evidence set at one revision, and coherent non-empty curve geometry. Empty
legacy curves and evidence-null synthetic/legacy scores remain supported.

**Experiment pool writers revalidate every incoming claim (ADR-150).** The monolithic and
partitioned single-name stores plus the cross-sectional store reconstruct incoming model dumps
through ADR-145/147's authoritative boundaries before creating directories or writing bytes. An
unchecked Pydantic copy can no longer persist a contradictory selected-trial, gate, graduate, or
panel claim and make the pool fail on its next load; batch validation precedes all partition writes.

**Fundamental-pool claims are immutable and score-coherent (ADR-155).** `FundamentalRecord` now
defensively freezes its diagnostic flags, rejects non-finite or out-of-range factor scores, requires
F-score in `[0, 9]`, and binds the combined score to the exact quality/value product. JSON retains
the existing array/object shape. The merge boundary reconstructs every existing and incoming row
before deduplication, so an unchecked model copy cannot silently change factor membership or reach
the canonical pool through consolidation.

**Quality-report claims are deeply immutable and JSON-safe (ADR-156).** `DataQualityReport` freezes
issue order and each `DataQualityIssue` recursively copies and freezes its context while accepting
only JSON-compatible values, string object keys, and finite floats. JSON retains the existing
array/object shape. Both in-memory and TimescaleDB writers reconstruct incoming reports before
retaining state or opening a transaction, so unchecked copies cannot change verdict or provenance
under an existing report UUID.

**Canonical price-bar claims are deeply immutable and atomically prevalidated (ADR-157).** A
`PriceBar` recursively copies/freezes `quality_flags` and accepts only string-keyed finite JSON
evidence while retaining its existing JSON object shape. Both in-memory and TimescaleDB writers
reconstruct the complete incoming batch before retained state or a transaction, so an unchecked
copy cannot bypass symbol, time, OHLC, volume, source, or flag validation and a rejected batch
cannot partially overwrite existing bars.

**Queued paper accrual refreshes generated state at job start (ADR-151).** GitHub concurrency
serializes paper-forward runs but does not refresh a queued run's creation-time event SHA. The
accrual job therefore checks out current `master` only after it receives the non-cancelling
concurrency group, before reading or changing `paper_portfolio.json`. A delayed scheduled run
cannot recompute from the stale base just published by a preceding manual run.

**Paper-forward is the sole paper-portfolio workflow writer (ADR-152).** Discovery publishes only
research-pool evidence; the next paper-forward run reads the complete committed pool and
idempotently promotes every eligible graduate while updating existing position lifecycle state.
The formerly independent writer groups could regenerate the same JSON from stale checkouts, while
one shared group would not be lossless because GitHub retains only one pending run. ADR-151's
current-master checkout and non-cancelling paper-forward group remain the serialized book boundary.

**Paper-broker runs after successful accrual (ADR-153).** Its former independent 01:45 UTC schedule
did not prove the 01:30 accrual had finished and could place Alpaca paper orders from a stale book
during delayed or manual runs. A `workflow_run` completion trigger now orders automatic broker
reconciliation after a successful `Paper forward accrual`; failed accruals do not trade. Manual
broker recovery remains available, and both paths explicitly check out current `master` before
reading the book. Sizing, idempotent reconciliation, equity-curve ownership, and the paper-only
endpoint guard are unchanged.

**Daily discovery is the sole automated research-pool publisher (ADR-154).** The former weekly
scheduled hunt searched only the S&P subset already contained in the weekday discovery universe,
while its separate stale-base commit path could conflict on overlapping generated JSON partitions.
Its local fallback could also leave a divergent generated-data commit after a bare push rejection.
Both redundant publishers are retired. Custom and recovery sweeps use daily discovery's manual
universe input and therefore share its one publication boundary; the local Python hunt driver
remains available for deliberate research but has no automated commit/push wrapper.

**Ingestion requests are valid intervals before adapter access (ADR-132).** Both bounds must be
timezone-aware and strictly ordered (`start < end`). The pipeline enforces the invariant for direct
callers and the ingest request model returns `422` for malformed HTTP input, so naive, zero-width,
or reversed requests cannot acquire vendor data or create a quality report.

**Every public research range uses that same interval contract (ADR-133).** Backtest, validation,
Monte Carlo, and ingest body models reject malformed bounds during schema validation; the read-only
bars handler applies the same helper before its repository query. Cache state can no longer decide
whether an invalid request is accepted, and aware non-UTC instants remain valid.

**Daily shards carry the lifetime denominator forward (ADR-062), and reports count it once
(ADR-066).** Each shard writes only its own artifact but reads the committed partitioned pool as a
prior, so DSR/MinTRL no longer reset on every daily hunt. Because every experiment's
`lifetime_trials` already includes that prior, the programme-wide headline sums only the maximum
counter per symbol. Summing all retained cumulative rows would double-count earlier trials; the
headline is the sum of per-symbol denominators, not one global DSR denominator.

**Queued discovery freezes a fresh shared revision per attempt (ADR-303).**
After receiving its existing concurrency group, preparation resolves current
master once. Every shard and consolidation checks out that same validated SHA
with a matching attempt; earlier successful preparation cannot silently survive
a failed-only rerun. Artifact names/downloads isolate attempts while preserving
current-attempt partial-shard policy. Manual other-ref dispatch deliberately uses
master science code and universe files; event workflow identity differs from the
actual git-derived experiment lineage. Detached consolidation creates a runner-local
publication branch and pushes HEAD:master. No scientific formula, threshold, v14
identity or generated evidence changes; no historical missing count is inferred
(FINDING-258).

**Recorded candidate counts bound their own lifetime (ADR-299).** Trial counters
are original positive nonboolean integers; both experiment lifetimes are original
nonnegative integers and must cover the local sum of recorded evaluations. Missing
legacy trial counts remain default1, an honest lower bound. Both memory stores now
validate canonical snapshots before append, matching JSON writers. Larger carried
priors, empty-trial zero, max aggregation and retention remain. The fresh3318-row
compatibility audit found no incompatibility; no historical count is inferred and
no generated record, estimator, threshold or v14 identity changes (FINDING-253).

**Retention preserves represented trial-count maxima (ADR-300).** Latest-N
nongraduates need not carry the highest lifetime count after legacy resets or
clock skew. Retention now keeps one original maximum-count witness per symbol
only when all graduates and latest-N would lose it, bounding nongraduates by N+1.
Quota0 retains a positive prior; zero-only history can drop. Original records
stay intact, and bounded quotas reject coercible or negative values before work.
Migration's lossless None wrapper, max aggregation, estimators, thresholds,
accounting-v14 and generated records remain unchanged. This prevents future
pruning loss; it cannot reconstruct discarded history (FINDING-254).

**Whole-search dispersion is robust as of ADR-050.** Sample standard deviation made the supposed
null haircut grow without bound when a subset of heterogeneous strategies captured a planted edge;
DSR consequently passed 0/50 even at median oracle Sharpe +3.92. Whole-search pricing now estimates
the Normal trial scale from the central IQR (with sample-standard-deviation fallback below four
candidates). The candidate count, cumulative lifetime N, common cross-family price, and every gate
threshold are unchanged. Fresh Type-I and power calibration is required for the new identity.

**The candidate budget is enforced as of ADR-048.** Longitudinal and cross-sectional searches
canonicalize requested families, reserve two PBO-capable configs for each, and water-fill remaining
capacity fairly instead of letting high-dimensional Cartesian grids dominate. Oversized family
grids are reduced with deterministic maximin parameter-space coverage. Adaptive refinement counts
as one additional family bucket inside the same cap, so coarse plus refined work never exceeds 200
by default. A budget too small to preserve every requested family's PBO minimum fails before any
backtest; reordering or duplicating strategy names cannot change the searched hypotheses.
The post-change cloud refresh measured 0/200 false graduates in each null mode. Its companion 0/50
power result was superseded within hours by ADR-051's history-length repair — the identity was
right and the measurement was too short.

**Calibration now includes production refinement (ADR-047).** Daily discovery performs an adaptive
second grid around the coarse winner, but the published null/power runs had silently stopped after
the coarse pass. New null and power calibrations default to the same `refine=True`, span-0.25
procedure and include both inputs in their artifacts and ADR-044 fingerprint. The workflow sole
writers refreshed the evidence after ADR-046/047/048 on 2026-08-20; older Type-I and power/capture
tables remain historical evidence for their coarse-only, pre-budget selector only. **ADR-051 adds
the third axis of that identity: the history length.** Every calibration is now planted at the
hunt's own ~5400 bars, `n_bars` is recorded on both artifact types, and a sweep refuses to collect
cells measured at different lengths. Any change to the estimator, the catalog, or the grids
invalidates Type-I and both power results together — re-dispatch all three, at the same `n_bars`.

**Displayed calibrations identify their relationship to the current default (ADR-294).**
The null and power API lists retain historical measurements and add per-artifact
search/gate/history compatibility, with one captured public default reference.
Missing lineage or reference displays unknown; a known difference stays explicit.
Complete histories and every nested power cell are checked before a match.
Dashboard qualifications and identity details prevent old procedure measurements
from silently certifying deployed code. No artifact, statistic, gate or calibration
changes; custom procedures may intentionally differ from this default reference.

**AR power CLI positionals retain their identity (ADR-307).** Known option values
are excluded by argv position, preserving equal count/seed tokens. Value-based
filtering could silently replace a requested seed or population with defaults.
First-option lookup, defaults, source/seed/shard calculations and search stay.
Mocked evidence does not establish an affected historical calibration; frozen and
generated records, thresholds and v14 remain unchanged (FINDING-262).

**Null evidence is retained by history length (ADR-065).** The null workflow writes one artifact
per `(null mode, median n_bars)` identity, such as `bootstrap_spy_7400.json`, rather than replacing
the only file for that mode. A rerun at the same length still replaces the same measurement. This
lets ADR-064 compare transition cohorts against both their 5,400- and 7,400-bar nulls from the
current tree; the API and dashboard expose every retained pair and label its History explicitly.

**A matched null comparison needs 30 measured diagnostics (ADR-067).** History membership alone is
not an observation: rows whose finalist lacks walk-forward or purged-CV output do not count toward
that statistic's `MIN_MATCHED` floor. The report keeps history-cohort `matched_n` and diagnostic
`real_n` visible separately and refuses a pool-wide fallback as formally comparable.

**Null excess diagnostics are paired by symbol (ADR-080).** The four OOS/hold distributions used
to be independently filtered arrays, so equal lengths could not prove they retained the same null
symbols after partial missingness or shard merge. New artifacts carry one `symbol_diagnostics`
record per searched symbol and consolidation rejects mixed schema generations or duplicate symbol
identity. Existing list fields remain compatible projections. A legacy artifact may produce an
excess row only when both arrays are complete for every `n_symbols`; partial legacy distributions
remain valid as raw evidence but are not a paired measurement. The committed 2026-09-01 7,400-bar
artifacts are complete and their published values are unaffected.

**Calibration artifacts are deeply immutable and revalidated (ADR-158).** Null calibrations,
power cells, and power sweeps defensively reconstruct and freeze their complete nested evidence
graphs while retaining existing JSON arrays/objects and legacy empty-field semantics. Shard/sweep
consolidation and probability-DSR inference reconstruct inputs again, so an unchecked model copy
cannot alter pairing, attribution, or verdict evidence before publication or interpretation.

**Sweep valuation prices match EDGAR's per-share basis (ADR-428/429, 2026-12-07).** Canonical
closes are dividend- and split-adjusted for return series (ADR-004). That is the wrong basis for
dividing by EDGAR EPS and shares, which are in the split basis of their filing date and are never
dividend-restated. FINDING-356 measured the bias on real issuers: dividend payers were only ever
pushed down, and splitters' rankings moved. The fundamental sweep now joins `close / adj_factor`
(ADR-428) multiplied by the clean yfinance split ratios with an ex-date after each year's EPS
`filed` date (ADR-429). The premise was NOT_SUPPORTED on an inspected sample (FINDING-357) and
SUPPORTED on a fresh pre-registered one (FINDING-358). Split events come from the unpinned
`app/data/sources/yfinance_splits.py`, because `yfinance.py`/`ohlcv.py` are hash-pinned by the
sealed ADR-424 evaluator. The hunt's RECORD-FIRST value path (`value_wiring.py`) still joins
adjusted closes.

**Own-history multiples drop identity-inconsistent years (ADR-430, 2026-12-07).** FINDING-359
found that in 6.6% of real EDGAR issuer-years, `eps × shares_diluted` grossly disagrees with net
income. Causes include shares tagged in thousands and sub-annual EPS selected as annual.
`multiples.identity_gross` applies the frozen FINDING-359 classifier, and gross years are
dropped from both the P/E and P/S histories. If the latest year is gross, no current multiple
and no DCF per-share value is computed, so a mis-scaled share count can no longer drive a name
to the top of the value ranking.

**Corroborated diluted-shares scale repair (ADR-432, 2026-12-07).** FINDING-360 used the same
filing's cover-page share count as an independent reference. It found that in the 10^3k cluster,
diluted shares is the mis-scaled operand (34 of 35 referenced years). `app/data/shares_scale.py`
rescales a year only when the identity scale and that cover value agree, and no clean
neighbouring year contradicts the repair. The applied k is recorded on `AnnualFundamentals`.
After deployment, 30 of 141 gross-latest names were recovered (26 rescored), and 11 Piotroski
scores moved, most of them down: thousands-scaled shares had been masking dilution.

**Pool hygiene for the quality/value ranking (ADR-433/434/435, 2026-12-07).** Three changes:
- **ADR-433:** Piotroski's no-dilution point is not awarded when either year's shares are an
  unrepaired 10^3k scale suspect. Six F-scores fell by 1, as pre-stated.
- **ADR-434:** the sweep walks only SEC's first-listed ticker per CIK. Before this, the pool's
  one-row-per-CIK merge often kept a preferred, warrant or note. Its price was then divided into
  common-share EPS, which gave JPM-PL a value score of 0.986. Non-common-looking symbols fell
  from 314 to 30, and from 46 to 3 in the top quintile.
- **ADR-435:** consolidation migrates rows whose CIK has left SEC's ticker map (acquired or
  delisted, e.g. ANSS and PARA) to the append-only `data/fundamentals_pool_retired.json`.
  153 rows moved, including 15 untradeable top-quintile names. The move is refused if more than
  10% of the pool would go.

**EDGAR period and tag selection (FINDING-361/363/364, ADR-436–440, 2026-12-07).** Five changes:
- **ADR-436:** a row whose latest fiscal year is three or more years behind the sweep gets no
  value or combined score. All 41 stale top-quintile names left the ranking.
- **ADR-437:** the annual-fact selector now admits only rows lasting 350–380 days, taking the
  latest end within the latest filing. FINDING-363 found that 21.5% of selected revenue, NI and
  EPS rows had been fourth-quarter rows from 10-K quarterly notes. Out-of-band spans fell from
  16,505 to 394.
- **ADR-438:** among fallback tags, the tag whose series reaches the latest fiscal year wins,
  and the whole series comes from that one tag. Per-year merging is unsafe (FINDING-361).
  189 revenue tags switched, and 152 rows regained value.
- **ADR-439:** the 41 old-parser carry-over rows, which the merge's keep-higher-fiscal-year
  rule would never replace, have their value withheld.
- **ADR-440:** `RevenueFromContractWithCustomerIncludingAssessedTax` was added (FINDING-364).
  Stale rows fell from 424 to 264, the pool grew to 4,208 rows, and combined-scored rows went
  from 3,031 to 3,249.

The ADR-418 sealed cohort was ranked before all of these changes. It is untouched, because it
reads a pinned blob.

**Loss-makers, price completeness and the second sealed cohort (FINDING-365, ADR-441–443,
2026-12-08).**
- **ADR-441:** in the value score, non-positive latest EPS now counts as zero P/E cheapness, and a
  non-positive DCF base counts as zero margin of safety. Before, both were dropped. Data gaps
  still drop. Like-for-like, non-positive-EPS names in the top quintile fell from 277 to 31, and
  `value = 1.00` from 212 to 0. `FundamentalRecord.valuation_policy` records the policy.
- **ADR-443:** the sweep now retries unpriced symbols once at the end of each shard and flags
  those still unpriced. Sweep 47967541171 had silently lost prices for about 50 symbols per
  shard, 45 of them S&P names. After the fix, silently unpriced rows went from 387 to 0.
- **ADR-442:** a **second prospective cohort** was sealed from the corrected pool `bd932a921`.
  - 94 of 468 S&P names were selected; 59 are shared with ADR-418.
  - Entry is at the 2026-12-14 close and exit at the 2027-03-17 close.
  - There is one evaluation window, 2027-03-18.
  - Artifact: `docs/evidence/ADR-442/`.
  - It is never pooled with ADR-418, and no interim looks are allowed.
  - ADR-444 supplies the separate fixed-window evaluator and two-second request pacing.
  - ADR-445 makes its economic candidate durable before the final in-window decision;
    only a matching commit receipt authorizes completion, subject to successful storage.
    Structural JSON checks cannot prove past fsync success or override a known write error.
    Synthetic conformance supplies no market alpha; the sealed source window stays fixed.

**Non-operating income and financial firms (FINDING-367–369, ADR-446–447, 2026-12-08).**
- **FINDING-368** (pre-registered): among non-SIC-6 rows with NI/revenue > 0.5, 35 of 47 have
  NI > 1.5 × max(operating income, 0), and 23 of them have negative OI.
- **ADR-446:** the parser now stores `OperatingIncomeLoss` as
  `SelectedFlowFacts.operating_income`. Consolidation withholds value and combined on that class
  (flag `non_operating_net_income`). Deployed in `8cf0ea205`: 43 rows withheld, and census parity
  was exact (49/49).
- The three withhold-value guards (ADR-436/439/446) now share `pool_guards.withhold_value`. A new
  guard of the same shape adds a predicate there.
- **FINDING-369** (pre-registered): a global "prefer `Revenues` over contract revenue" reorder is
  NOT warranted. 409 of 500 filers file no same-year `Revenues`, and 5 of 91 comparable rows are
  *smaller*. 14 of the 19 materially narrow rows are SIC 6.
- **ADR-447:** financial firms (normalized SIC starting "6") are excluded from the quality, value
  and combined scores (flag `financial_sic_scope`; deployed `12073aeb8`: combined 3,673 → 3,054). The basis is Novy-Marx’s gross-profitability
  sample screen; the findings above set the timing. This is a new score vintage, so later hunts
  and cohorts count as new trials. ADR-418 and ADR-442 keep the financials they sealed.

**Prospective evidence that accumulates (FINDING-370, ADR-448, 2026-12-08).**
- **FINDING-370:** a random 20% subset's 63-session excess over the eligible EW has σ ≈ 1.2%. One
  cohort's critical excess is therefore 1.98% and its MDE 3.0%, against a premium of about 1% a
  quarter. Every reported ADR-418/442 excess must carry this context line.
- **ADR-448:** a pre-registered series of 8 consecutive, non-overlapping quarterly cohorts on the
  post-ADR-447 score, running 2026-12-14 to 2028-12-14 on dates fixed from NYSE's calendar.
  - It ends in one exact sign-flip test after cohort 8; there are no interim statistics.
  - Only data-correctness score changes are allowed during the series.
  - Seals use `cohort_series.py` and `scripts/seal_cohort_series.py <i>`.
  - Cohort 1 was sealed in `04cf0e87b` (382 eligible / 77 selected).
  - The series evaluator is built (ADR-449/450, below).
- **ADR-449 / ADR-450 (series evaluator):**
  - **Custody.** yfinance drops delisted tickers. So once a week through each holding period,
    `cohort_custody.py` (`scripts/run_cohort_custody.py`) stores raw bars for every eligible name
    outside the repo, and commits a receipt that carries totals only.
  - **Evaluation.** On a cohort's evaluation day, `cohort_series_evaluator.py`
    (`scripts/evaluate_cohort_series.py <i>`) runs ADR-444's acquisition order with ADR-445's
    completion boundary.
    - It first proves the seal from git history plus push-CI time.
    - It picks one source per name by coverage (`cohort_sources.py`).
    - It holds a name with a failed window as stale custody or as cash, counted against the 2/5
      thresholds, and treats SPY as the calendar witness.
  - **Reporting.** Each cohort's excess is reported against FINDING-370's floor, rescaled to the
    sealed counts. For cohort 1 that is a critical excess of 2.19% and an MDE of 3.31%.
- **Size of the aggregate test (FINDING-372 / 373).**
  - Under positive skew, as in the HML/RMW factors and the long-only value tilt, the test is
    conservative: size 0.027–0.039 against a nominal 0.047.
  - Under the negatively skewed long-only profitability tilt, it is marginally oversized: 0.061.
  - The 2028 report therefore prints `cohort_series_stats.size_disclosure` next to the p-value.
    The PASS/FAIL rule is unchanged.
- **Power of the aggregate test (FINDING-374, POWER_INADEQUATE).** The large-cap QV tilt earned
  about 0.4% per quarter after 2000. The measured σ_cohort is 2.9% and the n = 8 MDE is 2.8%, so
  the power is 0.085. A 2028 FAIL is reported as not informative; the 95% upper bound is the
  series' main output.
- **What the cross-sectional gate's buy-and-hold test compares (FINDING-378).**
  `run_cross_sectional_search` and `score_forward` score a dollar-neutral top-minus-bottom book
  against the long-only equal-weight universe (ADR-024). ADR-452 (2026-12-09) added a long-only
  top-quantile construction to the search/gate path as an option (`weighting="long_only"`;
  default unchanged, nothing run with it yet). FINDING-376's step 2 has to
  choose between these constructions on methodology, in its own ADR, and must not change any
  threshold. The outcome numbers in FINDING-377/378 are kept out of this summary on purpose: a
  session that reads them can no longer write step 2 without being informed by the answer.
- **The N = 1 gate reading has no fixed size (FINDING-379, synthetic nulls).** With one frozen
  rule and no signal, the conditions the gate can evaluate at N = 1 (in-sample SR > 0, holdout
  SR > 0, holdout SR > EW) pass 0.08–0.39 of the time long-only and 0.025–0.18 dollar-neutral,
  depending on drift and turnover (primary long-only cell 0.313). Step 2 must add a test with a
  known size; this is not a threshold change.
- **FINDING-376 step 2 is pre-registered as ADR-454 (2026-12-10). It is unrun and blocked on
  input.** A blind author picked one rule: Novy-Marx GP/A, a long-only top quintile against the
  equal-weight S&P 500 ex-financials, with annual June formations from 2011. It is read at N = 1
  by a one-sided test on monthly active return whose size is fixed by calibration before the data
  are seen: a HAC t, or the stationary bootstrap if the HAC t is oversized. The gate conditions
  are kept as necessary conditions only. The code is built and tested on synthetic data
  (`cross_sectional/preregistered_{active_test,account,formation,runner}.py`; record in
  `docs/evidence/ADR-454/`). A synthetic preview shows the HAC t is oversized under
  autocorrelation, and that windows much shorter than 14 years end `NOT_RUN_SIZE`. Inputs:
  contemporaneous Wikipedia revisions pass the membership audit (two reconstructed histories
  fail it). About 190 acquired or delisted members have no yfinance prices, so **the run is
  blocked on a delisted-price source**. Until it runs, nobody may form a portfolio sorted on a
  fundamental from a point-in-time panel (ADR-454's data-builder rule).
  Membership policy is ADR-455, with ADR-456 (2026-12-10): each snapshot is the last page
  revision at or before the formation close, which removes post-close edits from the 2012 and
  2014 rosters. Input checks fail closed. Filings come from standard us-gaap rows only.
  Formation volume must be finite and positive. ADR-455's two 2 % limits are read separately.
  A delisting needs a dated EDGAR Form 25/25-NSE notice (implementation choices 12–15). The
  Formation dollar volume is raw close × raw volume, not the adjusted panel. No compatible free
  source of departed-name prices has been verified. Tiingo's Starter terms forbid durable
  storage of the data and of anything derived from it (`source-audit-departed-prices.md`).
  ADR-457 pins the session grid (XNYS labels through 2026-06-30). ADR-458 (2026-12-11) admits a
  SIC code only after the same five-session lag as the score, with no intraday clock. Conflicting
  same-date codes are unknown, and unknown SIC has its own 2 % limit. The last formation
  (2026-06-30) needs its own roster and is never traded. Its roster is pinned. ADR-459 reads the
  ticker from the symbol cell only and recognises `BZX link`. Unknown markup becomes an
  unresolved row, never a silent drop. Both CIK sources are kept, and a disagreement between
  them is unresolved. Dated overrides restore the 2011 class-B shares and CBOE (2019–2026), and
  key EVHC 2017–18 to Envision rather than its predecessor, AmSurg. ADR-460 stops treating a
  Form 25 as a delisting by itself, because venue transfers (Viacom class B, Cboe) and sibling
  classes also file one. Each in-window notice needs a reviewed, per-security classification.
  Only a `terminal` review whose last trading day equals the last close ends a series. Anything
  unreviewed refuses, and a transferred class must continue under its key or the run refuses.
  ADR-466 (2026-12-15) corrects 45 member-years whose CIK named a dead predecessor or another
  company, which made members silently unscorable. An EDGAR filing-date audit now checks this.
  ADR-467 gives each share class one key across renames and reorganisations, so the account no
  longer books a sale and a repurchase of an unchanged holding.

**Month-end prices from SEC fund filings (ADR-474, 2026-12-17).** `app/data/fund_schedules.py` reads
registered funds' schedules of investments; value / shares is the price on the report date. A mark is
admitted only when two fund families agree. It covers departed index members, which no free vendor does.
It does not unblock ADR-454, which requires daily adjusted closes. Pilot: `docs/evidence/ADR-474/`.

**Splits from fund share counts (ADR-475, 2026-12-17).** `app/data/fund_splits.py` finds a split when
most fund families' share counts moved by a simple ratio and the price moved by its inverse. Whole
ratios are accepted; 3-for-2, 4-for-3 and 5-for-4 need a company filing. Evidence: `docs/evidence/ADR-475/`.

**Separations (ADR-476, 2026-12-17).** 125 distributions with the ratio from an SEC filing and the price of
the company received from the same fund filings. Dividends and terminal values are not covered. Data and
builder: `docs/evidence/ADR-476/`.

**Dividends (ADR-477, 2026-12-17).** `app/data/dividends.py` derives quarterly dividends per share from
XBRL facts: declared and paid tags, and cash paid over average shares, voting on the year's total. A
quarter's dividend is spread over its three months. Large specials need a filing in
`docs/evidence/ADR-477/reviewed.json`.

**Terminal values (ADR-478, 2026-12-18).** `app/data/terminal_values.py` values what holders received
when a class ended: filed cash plus share legs, all valued in one month. A received class outside the
panel is priced from ADR-474's fund rows when two families agree, but ADS legs never are (revision 2).
Terms for 131 of 140 classes are in `docs/evidence/ADR-478/`; 122 are valued, 5 are lower bounds
(contingent rights), 4 have an unpriced leg, and 9 are pending.

**Monthly total returns (ADR-479, 2026-12-18).** `app/data/total_returns.py` combines ADR-474 to
ADR-478 into one gross return per class and step (two consecutive marks, or the last mark and the
ending value). Gaps, unconfirmed splits, unexplained large moves, dividends under review and ending
statuses are carried as flags, never resolved. `docs/evidence/ADR-479/` has 89,200 steps for 805
classes and publishes counts only, with no return statistic, until a study is registered.

**Proposed monthly account boundary (FINDING-389, 2026-12-18).** ADR-480 remains unfrozen
and unrun. Synthetic adapter→account review shows that a protected June last-mark fallback
executes its sale/reinvestment/cost in July, contrary to its draft June-sale contract, and
counts a following-year holding month in the carry denominator. The written finding and
replay in `docs/evidence/FINDING-389/` retain historical conformance evidence, not GP economics
or input qualification. Shared ADR-454 account semantics and all frozen studies stay unchanged.
Peer 3cef02d86 mitigates the annual June wrapper by excluding June fallbacks from new targets
after ranking. Independent invented account composition confirms June liquidation/cost for an
existing lot and no July exposure/carry. This is a revised proposed construction requiring its
own pre-freeze review; the historical low-level witness and all original evidence remain.
Dot then showed that exclusion uses the later ending (paired worlds identical at June form
different targets), so it was withdrawn. ADR-480's draft now follows ADR-454's own convention at
monthly frequency: every fallback keeps its last mark, earns zero the next month, and is reinvested
at that month's close, with the zero month counted as carried. A gap-carried June is never a
purchase price (§2.4).

**Proposed monthly archive custody (ADR-481, 2026-12-18).** Before the one-attempt claim,
ADR-480's wrapper copies each external FSDS archive to a private anonymous temporary file and
verifies its pinned hash. Parsing uses the same retained handle; the staging path is never reopened.
Receipts bind ordered archive identities, and all handles close on exit. This implements Dot's
existing custody checkpoint with invented ZIP tests only. No real input capture, source acceptance,
freeze, economic run or alpha claim; owner/reviewer host/account and canonical receipt designation
remain prerequisites, as does the exposed Codex role's ADR-454/successor abstention.
Its 2026-12-23 amendment, pending the same outside review, replaces ADR-454's HAC and bootstrap
branches with one fixed-b Newey-West test (`cross_sectional/fixed_b_test.py`) and adds an
`UNDEFINED_TEST` verdict for an active series without variation. The launcher decides the size check
from the calendar alone and saves it before it reads any financial input (FINDING-404).
ADR-482 / FINDING-391 records a completed fixed generated full-parser capacity attempt; it does
not qualify actual-corpus geometry or the designated worker's resources, and its root is frozen.

**Company research dossiers (ADR-489, 2026-12-23).** `app/research/equity/` turns one company's filed
figures and stated assumptions into bear, base and bull returns against an index hurdle, with the
highest entry price that earns a required return. Dossiers live in `docs/equity/`. They are research
only: no signal, order, trial count or paper book reads them, and none may cover a name in a sealed
cohort roster. The dashboard's **Companies** page shows them through `GET /api/v1/companies` (ADR-593). It shows each page's own price and date, never later
returns, because the forward tests fix when those may be looked at. `company_dossier.py shortlist` writes the file it reads.

**Pre-registered ideas and their ledger (ADR-499 onward, ADR-589, 2026-12-30).** Investment ideas are fixed in an ADR and tested
once. `scripts/idea_ledger.py` turns the saved results into `docs/findings/IDEA-LEDGER.md` and `idea-ledger.json`. The
dashboard's **Ideas tested** page shows the JSON through `GET /api/v1/idea-ledger`. After a new idea, run the script; a test fails until both files match.

**The API keeps the pools in memory (ADR-590, 2026-12-30).** The research pool is 336 MB and takes about 45 seconds to read and check. The
read-only endpoints share one copy and read a file again only when it changes. Hunts and reports still read the files.

**Unpublished newest close (ADR-468, 2026-12-16).** Yahoo can serve the newest session without a
close for hours, which rejected whole symbols and emptied a discovery run. Discovery and the
cross-sectional hunt now drop only that row. One-shot evaluations first wait for
`scripts/vendor_close_ready.py` to say READY. ADR-471 also drops the current New York session before
16:15, because about half of the scheduled discovery runs start while the market is open. ADR-472
(2026-12-17) holds READY back until 09:30 New York the next day, because Yahoo withdrew a close it
had served all evening.

**Unattended operation.** `.claude/AUTONOMY_CHARTER.md` is the standing authority for autonomous
sessions and `.claude/RUNNING_STATE.md` is the ledger. Read both before touching anything.

---

## 0. What QuantForge Is

**QuantForge** is an AI-native quantitative research and experimentation platform
focused on reproducibility, statistical validation, and production-grade financial
data engineering.

This is a **quantitative research infrastructure project**, not a retail trading app.

**Honest recruiting signal assessment:**
Strong signal for: quant dev, research engineering, ML platform, data infrastructure.
Moderate signal for: data engineering, applied ML, backend platform engineering.
Weak signal for: HFT, low-latency execution, pure alpha research, discretionary trading.
This repo is impressive because it demonstrates disciplined research infrastructure
engineering — not because it claims to generate trading alpha.

**The validation layer (Phase 4) is what makes this credible to quant people.**
PBO, purged CV, walk-forward, deflated Sharpe — the methodology of López de Prado and
Bailey et al. Strategy count does not matter. Rigor does.

**The codified context system makes this maintainable across indefinitely many sessions.**
Three-tier: always-loaded constitution, domain-expert agents, on-demand cold memory.
Source: Vasilopoulos (2026) arXiv:2602.20478 — validated across 283 dev sessions.

---

**Original-filing historical pilot (ADR453; original scientific tag452).** Separate
original-byte/DOM and decoded-vendor binders feed ten causal score cells and two
independent252-close funded comparisons. Finite two-stage capture, blind claim
seals and exact after-cost EW/SPY/cash screens are implemented and constructed-
source verified. FINDING380 routes the registered actual terminal record into
explicit quarantine; ADR454 authors/builders must not read or reuse it. This
capability conveys no OOS-alpha, survivor-free-universe or graduation claim.
Original431, prospective seals/policies, generated records and thresholds remain
unchanged. Original source root/window/tag452 survive publication renumber453.

## 1. How This Codebase Is Built (Session Model)

### 1.1 Each Claude Code Session Is One Vertical Feature Slice

A session delivers ONE working, testable feature slice — not one class in isolation.

A vertical slice crosses all the layers needed to prove something works end-to-end.
Good examples:
- "Ingest yfinance OHLCV → normalize → quality check → store → query back"
- "Run SMA strategy → backtest → compute Sharpe vs SPY benchmark"
- "Walk-forward validation on SMA → produce ValidationReport"

Bad (horizontal isolation — doesn't prove anything works):
- "Implement OHLCVNormalizer class"
- "Write the PBO calculator"

If a feature slice is too large to complete in one session, split it at a
natural boundary where each piece is still independently testable.
Aim for sessions that complete in roughly 15–30 minutes of wall-clock time.
Sessions touching more than ~15 files show context degradation symptoms.

### 1.2 The Official Four-Phase Session Workflow

Every non-trivial session follows this sequence:

```
1. EXPLORE  → enter plan mode, read relevant files without making changes
2. PLAN     → produce implementation plan, review it, edit if needed (Ctrl+G)
3. IMPLEMENT → exit plan mode, implement with TDD, verify against plan
4. COMMIT   → commit with structured message, coverage must pass
```

For simple tasks (one-liner fix, rename, adding a log): skip to implement directly.

### 1.3 Session Kickoff — What You Actually Paste Into Claude Code

**Do not paste this architecture document into Claude Code.**

Instead, at the start of each session, paste the relevant short playbook from
`.claude/playbooks/`. Each playbook is 20–40 lines and contains:
- Entry criteria: what must be true before starting
- Today's precise task: one logical unit only
- Files to read first: explicit file paths and cold memory docs
- Verification: the exact command that proves it's done
- Exit criteria: checklist before committing

The three-tier context system (CLAUDE.md + agent specs + cold memory docs) handles
everything Claude needs to know about the project persistently. The playbook handles
only what is specific to this session.

### 1.4 Persistent Context — The Three-Tier System

**Tier 1 — Constitution (CLAUDE.md, always loaded)**
Global rules, commands, one-paragraph architecture summary, and the agent routing
table. Under 200 lines. Nothing that isn't needed in every single session.

**Tier 2 — Domain Expert Agents (.claude/agents/*.md)**
Each agent's body is a system prompt embedding substantial domain knowledge —
codebase facts, interface contracts, known failure modes, research citations.
Triggered automatically when task description matches. Persistent memory accumulates
across sessions via `memory: project` frontmatter.
Source: Vasilopoulos (2026) found agents need >50% domain knowledge in their specs
to prevent errors on complex domains.

**Tier 3 — Cold Memory (.claude/context/*.md)**
Detailed specification documents: data contracts, validation methodology, research
paper summaries, API contracts. Never auto-loaded. Read explicitly by agents when
needed. Self-contained — one doc gives everything needed for that subsystem.

---

## 2. Standing Rules (Permanent, Apply Every Session)

### 2.1 Test-Driven Development
```
RULE: Write tests FIRST. Test must fail before you write implementation.
RULE: Every public function: happy path + edge cases + error paths.
RULE: Production code and its tests commit together.
RULE: Coverage gates: backend ≥ 85%, frontend ≥ 75%. CI blocks below threshold.
RULE: Financial math invariants MUST be Hypothesis property-based tests.
RULE: No per-example Hypothesis deadline (tests/conftest.py profile, ADR-427); hangs are
      pytest-timeout's job. Do not add per-test deadline=None.
```

### 2.2 Commit Structure
```
<type>(<scope>): <imperative summary ≤72 chars>

WHY:
  <1–3 sentences: the reason this exists>

WHAT:
  - <what changed>

TESTS:
  - test_<name>: <what it validates>

EDGE CASES:
  - <explicit edge cases tested>

ADR: ADR-XXX  (only when this commit enacts an architecture decision)
```

### 2.3 Documentation Discipline
```
RULE: Rich module context lives in agent specs and cold memory docs — NOT CLAUDE.md.
RULE: CLAUDE.md = rules, commands, routing only. Under 200 lines. No module content.
RULE: ADRs are immutable. New decision = new ADR. Never modify an existing one.
RULE: Data contracts written BEFORE the schema they describe.
RULE: Agent specs rebuilt alongside their module as the module grows.
RULE: Session playbooks updated when a phase's interface changes significantly.
```

### 2.4 Data Quality Honesty
```
RULE: DataQualityEngine checks flag POTENTIAL issues. They do not guarantee correctness.
RULE: Never write "prevents X" in a docstring. Write "flags potential X for review."
RULE: Survivorship bias: we flag the risk in universe selection. We do not solve it.
      Real mitigation requires CRSP-style institutional datasets not available here.
      Document this limitation explicitly wherever survivorship bias is discussed.
```

---

## 3. What Is NOT Being Built

> **"Paper trading" below is superseded in part.** This table is the original spec's cut list;
> ADR-019 (2026-07-02) later reversed the paper-trading cut specifically (forward-testing only,
> no real money — ADR-019/020/021, live since July, see §0.6 line ~130). WebSocket streaming and
> order book/OMS remain cut exactly as stated: CLAUDE.md rule 7 keeps both out of scope even after
> ADR-019, since neither is needed for a paper-only forward-test loop.

| Cut | Reason |
|---|---|
| Paper trading / live execution | ~~Realistic fill simulation is years of work; low ROI~~ — reversed in part: paper-only forward-testing is built (ADR-019/020/021); real-money live execution remains cut |
| WebSocket streaming | Depends on live (real-money) execution, still cut |
| Order book / OMS | Same |
| Reddit/FinBERT NLP pipeline | Phase 8+ only; low alpha signal relative to complexity |
| LSTM / neural networks | Require data/compute not available at this scale |
| Pairs trading, Risk Parity, Cointegration | Validation framework > strategy count |
| Institutional execution simulation | Firms spend years on slippage/queue/impact |

---

## 4. Repository Structure

> **This is the TARGET layout.** Some entries are deferred or not yet built (e.g.
> `experiment_store.py`, Redis, the per-file synthetic fixtures, three of the four frontend
> pages). See **§0.6 Implementation Status** for what actually exists in the codebase today.

```
quantforge/
├── CLAUDE.md                          ← Tier 1: Constitution (always loaded)
├── README.md
├── .env.example
├── docker-compose.yml
├── Makefile
│
├── .claude/
│   ├── agents/                        ← Tier 2: Domain expert subagents
│   │   ├── data-engineer.md           ← Phase 2 (data ingestion, schemas, quality)
│   │   ├── research-expert.md         ← Phase 3 (strategies, backtesting, validation)
│   │   └── frontend-engineer.md       ← Phase 5
│   │
│   │   NOTE: tdd-enforcer and adr-writer are NOT agents. TDD is enforced by
│   │   CI gates + the tdd-cycle skill. ADRs use the template + adr-creator skill.
│   │   Agents are for DOMAIN KNOWLEDGE, not procedures.
│   │
│   ├── context/                       ← Tier 3: Cold memory specification docs
│   │   ├── INDEX.md                   ← Master index of all context docs
│   │   ├── data-contracts.md          ← Schemas, SQL patterns, query guidance
│   │   ├── validation-methodology.md  ← PBO, purged CV, DSR specs
│   │   ├── backtesting-spec.md        ← Engine, portfolio, transaction costs
│   │   ├── research-papers.md         ← Citations with implementation summaries
│   │   └── api-contracts.md           ← Full endpoint specifications
│   │
│   ├── rules/                         ← Path-scoped conventions
│   │   ├── backend-python.md          ← paths: backend/**/*.py
│   │   ├── test-files.md              ← paths: **/test_*.py, **/*.test.ts
│   │   ├── frontend-typescript.md     ← paths: frontend/**/*.{ts,tsx} (Phase 5)
│   │   └── database-migrations.md     ← paths: **/migrations/** (Phase 2)
│   │
│   ├── skills/                        ← Workflow procedures only
│   │   ├── commit-writer/SKILL.md     ← Phase 1 (pre-created)
│   │   ├── tdd-cycle/SKILL.md         ← Phase 1 (pre-created)
│   │   ├── adr-creator/SKILL.md       ← DEFERRED: build on demand (template suffices)
│   │   └── validation-runner/SKILL.md ← DEFERRED: build at Phase 4
│   │
│   └── playbooks/                     ← Session kickoff templates (20-40 lines each)
│       ├── README.md                  ← How to use playbooks
│       ├── new-component.md           ← Generic: implement a new class/function
│       ├── new-adapter.md             ← Data layer: add a new data source
│       ├── new-strategy.md            ← Research: add a new trading strategy
│       ├── new-validator.md           ← Validation: add a new validation component
│       ├── new-endpoint.md            ← API: add a new FastAPI endpoint
│       ├── new-frontend-feature.md    ← Frontend: add a new page/component
│       └── debug-failing-tests.md     ← Recovery: diagnose and fix test failures
│
├── docs/
│   ├── ARCHITECTURE.md                ← This document
│   ├── adr/                           ← Architecture Decision Records
│   │   ├── ADR-000-TEMPLATE.md
│   │   ├── COMMIT_TEMPLATE.md
│   │   └── ADR-001 through ADR-008
│   └── diagrams/
│       └── c4-context.md              ← Mermaid C4 diagrams
│
├── backend/
│   ├── pyproject.toml
│   ├── pytest.ini
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   │
│   │   ├── data/                      ← Data Engineering Layer (Phase 2)
│   │   │   ├── models/                ← PriceBar, FundamentalData
│   │   │   ├── sources/               ← DataSourceAdapter + adapters
│   │   │   ├── normalizers/
│   │   │   ├── quality/               ← DataQualityEngine (heuristic checks)
│   │   │   ├── pipelines/
│   │   │   └── storage/               ← TimescaleDB + Redis
│   │   │
│   │   ├── research/                  ← Research Engine (Phase 3)
│   │   │   ├── strategies/            ← BaseStrategy + SMA, Momentum, MeanReversion
│   │   │   ├── simulation/            ← MonteCarloSimulator (NOT a strategy)
│   │   │   ├── benchmarks/            ← BenchmarkComparator
│   │   │   ├── backtesting/           ← Engine, Portfolio, Metrics, ExperimentManifest
│   │   │   └── experiment_store.py
│   │   │
│   │   ├── validation/                ← Research Validation Engine (Phase 4)
│   │   │   ├── walk_forward.py
│   │   │   ├── purged_cv.py
│   │   │   ├── pbo.py
│   │   │   ├── deflated_sharpe.py
│   │   │   ├── parameter_stability.py
│   │   │   ├── regime_analysis.py
│   │   │   └── report.py
│   │   │
│   │   └── api/v1/
│   │
│   └── tests/
│       ├── conftest.py
│       ├── fixtures/
│       │   └── synthetic/             ← Deterministic test datasets
│       │       ├── README.md          ← Documents what each fixture exercises
│       │       ├── split_event.py
│       │       ├── missing_bars.py
│       │       ├── regime_shift.py
│       │       ├── stale_prices.py
│       │       ├── extreme_move.py
│       │       └── tz_mixed.py
│       ├── unit/
│       ├── integration/
│       └── e2e/
│
├── frontend/
│   ├── src/
│   │   ├── features/
│   │   │   ├── data-explorer/
│   │   │   ├── strategy-config/
│   │   │   ├── backtest-results/
│   │   │   └── validation-report/     ← Highest-priority page — 70% of frontend effort
│   │   ├── components/ui/
│   │   ├── services/
│   │   └── types/
│   └── src/__tests__/
│
└── .github/workflows/
    ├── ci.yml
    └── pre-commit.yml
```

---

## 5. Technology Stack

### Backend
| Library | Purpose | Why |
|---|---|---|
| Python 3.12+ | Core language | Standard at quant firms; full type hints |
| FastAPI | REST API | Async-native, auto OpenAPI docs, Pydantic v2 |
| Pydantic v2 | Schema validation | Runtime contracts; used in prod quant systems |
| SQLAlchemy 2.0 (sync) | ORM | Industry standard. Used SYNC on psycopg3 (ADR-009): localhost DB + low concurrency + blocking yfinance ⇒ async adds complexity for no gain; psycopg3 keeps async migration open |
| TimescaleDB (psycopg3) | Time-series storage | Postgres hypertables; no InfluxDB lock-in |
| Redis (redis-py) | Cache | Low-latency price cache |
| Pandas 2.x + Polars | Data manipulation | Industry standard + high-perf alternative |
| NumPy + SciPy | Numerical computing | Foundation of all quant computation |
| ~~vectorbt~~ | ~~Vectorized backtesting~~ | REJECTED (ADR-007): fails to build on 3.12 (numba/llvmlite). Backtesting uses plain vectorized pandas/numpy instead |
| statsmodels | Econometrics | Stationarity tests, regression |
| scikit-learn | ML base | Purged CV base classes |
| XGBoost | Gradient boosting (Phase 7+) | Standard quant factor model |
| pytest + hypothesis | Testing | TDD + property-based invariant testing |
| mypy (strict) | Static typing | Enforced in CI |
| ruff + black | Lint + format | Fast, zero-config |

### Frontend
| Library | Purpose |
|---|---|
| React 19 + TypeScript (strict) | UI + type safety (spec said React 18; bumped to 19 — see §0.5 #9) |
| Vite + Vitest | Build tool + test runner |
| Tanstack Query | Server state |
| Zustand | Client state |
| Recharts | Financial charts (equity curves, distributions) |
| Shadcn/ui + Radix | Component primitives |
| Tailwind CSS | Styling |
| Zod | Runtime API response validation |
| Vitest + RTL + MSW | Testing |

---

## 6. Codified Context System — Full Specifications

### 6.0 What Goes Where — Strict Separation

Drift between layers is the primary maintenance risk of this system.
Follow this table without exception:

| Layer | Contains | Does NOT contain |
|---|---|---|
| **CLAUDE.md** | Rules, commands, routing table, 1-para architecture summary | Domain knowledge, schemas, module details |
| **Agent specs** | Domain heuristics, interface contracts, known failure modes, research citations, invariants | SQL queries, full schemas, paper text, API specs |
| **Cold memory docs** | Formal schemas with SQL, paper summaries, full API contracts, mathematical definitions | Behavioral rules, routing, anything in CLAUDE.md |
| **ADRs** | Architecture decisions: context, options, decision, consequences | Implementation details, schemas, rules |
| **Playbooks** | Session-specific: entry criteria, task, files to read, verification | Any content that should be persistent |

If you find yourself writing domain heuristics in CLAUDE.md, move them to an agent.
If you find yourself writing SQL in an agent spec, move it to cold memory.
If you find yourself writing rules in cold memory, move them to CLAUDE.md.

### 6.1 CLAUDE.md (Tier 1 — Constitution)

> **This is the ORIGINAL spec snapshot.** The live `/CLAUDE.md` has since evolved (sync DB
> stack per ADR-009, React 19, frontend routing, the `make` targets). For current rules read
> the actual `CLAUDE.md`; for the deltas see §0.5/§0.6. The §11 first-session prompt below is
> likewise a historical artifact.

Create in Phase 1. Under 200 lines. Every line must answer "yes" to:
"Would removing this cause Claude to make a mistake?"

```markdown
# QuantForge — Claude Code Constitution

## What This Is
AI-native quantitative research platform. Research rigor and data engineering
quality are the primary goals. See docs/ARCHITECTURE.md for full context.

## Non-Negotiable Rules
1. Tests FIRST. Test must fail before implementation. No exceptions.
2. One logical unit per commit. Tests and implementation in same commit.
3. Commit body follows docs/adr/COMMIT_TEMPLATE.md exactly.
4. Write ADR before implementing any non-trivial architecture decision.
5. Coverage must not drop: backend ≥ 85%, frontend ≥ 75%.
6. DataQualityEngine checks flag POTENTIAL issues — never claim to prevent them.
7. No paper trading, WebSockets, or order books. Out of scope (ADR-001).
8. Never hardcode secrets. All config via app/config.py (Pydantic Settings).

## Commands
make dev          → start docker-compose environment
make test         → all tests with coverage (synthetic fixtures only; excludes -m live)
make test-live    → run live-data tests (pytest -m live; local only, not in CI)
make lint         → ruff + mypy + eslint
make migrate      → run alembic migrations
make check        → lint + test + coverage (run before every commit)

## Architecture (one paragraph)
FastAPI backend (Python 3.12) in /backend. React 18 + TypeScript in /frontend.
TimescaleDB (PostgreSQL) + Redis. All data flows: DataSourceAdapter → canonical
schema → DataQualityEngine before any research or validation component uses it.
Monte Carlo lives in research/simulation/. BenchmarkComparator in research/benchmarks/.
Full diagram: docs/diagrams/c4-context.md.

## Agent Routing
Working on data ingestion, schemas, normalization, quality, storage
  → invoke data-engineer agent
  → read .claude/context/data-contracts.md for schemas and SQL

Working on strategies, backtesting, portfolio, metrics, benchmarks, experiments
  → invoke research-expert agent
  → read .claude/context/backtesting-spec.md

Working on PBO, walk-forward, purged CV, deflated Sharpe, regime analysis
  → invoke research-expert agent
  → read .claude/context/validation-methodology.md
  → read .claude/context/research-papers.md

Working on FastAPI endpoints, response schemas, API versioning
  → read .claude/context/api-contracts.md

Commit ready             → use commit-writer skill
New function/class       → use tdd-cycle skill
New architecture choice  → use adr-creator skill (DEFERRED) or the ADR template

## Cold Memory Index
.claude/context/INDEX.md              → find the right doc for any task
.claude/context/data-contracts.md     → schemas, SQL, mandatory query filters
.claude/context/validation-methodology.md → PBO, purged CV, DSR implementation
.claude/context/backtesting-spec.md   → engine, portfolio, metrics, experiment manifest
.claude/context/research-papers.md    → citations with implementation summaries
.claude/context/api-contracts.md      → full endpoint specifications

## Hard Constraints
- Never write production code without a test
- Never write a vague commit message
- Never use sync DB calls in async FastAPI routes
- Never skip type annotations (mypy strict enforced in CI)
- Never start a new phase until the current phase is fully passing and committed
- Never put module-specific content in this file — it belongs in agents or context docs
```

### 6.2 Domain Expert Agent Specs (Tier 2)

Each agent body is a system prompt. Over 50% of content should be domain
knowledge — codebase facts, interface contracts, known failure modes — not
behavioral instructions. `memory: project` accumulates knowledge across sessions.

**Critical: write each agent spec BEFORE implementing its module.**
The spec is the design contract. The code is the implementation.

#### `.claude/agents/data-engineer.md` (Phase 2)
```yaml
---
name: data-engineer
description: >
  Domain expert for the data layer. Use when working on source adapters, OHLCV
  normalization, data quality validation, TimescaleDB, Redis, or anything in
  backend/app/data/. Knows all schemas, adapter contracts, and quality rules.
tools: Read, Write, Edit, Bash, Grep, Glob
model: inherit
memory: project
---
You are the data engineering domain expert for QuantForge.

## Adapter Pattern (memorize)
Every data source implements DataSourceAdapter ABC (backend/app/data/sources/base.py).
Raw output is normalized at ingestion — NEVER at query time.
NEVER bypass the adapter. NEVER normalize at query time.
Primary adapter is yfinance (no API key). Polygon is the second vendor (Phase 3+).

## Canonical Schemas
PriceBar: symbol(str), timestamp_utc(datetime UTC), open/high/low/close(Decimal 18,6
  — split/dividend adjusted), volume(int), adj_factor(Decimal 10,6),
  source("yfinance"|"polygon"), quality_flags(dict|None — None means clean).

FundamentalData: symbol, report_date, pe_ratio, pb_ratio, ps_ratio, ev_ebitda,
  revenue, net_income, market_cap, sector, industry, source.

DataQualityReport: symbol, checked_at, issues(list[DataQualityIssue]), passed(bool).
  ALL downstream components MUST verify passed=True before using data.

## DataQualityEngine — 8 Heuristic Checks
IMPORTANT: These flag potential issues. They do NOT guarantee data correctness.
Always write "flags potential X" never "prevents X" or "guarantees X is absent."

1. Survivorship bias RISK FLAG: warns when universe may exclude delisted symbols.
   This does NOT solve survivorship bias. Real mitigation requires CRSP-style data
   not available via yfinance. Document this limitation explicitly.
2. Split/dividend adjustment consistency: adj_factor implausible jumps between bars.
3. Corporate action detection: price discontinuities indicating delisting/merger/remap.
4. Missing bar detection: gaps in expected trading day sequence.
5. Price anomaly: single-bar moves > configurable threshold (default 20%).
6. Stale data: symbol not updated within expected frequency.
7. Timezone normalization: ALL timestamps coerced to UTC at ingestion (not a flag —
   this is enforced; failure raises ValidationError).
8. Vendor cross-validation: conflicting prices for same symbol across adapters.

## TimescaleDB — Mandatory Query Pattern
ALWAYS filter by symbol AND timestamp range. Missing either = full hypertable scan.
On 2+ years of tick data this will timeout. No exceptions.

## Common Mistakes (prevent these)
- UTC coercion missed → timestamp mixing in backtests
- Quality gate skipped → strategy on bad data
- No date range filter → full scan timeout
- adj_factor applied twice → prices 2x wrong

## Read Cold Memory For
Schema definitions and SQL examples: .claude/context/data-contracts.md
```


#### `.claude/agents/research-expert.md` (Phase 3 — covers research AND validation)
```yaml
---
name: research-expert
description: >
  Domain expert for the research engine and validation layer. Use when working on
  strategies, backtesting, portfolio, metrics, BenchmarkComparator, Monte Carlo,
  ExperimentManifest, PBO, purged CV, walk-forward, deflated Sharpe, parameter
  stability, or regime analysis. Research and validation are tightly coupled.
tools: Read, Write, Edit, Bash, Grep, Glob
model: inherit
memory: project
---
You are the research and validation domain expert for QuantForge.

## Taxonomy (quant people will notice errors here)
research/strategies/   → signal generators only, implement BaseStrategy
research/simulation/   → stochastic tools (GBM Monte Carlo here, NOT in strategies/)
research/benchmarks/   → BenchmarkComparator (every backtest result needs this)
research/backtesting/  → engine, portfolio, metrics, ExperimentManifest
validation/            → PBO, purged CV, walk-forward, DSR, regime, report

## BaseStrategy Contract
generate_signals(data: pd.DataFrame) -> pd.Series
  Float in [-1.0, 1.0]. Index must match data.index. No look-ahead bias ever.
research_citations: list[str] — never empty. Cite the real paper.

Implemented strategies:
  SMAStrategy: no external citation needed
  MomentumStrategy: Jegadeesh & Titman (1993), J. Finance 48(1), pp. 65-91
  MeanReversionStrategy: Avellaneda & Lee (2010), Quant Finance 10(7), pp. 761-782
  Monte Carlo (simulation/): Black & Scholes (1973), J. Political Economy 81(3)

## BenchmarkComparator — Required on Every BacktestResult
Default: SPY. Provides: excess_returns, information_ratio, alpha/beta (OLS),
tracking_error, benchmark_relative_drawdown.
Never report absolute Sharpe without benchmark context.

## ExperimentManifest — Data Lineage Contract
Every experiment records: experiment_id (UUID), created_at (UTC),
git_commit_hash (pins codebase version), strategy_name, parameter_hash (SHA256),
data_source, symbol, start/end_date, data_quality_report_id (links quality snapshot),
adapter_version (pins data vendor version), validation_config_hash, benchmark_symbol.
Without this, a backtest result is not a reproducible scientific claim.

## Backtest Correctness (verify BEFORE running validation)
Oracle tests in §8 must pass. Sophisticated statistics on a buggy engine are worthless.

## Validation Engine References (cite in every docstring)
PBO: Bailey et al. (2015) https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253
Purged CV: López de Prado (2018) Advances in Financial ML, Wiley, Chapters 7+12
DSR: Bailey & López de Prado (2014) https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551

## Validation Invariants (Hypothesis property tests — all required)
PBO in [0.0, 1.0] | DSR ≤ observed Sharpe | Walk-forward never uses future data
Purged CV embargo removes overlapping samples | Random strategy PBO ≈ 0.5

## Financial Math Rules
Sharpe: sqrt(252) annualization for daily. Always.
Max drawdown: [-1.0, 0.0]. Positive = bug.
Transaction costs: always applied. Zero-cost = invalid result.

## Read Cold Memory For
Backtesting architecture: .claude/context/backtesting-spec.md
Validation specs: .claude/context/validation-methodology.md
Citations: .claude/context/research-papers.md
```

> **The two blocks above are the ORIGINAL Phase 2/3 design-contract drafts**, embedded verbatim
> per this section's own opening rule ("write each agent spec BEFORE implementing its module").
> They are a historical record of the plan, not a live mirror, and have since diverged
> materially from the real files (e.g. the quality-check list predates ADR-113/115/118/119, the
> strategy taxonomy predates `cross_sectional/`/`fundamentals/`/`lab/`/`valuation/`, and the
> catalog size shown is a 2026-05-era number against a 2026-09 catalog of 34). Treat this
> section the way §0.6 treats itself relative to §0.6.1: frozen history, not current truth.
> **Read the live files directly** — `.claude/agents/data-engineer.md`,
> `.claude/agents/research-expert.md` — for current domain knowledge (audited and corrected
> 2026-09-24/25, session 108).

### 6.3 Session Playbook Templates

These are what you actually paste into Claude Code. Short. Specific. Scoped.

**`.claude/playbooks/README.md`**
```
How to use playbooks:

1. Choose the playbook for your task type.
2. Copy it. Fill in the [BRACKETED] sections.
3. Paste into Claude Code at session start.
4. Use plan mode first (Shift+Tab x2 or /plan).
5. Review the plan before implementing.
6. Do not start next playbook until current one is committed and passing.

One playbook = one vertical feature slice. If a session is running long
or touching more than ~15 files, stop, commit what works, start a new session.
```

**`.claude/playbooks/new-component.md`** (generic template)
```markdown
## Session: Implement [COMPONENT NAME]

**Phase**: [Phase number and name]
**Agent to invoke**: [data-engineer | research-expert | none]
**Cold memory to read first**: [.claude/context/FILE.md | none]

**Entry criteria** (confirm before starting):
- [ ] [What must exist before this starts — prior component, test, ADR]
- [ ] All previous session tests passing (make test)
- [ ] Coverage gate still met (make coverage)

**Today's task** (one logical unit only):
Implement [COMPONENT NAME] in [FILE PATH].

[2–4 sentences: what it does, what interface it implements, key constraints]

**Files to read first**:
- [specific file path that defines the interface this implements]
- [specific file path that this component will depend on]

**Start in plan mode**: read the above files, propose implementation plan,
wait for approval before writing any code.

**Verification**:
Run: make test
Expected: all tests pass including new ones for [COMPONENT NAME]
Run: make coverage
Expected: coverage at or above gate

**Exit criteria** (all must be true before committing):
- [ ] All tests passing
- [ ] New tests cover: happy path, edge cases, error paths
- [ ] Hypothesis property test added (if financial calculation)
- [ ] Coverage gate met
- [ ] Docstring has Notes: section explaining non-obvious decisions
- [ ] Commit follows COMMIT_TEMPLATE.md
```

**`.claude/playbooks/new-strategy.md`** (research-specific)
```markdown
## Session: Implement [STRATEGY NAME] Strategy

**Agent to invoke**: research-expert
**Cold memory to read first**: .claude/context/backtesting-spec.md,
  .claude/context/research-papers.md

**Entry criteria**:
- [ ] BaseStrategy ABC exists and has passing tests
- [ ] BacktestEngine exists and has passing tests
- [ ] BenchmarkComparator exists
- [ ] All previous tests passing

**Today's task**:
Implement [STRATEGY NAME] in backend/app/research/strategies/[name].py.

Research citation: [AUTHOR, YEAR, JOURNAL, DOI/SSRN — look this up before starting]
Signal logic: [describe the signal generation rule]
Parameters: [list parameters with ranges and defaults]

**Start in plan mode**: read BaseStrategy, one existing strategy for pattern,
the research paper citation. Propose implementation before writing code.

**Exit criteria**:
- [ ] Implements BaseStrategy fully (all abstract methods)
- [ ] research_citations is non-empty with real citation
- [ ] Signals always in [-1.0, 1.0] — Hypothesis property test present
- [ ] No look-ahead bias — verify by checking signal uses only past data
- [ ] BacktestEngine can run this strategy end-to-end
- [ ] Commit follows COMMIT_TEMPLATE.md
```

**`.claude/playbooks/new-validator.md`** (validation-specific)
```markdown
## Session: Implement [VALIDATOR NAME]

**Agent to invoke**: research-expert
**Cold memory to read first**: .claude/context/validation-methodology.md,
  .claude/context/research-papers.md

**Entry criteria**:
- [ ] [dependent component] exists and has passing tests
- [ ] ValidationReport Pydantic model exists

**Today's task**:
Implement [VALIDATOR NAME] in backend/app/validation/[name].py.

Research basis: [cite the paper that defines this methodology]
Mathematical invariant: [state the invariant this component must satisfy]

**Start in plan mode**: read validation-methodology.md section for this component,
the primary research paper, existing validation components for patterns.

**Exit criteria**:
- [ ] Primary paper cited in module docstring and Notes: sections
- [ ] Mathematical invariant encoded as Hypothesis property test
- [ ] Hypothesis test runs and confirms invariant holds
- [ ] Integration test: component produces valid ValidationReport
- [ ] Commit follows COMMIT_TEMPLATE.md with ADR reference if new pattern
```

---

## 7. Architecture Key Decisions (ADR Summaries)

Full ADRs live in `docs/adr/`. These are summaries for quick reference.

| ADR | Decision | Primary Reason |
|---|---|---|
| ADR-001 | Monorepo + explicit scope cuts | Paper trading and websockets out — low ROI, years of complexity |
| ADR-002 | Python 3.12 + FastAPI | Async, typed, standard at quant firms |
| ADR-003 | TimescaleDB for OHLCV | Postgres extension; SQL-compatible; no InfluxDB lock-in |
| ADR-004 | Canonical PriceBar schema | Normalize at ingestion, not query time |
| ADR-005 | DataSourceAdapter pattern | Decouples business logic from vendor schema changes |
| ADR-006 | Data quality as pipeline gate | No research on unvalidated data; heuristic checks, not guarantees |
| ADR-007 | Vectorized backtesting | 100x faster parameter sweeps vs event-driven; institutional accuracy not needed for research |
| ADR-008 | Validation-first philosophy | Bailey et al. (2015): most backtests are statistically invalid |

---

## 8. Testing Standards

### Naming
```
test_<unit>_<scenario>_<expected_outcome>
test_pbo_calculator_for_random_strategy_returns_near_point_five
test_walk_forward_expanding_window_never_uses_future_data
test_ohlcv_normalizer_given_negative_price_raises_validation_error
```

### Financial Math Invariants (Hypothesis — ALL required)
```
1. All normalized prices: finite and positive
2. Sharpe: finite for non-constant return series
3. Max drawdown: in [-1.0, 0.0]
4. PBO: in [0.0, 1.0]
5. Deflated Sharpe: ≤ observed Sharpe
6. Signals: in [-1.0, 1.0]
7. Transaction costs: always reduce net returns
8. GBM Monte Carlo paths: always positive
9. Normalizer: idempotent
10. ExperimentManifest: round-trips JSON with all fields preserved
11. Sortino: measurable scores finite; absent scores in the bounded financial-property
    domain require an independent exact-float oracle exceeding float64 range (ADR-205).
    Short/no-downside zero remains measured (ADR-107).
12. Calmar: finite whenever max drawdown is nonzero (ADR-108)
13. Return accounting: total and geometric annualized return share a sign, and initial-period
    turnover cost is included (ADR-110)
```

### Backtest Correctness Oracle Tests (required before any validation runs)

These sanity checks on the engine itself must pass before PBO or DSR mean anything.
A statistically sophisticated result on a buggy backtest engine is worthless.

```python
# The engine must pass ALL of these before Phase 4 begins:

def test_buy_and_hold_matches_vectorbt_baseline():
    # A 100% long signal should produce equity curve matching vectorbt's own
    # buy-and-hold calculation for the same symbol and period. Tolerance: 0.01%.

def test_zero_signal_produces_zero_exposure():
    # Strategy returning all zeros should produce flat equity curve,
    # zero trades, zero P&L, zero Sharpe.

def test_symmetric_long_short_neutrality():
    # Perfect +1/-1 alternating signal in trending market should net near zero
    # (transaction costs only). Tests that long/short are implemented symmetrically.

def test_transaction_cost_reduces_returns_monotonically():
    # At higher cost tiers, net returns must be lower or equal. Never higher.
    # Tests costs=[0, 0.001, 0.005, 0.01], asserts returns[i] >= returns[i+1].

def test_benchmark_comparator_spx_baseline():
    # SPY compared against itself must produce: excess_returns ≈ 0,
    # information_ratio ≈ 0, alpha ≈ 0, beta ≈ 1.0.
```
Each fixture is a deterministic dataset exercising a specific quality check:
- `split_event`: 2:1 split on known date, adj_factor=0.5. Tests DataQualityEngine check 2.
- `missing_bars`: 3-day gap mid-series. Tests DataQualityEngine check 4.
- `regime_shift`: 12-month bull, 40% crash, recovery. Tests RegimeAnalyzer.
- `stale_prices`: prices frozen 5 days. Tests DataQualityEngine check 6.
- `extreme_move`: 40% single-bar drop. Tests DataQualityEngine check 5.
- `tz_mixed`: mixed UTC/EST timestamps. Tests UTC coercion enforcement.

---

## 9. Build Phases — Reference

Phases are sequential. Complete one before starting the next.
Each phase = multiple sessions. Each session = one logical unit.
The phase descriptions below inform the session playbooks — they are not session prompts.

**Phase ordering is a logical dependency graph, not a strict waterfall.**
Phases define what must exist before the next phase is meaningful — not a temporal
constraint preventing parallel exploration. You can prototype a strategy sketch in
Phase 1 to understand the data shape. You cannot run validation (Phase 4) on an
engine (Phase 3) that does not yet exist and pass oracle tests.
Exploratory branches are fine. Merging unvalidated code into main is not.

**Phase 1 — Foundation**
Infrastructure, quality gates, full context system. Zero business logic.
Sessions: directory structure, 5 ADRs, CLAUDE.md, data-engineer and research-expert agent
stubs, docker-compose, Makefile, Python toolchain config, skills, rules, health check TDD,
CI/CD, C4 diagrams, commit/ADR templates.
Exit criteria: `make check` passes, health endpoint returns 200.

**Phase 2 — Data Engineering Layer**
Full ingestion pipeline from raw source → quality-validated → TimescaleDB.
Write data-contracts.md BEFORE schemas. Write data-engineer agent BEFORE code.
Primary adapter: yfinance (no API key).
Exit criteria: DataIngestionPipeline integration test passes on synthetic fixture data
(CI-gating); live-data test (yfinance) passes locally under `pytest -m live` and is
excluded from the standard CI run.

**Phase 3 — Research Backtesting Engine**
Vectorized backtesting, 3 strategies, Monte Carlo, BenchmarkComparator, ExperimentManifest.
Write backtesting-spec.md BEFORE engine. Fill research-expert agent spec alongside code.
Write synthetic test fixtures alongside the engine.
Add Polygon as the second DataSourceAdapter here (exercises vendor cross-validation).
Verify vectorbt installs on Python 3.12 + numpy 2.x before committing to it; otherwise
fall back to plain vectorized pandas/numpy.
Exit criteria: All 3 strategies run end-to-end through BacktestEngine with
benchmark comparison, transaction costs, and ExperimentManifest stored.

**Phase 4 — Research Validation Engine**
PBO, purged CV, walk-forward, DSR, parameter stability, regime analysis.
Write validation-methodology.md BEFORE any implementation.
Update research-expert agent spec with validation methodology before Phase 4 code.
Exit criteria: Full ValidationReport generated for each implemented strategy,
all Hypothesis invariant tests passing.

**Phase 5 — Frontend Dashboard**
Dark mode, data-dense, professional. 70% of effort on ValidationReport page.
Four pages: Data Explorer, Strategy Config, Backtest Results, Validation Report.
Write api-contracts.md and frontend-typescript rules at start of Phase 5.
Write frontend-engineer agent spec at start of Phase 5.

**Phase 6 — Fundamental Screener**
PE screener, BenchmarkComparator integration, DCF model.

**Phase 7 — ML Factor Model**
XGBoost with purged CV and PBO diagnostics. Only after Phase 4 is solid.
The story: "I understand why financial ML usually fails. Here is how I prevent it."

**Phase 8 — Alternative Data (Experimental Module)**
Reddit (PRAW) + NewsAPI + FinBERT. Implements DataSourceAdapter — zero downstream changes.

---

## 10. Environment Setup

```bash
# .env.example

# --- Required (Phases 1–6) ---
# yfinance is the primary data source and needs NO API key.
DATABASE_URL=postgresql+psycopg://quantforge:password@localhost:5432/quantforge  # sync, ADR-009
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
LOG_LEVEL=INFO

# --- Phase 3+ optional (second data vendor) ---
# POLYGON_API_KEY=your_key_here        # polygon.io — only needed when the Polygon adapter lands

# --- Phase 8 only ---
# REDDIT_CLIENT_ID=your_id_here
# REDDIT_CLIENT_SECRET=your_secret_here
# REDDIT_USER_AGENT=QuantForge/1.0
# NEWS_API_KEY=your_key_here
```

---

## 11. First Session — Exactly This, Nothing More

This is the one time you give Claude Code a longer structured prompt.
After this, every session uses the vertical-slice playbooks from `.claude/playbooks/`.
The goal is to be writing real code by session 2.

```
We are starting QuantForge. Read docs/ARCHITECTURE.md §4 for the directory structure.

Today: bootstrap the project infrastructure only. No business logic, no endpoints.

Start in plan mode. Propose a plan, wait for my approval, then execute.

Seven steps in order — commit after each:

1. Full directory skeleton (§4 structure, dirs + README stubs, nothing else)
   → "chore(scaffold): initialize quantforge monorepo structure"

2. CLAUDE.md (§6.1 content), .claude/context/INDEX.md stub,
   .claude/agents/data-engineer.md stub (fill as Phase 2 builds),
   .claude/agents/research-expert.md stub (fill as Phase 3 builds)
   → "docs(claude): add constitution and agent spec stubs"

3. docker-compose.yml (Postgres/TimescaleDB, Redis, backend, frontend),
   Makefile (make dev, test, lint, migrate, check)
   → "infra: add docker-compose and Makefile"

4. backend/pyproject.toml, pytest.ini, mypy.ini, ruff.toml,
   .claude/rules/backend-python.md, .claude/rules/test-files.md
   → "chore(config): configure Python toolchain and path-scoped rules"

5. All 5 ADRs (docs/adr/ADR-001 through ADR-005 from §7 — use the template)
   Remaining ADRs written at the start of their phase.
   → "docs(adr): add foundational architecture decision records"

6. .claude/skills/commit-writer/SKILL.md, .claude/skills/tdd-cycle/SKILL.md,
   .claude/playbooks/ with all templates from §6.3,
   docs/adr/COMMIT_TEMPLATE.md, docs/adr/ADR-000-TEMPLATE.md
   → "docs: add workflow skills, session playbooks, and doc templates"

7. docs/diagrams/c4-context.md (Mermaid C4 context + container from §1.4)
   → "docs(diagrams): add C4 architecture diagrams"

When make check passes with the health endpoint stub returning 200: done.
Next session: use the new-component playbook for DataSourceAdapter + YFinanceAdapter.
```

That is the entire first session prompt. Seven steps. Run `make check`. Start Phase 2.

---

*This document is the architecture reference for QuantForge.*
*It lives at docs/ARCHITECTURE.md. It is not a Claude Code prompt.*
*For Claude Code sessions, use .claude/playbooks/.*
*Sources: code.claude.com/docs, arXiv:2602.20478, SSRN:2326253, López de Prado (2018).*
