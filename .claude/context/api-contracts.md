# API Contracts (Cold Memory)

FastAPI endpoint specifications. Read when working on `backend/app/api/`. Endpoints are
versioned under `/api/v1`. Response bodies are Pydantic models (auto-documented at `/docs`).

The **research-sandbox** endpoints (`/strategies`, `/bars`, `/ingest`, `/backtest`,
`/monte-carlo`, `/validate`) are documented in full below. The **lab** endpoints — everything the
autonomous loop produces — are summarized in the last section; they are all read-only GETs over
committed JSON under `data/`, which is what makes them cheap to reason about.

---

## GET /health
Liveness probe. → `200 {"status": "ok", "environment": "<env>"}`. No DB dependency.

---

## GET /api/v1/strategies
Return the strategy catalog — the single source of truth for what `/backtest` and
`/validate` accept, including UI labels, descriptions, citations, parameter schemas, and
category tags. Drives the dynamic strategy form on the frontend (ADR-010).

**Responses**:
- `200` → `list[StrategySchema]`:
  ```json
  [
    {
      "name": "sma",
      "label": "SMA Crossover",
      "category": "Trend",
      "description": "Long when the fast SMA crosses above the slow; short below ...",
      "citations": ["..."],
      "parameters": [
        { "name": "fast", "type": "int", "default": 20, "minimum": 1, "maximum": 200,
          "label": "Fast window", "description": "..." },
        { "name": "slow", "type": "int", "default": 50, "minimum": 2, "maximum": 500,
          "label": "Slow window", "description": "..." }
      ]
    }
  ]
  ```
  - `category` is a backend `Literal["Trend" | "Mean Reversion" | "Breakout" |
    "Combination"]`. The frontend groups the dropdown by category via `<optgroup>`.
    Adding a new category requires extending the Literal AND the frontend Zod enum in
    the SAME commit — otherwise every new-category strategy fails the boundary parse
    (see [[feedback-frontend-shadow-validators]]).
  - `parameters[].type` is `"int" | "float"`; `default`, `minimum`, `maximum`, `step`
    drive the rendered numeric input.

---

## GET /api/v1/bars
Return cached price bars for a `(symbol, active-adapter source, range)` — pure read, **does not
trigger ingestion**.
Powers the Data Explorer chart and any future "show what's stored" UIs.

**Why sync**: plain `def` threadpooled by FastAPI; the blocking repository read is in the
threadpool (ADR-009).

**Query parameters**:
- `symbol` (string, ≥1 char)
- `start_date` (ISO-8601 datetime)
- `end_date` (ISO-8601 datetime)

Both bounds must be timezone-aware and `start_date < end_date` (ADR-133). Invalid ranges return
`422` before the repository query.

**Responses**:
- `200` → `BarsResponse`:
  ```json
  {
    "symbol": "AAPL",
    "n_bars": 2,
    "bars": [
      { "timestamp_utc": "2024-01-01T00:00:00Z",
        "open": 100.0, "high": 101.0, "low": 99.0, "close": 100.5, "volume": 1000000 }
    ]
  }
  ```
  Empty array + `n_bars=0` when nothing is cached for the active adapter (not a 404 — "no data" is
  a normal answer). Rows cached under another vendor are not returned (ADR-134).
- `ChartBar` is a slim float projection of the canonical `PriceBar`. Decimal precision is
  preserved in storage / backtesting; the API boundary converts because charts don't need it.

**DI**: `get_repository` + `get_data_adapter`. The adapter is used only for source identity; this
endpoint never calls `fetch_price_bars` or silently performs vendor I/O.

---

## POST /api/v1/ingest
Run the `DataIngestionPipeline` for a `(symbol, range)` and return the result + quality
report. Bars are stored in the `PriceBarRepository` (TimescaleDB in prod) only when the
quality gate passes; the report is always persisted.

**Why sync**: plain `def`, threadpooled by FastAPI — blocking yfinance + sync DB calls don't
stall the event loop (ADR-009).

**Request** (`IngestRequest`):
```json
{
  "symbol": "AAPL",
  "start_date": "2024-01-01T00:00:00Z",
  "end_date":   "2024-12-01T00:00:00Z"
}
```
Both bounds must be timezone-aware and `start_date < end_date` (ADR-132). Invalid ranges return
`422` before adapter fetch; aware non-UTC offsets are accepted as absolute instants.

**Responses**:
- `200` → `IngestResponse`:
  ```json
  {
    "symbol": "AAPL",
    "bars_ingested": 230,
    "stored": true,
    "quality_report": {
      "id": "b69c580d-a0fb-4ec6-8a66-d7044a0f46e1",
      "symbol": "AAPL",
      "source": "yfinance",
      "checked_at": "...",
      "issues": [],
      "passed": true
    }
  }
  ```
  `stored=false` with `quality_report.passed=false` means the gate rejected the data and
  nothing was written to the repo (the report itself still is).
  The fetch also covers every day already stored for that symbol and source (ADR-602), so
  `bars_ingested` and the report can describe a wider range than the request.
  `quality_report.source` names the adapter whose evidence was checked; it is nullable only for
  legacy or direct reports whose acquisition source was not recorded (ADR-135).
  `quality_report.id` is the stable persisted row identity to record as
  `ExperimentManifest.data_quality_report_id` (ADR-136).

**DI**: `get_data_adapter` + `get_repository` (both swappable via `app.dependency_overrides`).

---

## POST /api/v1/backtest
Run a **single** strategy backtest against a (symbol, config, range); returns the equity
curve and the metrics from `BacktestMetrics`. Intended for "what does this one config do?"
iteration — fast feedback before paying for the full /validate suite.

**Why sync**: plain `def`, threadpooled; yfinance + DB blocking work doesn't stall the loop.

**Cache-aside read path**: same as /validate. Repo first; on miss runs the ingestion pipeline,
then re-reads. Same `MIN_BARS=30` backstop.

**Request** (`BacktestRequest`):
```json
{
  "symbol": "AAPL",
  "strategy": { "name": "<catalog-name>", "...params": "..." },
  "start_date": "2024-01-01T00:00:00Z",
  "end_date":   "2024-12-01T00:00:00Z",
  "initial_capital": 100000.0,
  "cost_rate": 0.001
}
```
`strategy` is a Pydantic discriminated union (`Field(discriminator="name")`) over every
`STRATEGY_CATALOG` entry; see `GET /api/v1/strategies` for the full list and
per-strategy parameter schemas (ADR-010). Adding a strategy is a backend-only diff.

`initial_capital` (default `100_000.0`, `gt=0`) and `cost_rate` (default `0.001` = 10 bps
per unit turnover, `ge=0`) are optional engine overrides — let the caller sanity-check
what costs do to the equity curve (the most under-appreciated variable in retail
backtests). Both flow into `BacktestEngine(initial_capital=..., cost_rate=...)` and
are echoed back in the response.

An unknown `name`, a non-positive `initial_capital`, or a negative `cost_rate` is a
422 from Pydantic — never reaches the handler.
Naive, zero-width, or reversed date ranges likewise return `422` before cache access (ADR-133).

**Responses**:
- `200` → `BacktestResponse`:
  ```json
  {
    "symbol": "AAPL",
    "strategy_name": "sma_crossover",
    "parameters": { "fast": 5, "slow": 20 },
    "n_trades": 12,
    "cost_rate": 0.001,
    "metrics": {
      "sharpe": 1.5, "max_drawdown": -0.18, "total_return": 0.42,
      "annualized_return": 0.18, "annualized_vol": 0.12, "sortino": 2.1, "calmar": 1.0,
      "sharpe_ci": { "assumption": "iid_normal", "confidence": 0.95, "lower": 0.9, "upper": 2.1 }
    },
    "equity_curve": [{ "timestamp_utc": "...", "equity": 100000.0 }, "..."],
    "buy_and_hold_curve": [{ "timestamp_utc": "...", "equity": 100000.0 }, "..."],
    "buy_and_hold_total_return": 0.30,
    "drawdown_curve": [{ "timestamp_utc": "...", "drawdown": -0.05 }, "..."],
    "rolling_sharpe_curve": [{ "timestamp_utc": "...", "sharpe": 1.2 }, "..."],
    "rolling_sharpe_window": 60,
    "return_distribution": {
      "bins": [{ "bin_center": 0.0, "frequency": 80 }, "..."],
      "skewness": -0.42,
      "kurtosis": 1.85
    },
    "trade_markers": [
      { "timestamp_utc": "...", "direction": "buy", "equity": 101000.0 },
      { "timestamp_utc": "...", "direction": "sell", "equity": 103500.0 }
    ],
    "benchmark_comparison": {
      "benchmark_symbol": "SPY", "alpha": 0.037, "beta": 0.85,
      "information_ratio": 0.61, "tracking_error": 0.09,
      "benchmark_relative_drawdown": -0.12
    }
  }
  ```
  - `buy_and_hold_curve` is a 100% long position of the SAME symbol from t=0, same
    `initial_capital`, no costs — the canonical "is the strategy doing anything?" check.
  - `drawdown_curve` is `equity / running_peak - 1` over the strategy curve, with requested
    `initial_capital` as the pre-return peak (ADR-110); an initial-period cost or loss therefore
    remains visible. Each `drawdown` is in `[-1, 0]` with `0` meaning "at peak".
  - `rolling_sharpe_curve` is the annualized rolling Sharpe of the strategy returns over
    `rolling_sharpe_window` bars (default 60); warmup values are `0.0` (not NaN).
  - `return_distribution` is the histogram of daily strategy returns plus sample
    `skewness` and **excess** `kurtosis` (Fisher convention — Gaussian == 0). Negative
    skew + high excess kurtosis = small wins / occasional large losses.
  - `trade_markers` are discrete position-direction changes (bars where
    `position.diff() != 0`). `direction` is `"buy"` when the change is positive (entering
    long, covering short, or flipping short -> long) and `"sell"` when it's negative; flat
    bars produce no markers. `equity` is the strategy's equity at that bar — used as the
    y-coordinate when overlaid on the equity-curve chart. The first bar with a non-zero
    position is NOT a marker (we mark signal *changes*, not the initial state). Empty list
    if the strategy never moves direction in the backtest window.
  - `benchmark_comparison` (ADRs 013, 112) is the strategy-vs-SPY decomposition: annualized
    `alpha`, `beta`, `information_ratio`, annualized `tracking_error`, and
    `benchmark_relative_drawdown` (worst underperformance vs SPY, in `[-1, 0]`). SPY is
    fetched via the same cache-aside path; when `symbol == "SPY"` the fetched series is
    reused. **The field is `null`** when the SPY series can't be fetched or has fewer than two
    valid overlapping return observations
    — a benchmark is context, not a precondition, so its absence never fails the backtest.
    The frontend Zod schema mirrors it as **nullable** ([[feedback-frontend-shadow-validators]]).
  - `metrics.sortino` (ADR-205) is a required nullable finite number. `null` means the
    downside-risk ratio remains unmeasurable after numerical recovery; both result and
    comparison displays render "Not measurable". Measured zero remains `0.00`, including
    the short/no-downside convention. Missing keys and nonfinite numeric values are invalid;
    other measured backtest fields remain available when Sortino is null.
  - `metrics.sharpe_ci` (ADRs 109, 111) is an explicitly identified iid-normal interval and is
    `null` when the backtest window covers fewer than 252 bars
    (~1 year) — Lo (2002)'s asymptotic standard error is unreliable below that. The frontend Zod
    schema mirrors it as `.nullable()` (required key, nullable value — matches
    `benchmark_comparison`'s pattern). When present, it carries `assumption: "iid_normal"`, and
    `BacktestResultView` renders an `IID-normal 95% interval: lower – upper` line plus a warning
    that serial correlation or non-normal returns can make the interval too narrow.
  - `metrics.total_return` and `metrics.annualized_return` (ADR-110) compound the complete net
    return path, including the first period's turnover cost. Annualized return is geometric CAGR,
    not arithmetic daily mean × 252; Calmar uses that same CAGR as its numerator.
- `422` → insufficient data after the cache-miss ingest, or an unknown strategy discriminator.

**DI**: `get_data_adapter` + `get_repository`. Same overrides as /validate in tests.

---

## POST /api/v1/monte-carlo
Forward-looking risk of a strategy over a horizon (ADR-014 Phase 0). Runs the requested
strategy (cache-aside, same as /backtest), estimates the strategy's daily drift + vol from its
realized returns, and Monte-Carlo simulates `n_paths` GBM equity paths over `horizon_days`.

- **Request**: `{ symbol, strategy (StrategyConfig), start_date, end_date, horizon_days=252,
  n_paths=10000, loss_threshold=0.2, seed=42, initial_capital=100000, cost_rate=0.001 }`.
  `horizon_days >= 1`, `n_paths >= 1`, `loss_threshold ∈ (0, 1]` (else `422`).
  Date bounds must be timezone-aware and strictly ordered; malformed ranges return `422` before
  cache access (ADR-133).
- **Response** `MonteCarloResponse`:
  ```json
  {
    "symbol": "AAPL", "strategy_name": "sma_crossover", "parameters": {"fast": 5, "slow": 20},
    "horizon_days": 252, "n_paths": 10000, "loss_threshold": 0.2,
    "prob_terminal_loss": 0.12, "prob_max_drawdown_exceeds": 0.28,
    "terminal_return_p5": -0.18, "terminal_return_p50": 0.07, "terminal_return_p95": 0.41,
    "expected_terminal_return": 0.08
  }
  ```
  - `prob_terminal_loss` = P(strategy ends the horizon down more than `loss_threshold`).
  - `prob_max_drawdown_exceeds` = P(worst intra-horizon drawdown breaches `loss_threshold`);
    always `>= prob_terminal_loss` (an intra-horizon dip can recover by the end).
  - Terminal-return percentiles (`p5/p50/p95`) + `expected_terminal_return` describe the
    outcome distribution. **Deterministic under `seed`** — it flags POTENTIAL downside
    (rule 6), it does not predict. A risk gate for the StrategyLab, not a forecast.
- `422` → insufficient data (`< 30` bars) after the cache-miss ingest, or an unknown strategy.

**DI**: `get_data_adapter` + `get_repository`. Reuses `/backtest`'s `_load_frame` cache-aside.

---

## POST /api/v1/validate
Run the full validation suite for a strategy on a symbol; returns a `ValidationReport`
plus the days it covers.

**Why sync**: plain `def`, threadpooled by FastAPI — the blocking yfinance fetch and DB calls
do not stall the event loop (ADR-009).

**Cache-aside read path**: the handler reads bars from the injected `PriceBarRepository` first.
On miss (or insufficient cached bars) it runs `DataIngestionPipeline.ingest(...)` and re-reads
from the repo. Cache hits never call the data adapter.

**Request** (`ValidateRequest`):
```json
{
  "symbol": "AAPL",
  "strategy": "sma | momentum | mean_reversion",
  "start_date": "2020-01-01T00:00:00Z",
  "end_date":   "2024-01-01T00:00:00Z"
}
```
Given the resulting bars, the server builds the price frame, runs a built-in parameter grid
for the chosen strategy through `ValidationEngine`, and returns the report.
Date bounds must be timezone-aware and strictly ordered; malformed ranges return `422` before
cache access (ADR-133).

**Responses**:
- `200` → `ValidateResponse` (`ValidationReport` and two dates):
  ```json
  {
    "strategy_name": "sma",
    "observed_sharpe": 1.23,
    "deflated_sharpe": 0.41,
    "pbo": 0.18,
    "parameter_stability_score": 0.86,
    "n_walk_forward_splits": 5,
    "n_purged_folds": 5,
    "flags": [],
    "interpretations": [
      { "metric": "pbo", "message": "PBO 18% — low frequency of in-sample winners ranking at or below the out-of-sample midpoint among tested configurations. This diagnostic does not establish a profitable edge or future performance.", "verdict": "good" },
      { "metric": "deflated_sharpe", "message": "...", "verdict": "good" },
      { "metric": "parameter_stability_score", "message": "...", "verdict": "good" }
    ],
    "first_bar_utc": "2020-01-02T00:00:00Z",
    "last_bar_utc": "2023-12-29T00:00:00Z",
    "passed": true
  }
  ```
  - `first_bar_utc` / `last_bar_utc` are the first and last bar validated. A company listed inside the
    requested range is validated on fewer days than asked for; the page says so.
  - `flags` are warning strings (e.g. "short sample" / "high PBO").
  - `interpretations` are backend-authored plain-English readings per metric, with a
    `verdict` of `good` / `warning` / `bad`. Thresholds: PBO ≥ 0.5 bad / 0.3–0.5 warning /
    < 0.3 good; DSR ≤ 0 bad / > 0 good; stability ≤ 0.4 bad / 0.4–0.7 warning / > 0.7 good.
    F310 bounds every PBO message to relative-rank inversion among tested
    configurations, explicitly without a profitable-edge or future-performance
    inference. Low/moderate/high display bands and verdicts stay unchanged;
    the client renders the server message. Other metric text, flags, numerical
    fields, pass calculations and schema remain unchanged.
  - The example omits three response fields that exist but are diagnostic-only (nothing
    gates on them): nullable `walk_forward` (ADR-038) and `purged_cv` (ADR-039) objects, and
    `regime_breakdown` (ADR-012, keyed by regime name, missing key means zero bars in that
    regime). Their full field-by-field semantics live in validation-methodology.md, not here.
- `422` → invalid `strategy` (not in the enum), or insufficient data (< 30 bars) even after
  the cache-miss ingest (e.g., the quality gate rejected the fetched bars).

**DI**: `get_data_adapter` + `get_repository` from `app.dependencies`; tests swap both via
`app.dependency_overrides` to feed synthetic fixtures and an `InMemoryPriceBarRepository`
(no network, no DB in CI).


---

## Lab endpoints (the autonomous loop's output)

All GET, all **sync `def`** (they read committed JSON, never a DB or a running hunt), all with
their data paths dependency-injected so tests point them at `tmp_path`. None of them takes a
parameter today. Reading them together is the fastest way to understand what the loop produces.

| endpoint | router | response | reads |
|---|---|---|---|
| `/api/v1/leaderboard` | `lab.py` | `list[LeaderboardRow]` | `data/research_pool/` (ADR-032) |
| `/api/v1/paper-portfolio` | `lab.py` | `list[PaperPosition]` | `data/paper_portfolio.json` |
| `/api/v1/pool-report` | `lab.py` | `PoolReport` | pool + portfolio |
| `/api/v1/null-calibration` | `lab.py` | `list[NullCalibration]` | `data/null_calibration/` |
| `/api/v1/null-comparison` | `lab.py` | `list[NullComparison]` | pool + portfolio + `data/null_calibration/` |
| `/api/v1/window-comparison` | `lab.py` | `WindowComparison \| None` | `data/research_pool/` |
| `/api/v1/window-experiment` | `lab.py` | `WindowExperiment \| None` | `data/window_experiment/adr076_summary.json` |
| `/api/v1/power-calibration` | `lab.py` | `list[PowerSweep]` | `data/power_calibration/` |
| `/api/v1/graduates` | `graduates.py` | `list[GraduateRow]` | `data/research_pool/` |
| `/api/v1/cross-sectional` | `cross_sectional.py` | `CrossSectionalView \| None` | `data/cross_sectional_pool.json` + `data/cross_sectional_pool/` (ADR-473) |
| `/api/v1/equity-curve` | `equity_curve.py` | `list[EquityPoint]` | `data/equity_curve.json` |
| `/api/v1/idea-ledger` | `idea_ledger.py` | `Ledger` | `docs/findings/idea-ledger.json`, written by `scripts/idea_ledger.py` (ADR-589) |
| `/api/v1/companies` | `companies.py` | `Companies` | `docs/equity/companies.json`, written by `scripts/company_dossier.py shortlist` (ADR-593) |

**The honesty contract these encode, which is the reason they exist at all:**

- `/leaderboard` and `/graduates` project each experiment's persisted selected
  trial strategy and margin through ADR-079's resolver (ADR-369), including
  same-family refinement. Legacy missing indexes retain max-margin fallback.
  Repeated symbols still collapse graduates first, then by the represented
  finalist's margin; correcting that operand may select a different experiment
  and its existing holdout/universe annotation. Universe-symbol count, bars,
  fields and verdict calculations remain unchanged. Pool summary ranking uses
  the same projection; its represented survivor count can consequently change.
- `/paper-portfolio` retains served forward scores and comparison flags. Under
  ADR-361, zero forward turnover can coexist with measured inherited-exposure
  returns. ADR-362 preserves numeric cells and the server comparison style if
  either strategy scalar is nonzero or any strategy-equity point differs from
  unit wealth, including round trips. Benchmark-only movement is not strategy
  evidence. Positive-bar, zero-count rows with zero scalars and unit/empty curves
  display no nonzero forward evidence recorded; absent/rounded evidence does not
  certify inactivity. Default-zero legacy counts do not attest execution.
  No original return reconstruction, score/verdict recomputation or schema change.
- `/pool-report` leads with `n_surviving_deflation` — how many graduates are distinguishable from
  best-of-N selection luck (ADR-018/033) — *not* the graduate count, which overstates the funnel.
  It also carries `walk_forward_graduates` / `purged_cv_graduates` (ADR-038/039) and their
  `*_finalists` counterparts (ADR-051), each nullable, where **null means NOT MEASURED and must
  never be rendered as zero**. The finalist fields are the ones comparable to the calibration
  artifacts, which record a finalist per searched symbol rather than per graduate; `pool-report`
  also carries `search_config_versions` and `median_n_bars` (ADR-052), the two facts a reader needs
  before quoting any real-versus-null difference.
  ADR-368 gives the four Trial-diagnostic summaries the existing ADR-217 finite
  percentile recipe: finite native median/p95 results stay exact; nonfinite
  intermediate arithmetic recovers through rational endpoint interpolation at
  the same binary linear index. Counts, maximum, selected populations and missing
  evidence semantics stay; no field or schema changes. Other reducers and manual
  model construction remain outside this producer correction.
  Its paper-book cohort means use only present scores with positive forward bars
  (ADR-366); absent and zero-bar placeholders leave the mean unmeasured when no
  observed-bar scores remain. Cohort counts still describe membership. Measured
  zero Sharpes and zero-trade positive-bar scores remain included, with supported
  legacy empty curves/absent evidence. These unweighted per-position means are
  neither portfolio Sharpe nor proof of ADR-033's separate126-bar research trigger.
  ADR-367 retains finite native mean arithmetic and recovers nonfinite intermediate
  sums from validated finite floats using an exact represented rational mean before
  one final float conversion. Numerical overflow is not reported as absent evidence;
  empty observed samples still yield null. This changes no field or input schema.
- `/null-calibration` returns the gate's measured Type-I error on symbols with no edge by
  construction (ADR-036/037). **A missing data directory returns `[]` with a 200**, deliberately:
  a 500 here would take the whole dashboard down for the sake of a summary panel. The same
  degrade-don't-fail rule applies to `/pool-report` on the frontend side. ADR-080 adds
  `symbol_diagnostics`, one record per searched null symbol tying nullable walk-forward/purged-CV
  OOS and hold values to their identity. The existing list fields remain backward-compatible raw
  projections; clients must not infer pairing from equal partial list lengths.
- ADR-294 adds presentation-only `compatibility` to every `/null-calibration` row
  and `/power-calibration` sweep, retaining existing fields/order/empty lists.
  `status`, `search`, `gate`, `history` each use MATCHED/DIFFERENT/UNKNOWN;
  `reasons` explains the dimensions and `reference` is a typed current-default
  search/gate/history/settings object, or null when reference computation fails.
  Known differences dominate unknowns. Complete exact per-symbol history and
  every nested power cell are required for a match; raw missing lineage is not
  supplied by scientific-model defaults. Historical data remains visible when
  context is unavailable. Clients accept absent/null metadata from older servers
  as UNKNOWN. This is default-procedure compatibility, not scientific validation
  or the separate pool/null comparison below. Generated artifacts remain untouched.
- `/null-comparison` serves the project's headline claim as a computation rather than a retyped
  sentence: the pool's finalist OOS diagnostics read against each null mode's own. Every row carries
  `comparable` and `mismatch` — a difference between two measurements that resolved different search
  families, or were judged on different history lengths, is not a finding — plus `matched_n` /
  `matched_n_bars`, the ADR-064 subset the real median was actually taken over. Rows with
  `statistic = "walk-forward excess"` (ADR-068) and `"purged-CV excess"` (ADR-078) are the
  drift-controlled forms, where each side is differenced against what holding ITS OWN series across
  the SAME blocks earned; they are **absent, not zero**, until both sides carry the benchmark.
  **The two controls are independent and neither implies the other** — walk-forward's benchmark
  covers the suffix after the first train block, purged CV's covers the whole window its folds
  tile — so the "not measured" note is rendered PER STATISTIC. Suppressing it as soon as either
  control lands tells the reader the other row is controlled when it is not (ADR-067). ADR-075's `difference_ci_low` /
  `difference_ci_high` and `difference_n_clusters` exist only on a comparable centered row;
  FINDING-011 forbids attaching or rendering their `EXCLUDES ZERO` reading on a refused row or on
  fewer than 30 effective symbol clusters. Never render a row whose `comparable` is false as a
  result — render the `mismatch`. Same `[]`-and-200 contract as `/null-calibration`.
- `/window-comparison` answers ADR-063's second clause on the statistic the pool can actually carry
  (ADR-074). It pairs each symbol's finalist across the 6,000-bar window split, so it is a
  within-symbol difference — the cross-symbol form compares young listings with old ones, since
  `n_bars` tracks listing age under one search family. **`oos_delta_*` is an explicit SURROGATE**:
  each side is denominated in its own window's drift (ADR-068), so render it labelled as such and
  never as the verdict. **`excess_delta_*` is the criterion** and is `null` until both windows of a
  symbol carry ADR-068's benchmark — null is NOT MEASURED, never a delta of zero (ADR-067). Every
  delta ships with a bootstrap 95% interval; a point estimate with no interval is what made two of
  this project's pre-stated criteria unreadable. **The body is `null`, not `{}`, when no symbol
  spans both windows** — an object of zeros would read as a measured absence of effect.
- `/window-experiment` serves ADR-076's answer to the same question, and it is the **only endpoint
  in this API that parses a result instead of deriving one** (ADR-077). `excess_delta_*` on
  `/window-comparison` is `excess_n = 0` over the pool and structurally always will be — the pool's
  pre-ADR-063 rows predate ADR-068's benchmark and production `SEARCH_HISTORY_START` is 1990, so the
  discovery only ever adds long-window rows. The short side exists only in the frozen experiment.
  **Never make this endpoint recompute.** ADR-076 read it at look 2 of a two-look Pocock sequence
  and closed it; re-deriving against a pool that has grown is a third look the boundary does not
  cover. Three things must travel with the number wherever it is rendered: `criterion_alpha`
  (**0.0294, not 0.05** — its band is not comparable to any other band on the dashboard),
  `len(sample)` (the frozen 200, not `/window-comparison`'s live 368), and the fact that the
  sequence is closed. `at_look_one_alpha` is the same estimator at 0.05 and is for continuity only.
  Absent file → `null` → *has not been run*, never a delta of zero (ADR-067).
- `/power-calibration` returns the other half of the same question: how often the gate detects a
  PLANTED edge (ADR-041/042/053), with separately identified sweeps and cells listed rather than merged
  because each plants a different effect size and is judged at its own N. Same `[]`-and-200
  contract. Serving it beside `/null-calibration` is deliberate — a false-graduation rate with no
  detection rate beside it reads conservatism as strength. Each cell carries **two** effect sizes:
  `oracle_sharpes` is cost-free and `net_oracle_sharpes` charges the same turnover cost the catalog
  pays (ADR-055). A capture ratio must be taken against the NET one — the finalist Sharpe in the
  numerator already paid those costs — and an empty `net_oracle_sharpes` means a cell measured
  before the correction, never an oracle of zero.
  ADR-308 adds optional nullable `ar1_reference` at both sweep and cell. Known
  `ar1_phi_lag_sign_v1` has null drift; `ar1_conditional_mean_sign_v1` has explicit
  finite drift. Missing historical metadata stays unknown; edge ar1 does not
  establish a method or source-law drift. Authoritative models bind header/cell
  identities. API inheritance retains the object; compatibility MATCHED still
  describes only search/gate/history. Frontend parsing preserves this closed
  shape and captions distinguish legacy, conditional with exact served drift,
  and unknown. Neither reference establishes cost-aware or sample optimality.
  ADR-313 adds optional nullable `band_reference` at sweep and cell. Its closed
  shape requires method `band_conditional_simple_mean_sign_zero_start_v1` and
  explicit finite `drift`, `total_vol`, `start_price`. Backend authority binds
  common header/cell law, band edge, absent phi, present positive half-life/share
  coordinates and AR/band exclusivity. Missing/null metadata remains unknown,
  including arbitrary supplied arrays; an edge label does not certify provenance.
  The frontend retains per-cell optional nullable `deviation_share` alongside
  half-life without imposing backend scientific range/coherence checks. Multiple
  or duplicate process/reference identities remain visible in source order.
  Known captions identify latent gross/net and full-price observed NET
  conditional-simple-mean sign references under a nominal zero-start Gaussian
  law; sign-score magnitudes are not expected returns. Unknown captions qualify
  the historical driver convention without certifying arbitrary arrays. Captions
  show the exact served common law and coordinates, preserve AR-308 and all
  served numbers/counts, and retain selection-bias/nonoptimality qualifications.
  API compatibility MATCHED describes search/gate/history, not reference
  equivalence. No historical artifact is migrated or relabeled by this addition.
  Each cell also carries **who won and what kind of strategy they were**: `finalist_strategy_names`
  with the served `finalist_strategy_counts` (ADR-057) and `finalist_sharpes_by_category` with the
  served `net_capture_by_category` (ADR-059). Both are empty on artifacts predating them, which
  must read as *not recorded* rather than as an empty distribution. They exist because a capture
  number cannot otherwise say whether the strategy that earned it was trading the planted process
  at all — on fast band reversion it usually is not.
- `/pool-report` also carries `statistic_agreement` (ADR-054): how often the selection-adjusted
  Sharpe margin the gate uses and the paper's probability-form DSR reach the same verdict on the
  same finalist. Its `probability_reference` is a stated reading level; **nothing gates on it**.
  Null means no finalist in the pool carries a probability yet.
- `/cross-sectional` returns `None` (JSON `null`) when the pool has no entry yet — an honest
  "nothing searched", distinct from an empty result.
  ADR-360 qualifies displayed rank IC as signal/next-return rank association.
  Current producers summarize the family finalist selected by in-sample Sharpe
  on the search sample; this is not inferred for arbitrary historical scalar rows.
  The t-stat assumes independent periods, with no serial-dependence or
  search-selection adjustment: screening evidence, not independent validation or
  a graduation gate. The qualified heading and copy change no wire fields,
  numeric/missing-value displays or server-issued verdicts.
  ADR-322 adds nullable trial `walk_forward_oos_sharpe` and experiment
  `walk_forward_method`, `walk_forward_hold_sharpe`, `walk_forward_n_bars` and
  `walk_forward_n_splits`, projected exactly from the stored ADR-321 evidence.
  ADR-452 adds experiment `weighting` (`long_short` | `long_only`; absent on legacy
  records, which were all `long_short`): the construction every number in the record used.
  The recognized method is `family-walk-forward-equal-weight-continuation-v1`.
  It requires nonempty trials, every finite family mean, a finite common benchmark
  and positive original nonboolean integral geometry with bars >= splits+1.
  Method-null legacy rows may carry unpaired trial scalars, but no new paired
  benchmark/geometry; absent method or score is not inferred or backfilled.
  Source experiments reconstruct before projection, and the public view/client
  validate structural metadata integrity without recomputing graduation.
  The panel shows an equal mean of family window Sharpes and the equal mean of
  the same-window equal-weight universe benchmark Sharpes, plus actual search
  bars/windows. Null reads "not measured"; method-null nonnull means explicitly
  read "legacy, unpaired" without a paired caption. Existing metrics/IC and
  server-issued verdicts remain unchanged. Each family's config selection is
  train-only; the overall family winner still uses the complete search sample.
  Continued config scores retain internal costs without reconciling account
  entry/switching trades, and the benchmark adds no turnover-cost model. Static
  fundamental inputs remain supplied snapshots, not historical point-in-time
  evidence. These means are not Sharpe on a stitched policy.
  ADR-327 adds nullable trial `purged_cv_oos_sharpe` and `purged_diagnostic`,
  projected exactly from reconstructed ADR-325 source evidence. The nested frozen
  model publishes recognized method/status, reason, original search bars/requested
  folds/floor, dependency rule/allocated lag, actual embargo/kept ordinals and
  paired family means. Measured scalar equals its nested mean; current unsupported
  and no-usable-fold states require null scores. Absent nested evidence stays
  historical, permitting finite unpaired scalars without invented attribution.
  Any current evidence requires complete same-request evidence across trials and
  search-bar agreement with attributed WF. Family embargoes, kept sets and paired
  benchmark means can differ. Original integral geometry validates without arrays.
  Reduced wire views validate structural coherence; full source reconstruction
  additionally checks finalist parameters and allocated dependency coverage.
  ADR-347 additionally recognizes the exact
  restricted-pandas-3.0.6-cython-high-purged-equal-weight-continuation-v2 method
  with rolling-high-v1, supported measured/no-fold branches and lags126/189/252.
  Shift-v1 and high-v2 may coexist with identical bars/folds/floor, complete current
  outcomes and WF-bar agreement; method identity is family-local. Nested branch,
  scalar and kept-geometry checks remain. Full source trials additionally bind
  the high family/window/allocated coverage; reduced views do not replay source
  provenance. Producers remain unchanged/high unsupported; these readers prepare
  compatibility before a separate scientific adoption. Client fold details show
  the attributed pandas3.0.6/Cython trailing-high qualification without raw IDs.
  ADR-348 now produces attributed high-v2 evidence only on its captured reviewed
  runtime/domain. Unsupported_pandas_version and unsupported_rolling_engine are
  additional v1 unmeasured reasons, rendered as unsupported pandas version and
  unsupported rolling engine. Unknown identities still refuse; no score is
  fabricated for unsupported domains. Saved generation-time metadata establishes
  bounded attribution, not independent runtime/source-provenance replay.
  ADR-349 also prepares the exact
  restricted-pandas-3.0.6-cython-alpha9-purged-equal-weight-continuation-v3 method
  with rolling-alpha9-v1 and supported/no-fold lags4/6/11. Existing v1/v2/v3 claims
  may mix with unchanged complete common requests, scalar/geometry and WF binding.
  Full source trials additionally bind window3/5/10 and covering maxlag>=window+1.
  Client fold details qualify the price-change-extrema recipe in plain language.
  Actual Alpha9 production stays unsupported; no runtime execution or measurement
  is certified by these preparatory readers.
  ADR-350 subsequently produces Alpha9-v3 only within its reviewed native
  Float64/shipped-window/pandas3.0.6-Cython saved runtime domain. Per-family
  generation-time receipt agreement binds classification; later globals cannot
  relabel matrices and missing/inconsistent receipts raise. Existing unsupported
  engine/version reasons remain. D=max(actual W+1) and same-kept-fold pairing
  distinguish it from high-v2. Client support caption now names both restricted
  rolling recipes. No wire fields, parser, score formula or verdict changes;
  runtime metadata does not independently attest provenance, PIT or calibration.
  ADR-352 additionally recognizes exact method
  restricted-pandas-3.0.6-numpy-2.5.4-cython-alpha4-purged-equal-weight-continuation-v4
  and rolling-alpha4-percentile-v1 with supported/no-fold lags5/9/21. Full source
  trials bind Alpha4 window/allocated coverage; compact views retain structural
  branch/scalar/geometry/request/WF checks without source replay. Mixed v1-v4
  claims remain valid. Fold details qualify pandas3.0.6 Cython/NumPy2.5.4 window
  percentile in plain language. Actual Alpha4 production stays unsupported;
  readers do not certify runtime execution or authorize measurement. A separate
  scientific decision must govern saved NumPy/pandas/engine attribution.
  ADR-353 subsequently enables restricted Alpha4 measurement using a dedicated
  frozen Alpha4Runtime with saved generation-time pandas3.0.6/NumPy2.5.4/Cython
  identity. Exact known factories require matching before/after and cross-config
  receipts; HighRuntime/high/Alpha9 stay unchanged and later globals cannot relabel
  matrices. Missing/wrong receipts raise; unknown pandas, NumPy and engine domains
  remain unsupported v1 in that order, with unsupported_numpy_version added to
  backend/API/client reason readers and display. Native Float64/shipped windows
  use D=max(actual W), E=max(floor,D), distinct v4 and actual kept-fold pairing.
  The <= percentile callback, ties, W-1 warmup, primary arithmetic and thresholds
  remain exact; no engine option is forced. The support caption includes Alpha4
  without inventing historical fold attribution. Runtime metadata is bounded
  attribution, not build/provenance/PIT/independence or calibration attestation.
  Other unsupported recipes and FINDING-272 remain; v14/generated/frozen evidence
  and all noncausal selection/switching-account limitations stay unchanged.

  ADR-355 prepares separate decay-reversal v5 readers identifying pandas3.0.6
  Cython/NumPy2.5.4 decay-weighted returns with rolling-decay-reversal-v1 and
  supported/no-fold lags4/6/11. Full trials bind window3/5/10 and covering
  maxlag>=window+1; compact views retain structural checks without finalist or
  execution replay. Mixed v1-v5 preserve complete common requests, scalar/geometry
  and attributed WF-bar agreement. Fold details qualify the stored recipe, while
  the actual support caption stays unchanged. Actual decay remains unsupported;
  no callback, capture, support resolver, measurement or evaluator changes.
  Prospective source/endpoint evidence does not adopt saved runtime policy or
  certify build/provenance, independence, PIT, switching-account performance or
  panel calibration. A separate producer ADR/TDD remains necessary. Existing
  F265/F272 limits, thresholds, fingerprints, v14 and generated/frozen records stay.

  ADR-328 preserves these fields through Zod and displays one family-local PCV
  column: measured mean, same-kept-fold benchmark and native Fold evidence
  disclosure for actual geometry. Unsupported recipes, parameters or price dtype
  read not measured with their reason; supported no-fold states show no usable
  folds and their geometry. Historical finite scalars read legacy, unpaired;
  absent/null scores read not measured without invented evidence.
  Client geometry requires safe parsed JavaScript integers and uses BigInt only
  internally for exact allocation-free prefix/suffix checks. Backend-valid larger
  integer geometry refuses through the existing load-error state. Zod validates
  parsed values, without certifying arbitrary raw JSON token integrality.
  Trial scalar/status, complete common requests and attributed WF bars bind at
  the client boundary, without recalculating scientific scores or graduation.
  Family-specific controls and kept sets remain distinct. Later training is
  intentional, only audited direct-shift and runtime-attributed high/Alpha9/Alpha4 recipes are
  supported, and no panel
  calibration or executable switching policy is implied. Visible qualifications
  retain whole-sample family selection, static/PIT limits and internal costs
  without account-switching or extra benchmark-turnover reconciliation.

**Frontend contract:** every one of these is parsed through a Zod schema in
`frontend/src/types/lab.ts` at the boundary. Never re-derive or re-validate a backend-computed
verdict in the frontend — see `[[feedback-frontend-shadow-validators]]`.

## Intentional infinite required-history response leaf (ADR-386)

Nested GateResult.required_track_record_years in null/power calibration responses
serializes as a number when finite or literal string "Infinity" for the defined
positive-infinite MinTRL requirement. This is a wire/schema representation change;
null is not substituted or repaired. Existing Python float readers accept the tag;
external consumers must handle it. Current frontend calibration schemas omit/strip
these nested verdict fields. Endpoints, thresholds and displayed controls stay.

## Recorded graduate DCF settings (ADR-403 / FINDING-325)

GET /graduates adds optional None-omitted dcf_assumptions, sourced from the same
experiment that supplied the ranked valuation. A present frozen strict finite
view has discount_rate, terminal_growth, min_growth, max_growth as floats and
projection_years as canonical signed decimal TEXT (0 or optionally negative
nonzero digits). Preserve admitted integer precision without float/JS Number.
Legacy missing/null means unknown, never default settings. The internal
LeaderboardRow carrier is excluded from serialization/public serialization
schema; /leaderboard wire shape and all winner/tie/order policies stay.
The graduate panel retains scalar and native collapsed Recorded DCF settings
disclosure, even for scalar null, or explicitly says DCF settings not recorded.
Zod rejects malformed present metadata; no fallback/inference/recompute or
financial shadow validators. Rate formatting consumes original finite values
without multiplication overflow; horizon text is rendered without conversion.
Recorded bounds are not actual growth used; settings alone do not reproduce or
validate the score or determine graduation. Other views/records, source/PIT,
price/code and old-writer preservation remain separate. No generated data,
threshold, fingerprint, v14 or cohort changes.
