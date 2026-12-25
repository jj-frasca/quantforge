# Data Contracts (Cold Memory)

Formal schemas, storage DDL, and query rules for the data layer. Self-contained: read this
when working on `backend/app/data/`. Behavioral rules live in CLAUDE.md; domain heuristics in
the `data-engineer` agent. This doc holds the schemas, SQL, and check definitions.

Authoritative decisions: ADR-003 (TimescaleDB), ADR-004 (canonical PriceBar, normalize at
ingestion), ADR-005 (DataSourceAdapter), ADR-006 (quality gate).

---

## 1. `source` enum

```
Source = Literal["yfinance", "polygon", "alpaca"]
```
yfinance is primary (no key). Polygon is added in Phase 3 (enables vendor cross-validation).
Alpaca (`app/data/sources/alpaca.py`, ADR-019) is a third adapter added for cloud reliability —
yfinance is flaky from GitHub-runner IPs; Alpaca's free tier is built for programmatic access.
Bars are requested pre-adjusted (`adjustment=all`); `close == adj_close` by construction.

---

## 2. PriceBar (canonical OHLCV bar)

Pydantic v2 model in `app/data/models/price_bar.py`. One row = one symbol's bar for one
timestamp from one source. Already split/dividend-adjusted at ingestion (ADR-004).

| Field | Type | Constraints / Notes |
|---|---|---|
| `symbol` | `str` | uppercased, non-empty, stripped |
| `timestamp_utc` | `datetime` | **tz-aware, UTC**. Naive → `ValidationError`; aware non-UTC → converted to UTC |
| `open` | `Decimal` | finite, > 0 |
| `high` | `Decimal` | finite, > 0; `high >= max(open, close, low)` |
| `low` | `Decimal` | finite, > 0; `low <= min(open, close, high)` |
| `close` | `Decimal` | finite, > 0 |
| `volume` | `int` | >= 0 |
| `adj_factor` | `Decimal` | finite, > 0. Cumulative split/dividend factor **already applied** to OHLC |
| `source` | `Source` | `"yfinance" \| "polygon" \| "alpaca"` |
| `quality_flags` | `dict \| None` | `None` means clean. Defensive finite JSON with string keys; immutable in memory (ADR-157) |

**Decimal precision**: stored as `NUMERIC(18,6)` (price), `NUMERIC(10,6)` (adj_factor). Use
`Decimal`, never `float`, so values round-trip exactly.

**adj_factor invariant**: applied exactly once, at ingestion. Re-applying downstream yields
prices that are `adj_factor`× wrong — a bug, not a feature. The one sanctioned inverse:
the fundamental sweep's valuation join uses `close / adj_factor` (yfinance's split-adjusted,
dividend-unadjusted `Close`), because EDGAR per-share figures are never dividend-restated
(ADR-428), then re-expressed in each year's 10-K filing split basis: multiplied by the clean
yfinance split ratios with ex-date after that year's EPS `filed` date (ADR-429, validated by
FINDING-358). Split events come from `app/data/sources/yfinance_splits.py`, beside the bars. `PriceBar`,
`RawBar` and `yfinance.py` are unchanged, because they are hash-pinned by the sealed ADR-424
evaluator (`prospective_portfolio.POLICY_PATHS`). **Never edit a pinned path.**

**EDGAR diluted-shares scale repair (ADR-432)**: `parse_company_facts_history` rescales a
year's `shares_diluted` by 10^(−3k) only when the EPS×shares/NI identity gives scale k AND the
same filing's (`accn`) single `dei:EntityCommonStockSharesOutstanding` agrees with the repaired
count, and no consistent neighbouring year contradicts it (FINDING-360). The applied k is in
`AnnualFundamentals.shares_scale_repair` (omitted from dumps when None). Uncorroborated gross
years stay as filed and ADR-430 excludes them from multiples.

**Stale latest fiscal year (ADR-436)**: when a pool row's `fiscal_year` is at most the sweep or
consolidation year minus 3, the row has `value_score` and `combined_score` set to `None` and
carries the flag `stale_latest_fiscal_year`. Its quality is kept. The rule is
`app/research/fundamentals/staleness.py`, applied by both `fundamental_sweep.py` and
`consolidate_fundamentals.py`. FINDING-361 found that revenue-tag switching explains only a
minority of stale rows, and that a cross-tag merge is unsafe.

**Response identity (ADR-461)**: `fundamental_sweep.py` scores a company only when the
companyfacts response's `cik` is positive and equals the CIK SEC's ticker map assigned the
requested symbol (`SecEdgarFundamentalsSource.cik_for`). Faults are counted as
`missing_or_zero` / `mismatch`, separately from fetch errors and "no annual facts", and never
reach a shard file. Existing zero-key rows are not relabelled.

**Unpublished newest close (ADR-468)**: Yahoo can serve the newest session with open, high, low and
volume but a null close. `PendingCloseYFinanceAdapter` drops that one row for `shard_hunt.py` and
`cross_sectional_hunt.py`; any other null still rejects the symbol. Plain `YFinanceAdapter` is
hash-pinned and rejects the whole symbol. `scripts/vendor_close_ready.py <session>` reports whether
the close is available, and never says READY before 09:30 New York the next day, because Yahoo can
withdraw a close it already served (ADR-472). `null_calibration.py` ends its bootstrap source seven days early instead, so
that every shard resamples the same rows (ADR-469).

**Unfinished session (ADR-471)**: the same adapter drops a row dated today in New York when the
request ends before 16:15 New York. Pool records written before ADR-471 may end in a partial bar.
Plain `YFinanceAdapter` still returns it.

**Validation rules (enforced in the model)**:
1. `timestamp_utc` tz handling above (UTC coercion — ADR-006; this is enforced, not flagged).
2. all four prices finite and > 0 (§8 invariant #1).
3. OHLC ordering: `low <= open,close <= high` and `low <= high`.
4. `volume >= 0`; `adj_factor > 0`.

ADR-157 makes the complete canonical observation defensive. `quality_flags` mappings/sequences are
recursively copied and frozen and accept only JSON-compatible leaves, string object keys, and finite
floats. Both repository implementations reconstruct the complete incoming batch before retaining
state or opening a database transaction; invalid unchecked copies reject atomically. Existing JSON
objects, primary-key overwrite/upsert semantics, OHLC rules, and SQL schema are unchanged.

---

## 3. FundamentalData

Pydantic model in `app/data/models/fundamental_data.py`. Point-in-time fundamentals.

| Field | Type | Notes |
|---|---|---|
| `symbol` | `str` | uppercased |
| `report_date` | `date` | the fundamentals' as-of date |
| `pe_ratio` | `Decimal \| None` | may be null (e.g. negative earnings) |
| `pb_ratio` | `Decimal \| None` | |
| `ps_ratio` | `Decimal \| None` | |
| `ev_ebitda` | `Decimal \| None` | |
| `revenue` | `Decimal \| None` | currency units |
| `net_income` | `Decimal \| None` | may be negative |
| `market_cap` | `Decimal \| None` | > 0 when present |
| `sector` | `str \| None` | |
| `industry` | `str \| None` | |
| `source` | `Source` | |

Ratios are nullable on purpose — missing/undefined is common and must not be coerced to 0.

---

## 4. Data quality models

`app/data/models/quality.py`.

```
class DataQualityIssue:
    check: str          # check identifier, e.g. "missing_bars"
    severity: Literal["info", "warning", "error"]
    message: str        # "flags potential X ..." — never "prevents/guarantees"
    context: dict | None # offending values, dates, thresholds

class DataQualityReport:
    id: UUID                       # stable before/during/after persistence; manifest lineage key
    symbol: str
    source: Source | None          # adapter checked; None = legacy/direct unknown provenance
    checked_at: datetime          # tz-aware UTC
    issues: tuple[DataQualityIssue, ...] # immutable in memory; serialized as a JSON array
    passed: bool                  # downstream MUST verify passed is True (ADR-006)
```
`passed` is `False` if any issue has severity `"error"`. `warning`/`info` do not fail the gate
but are recorded. The report creates its UUID before persistence; TimescaleDB stores that exact
value so `ExperimentManifest.data_quality_report_id` can identify the checked snapshot (ADR-136).
Wording is always "flags potential X" (CLAUDE.md rule 6).

ADR-156 makes this complete claim defensive rather than only model-level frozen. Issue order is an
immutable tuple; every context mapping/sequence is recursively copied and frozen; and context accepts
only JSON-compatible leaves, string object keys, and finite floats. Both repository implementations
reconstruct incoming model dumps before retaining state or opening a database transaction. Existing
JSON arrays/objects, UUID/source lineage, checks, severities, wording, and thresholds are unchanged.

Single-name StrategyLab acquisition runs the same engine before search and embeds the complete
passed report in each new `Experiment`; its `ExperimentManifest.data_quality_report_id` points to
that exact embedded evidence (ADR-137). This makes cloud-generated pool rows self-contained when no
TimescaleDB repository is present. Historical pool rows retain null lineage rather than receiving a
guessed report.

Cross-sectional production hunts apply the same boundary independently to every requested symbol
and persist the complete reports for exactly the columns that survive panel construction
(ADR-138). Their ordered panel manifest maps each retained symbol to its report UUID, source,
adapter version, and request range. A skipped or short-history name is not represented as evidence
for a panel claim it did not enter.

ADR-163 validates those lineage records at their own boundary: manifest timestamps are aware UTC,
revision/config/parameter hashes have their full hexadecimal identity, shared fields are non-empty,
symbols are normalized, and acquisition intervals are ordered. Panel component records are
reconstructed and exposed through an immutable ordered list while retaining the JSON array shape.
Complete experiment boundaries still relate each manifest to the selected trial and embedded report.

Single-name forward scoring, lifecycle decisions, and paper-order target sizing also consume only
`ResearchDataset` values (ADR-139). Each new persisted forward score carries a frozen
`ResearchDatasetEvidence`: the complete passed report, source, adapter version, requested half-open
range, and executed revision. The report symbol must equal the managed position symbol. Legacy
scores keep `None`; failed or mismatched evidence produces no new score or target.
ADR-251 applies the manager's existing normalized target-symbol comparison at
direct evaluate_forward entry, before frame access and zero/nonzero-forward
scoring. Another asset's dataset cannot produce a standalone score for the target;
matched native scores, evidence and caller state retain their existing semantics.

Cross-sectional forward scoring requires an exact mapping of every frozen universe symbol to a
`ResearchDataset` (ADR-140). Reports must match their mapping symbols, every component must name one
executed revision, and panel alignment must retain the frozen columns in order. Any component
failure leaves the prior factor score unchanged; a new score stores ordered
`ResearchDatasetEvidence` for the complete panel.
ADR-252 enforces the same exact ordered panel columns at direct score_forward
entry before calendar access and zero/nonzero-forward scoring. Matching synthetic
panels may still omit evidence; mismatched membership/order refuses rather than
silently transforming the frozen factor or its equal-weight benchmark.
ADR-253 also reconstructs any supplied score evidence through the existing leaf
boundary and binds normalized ordered report symbols to the frozen universe before
scoring. None, valid model leaves and raw dictionary leaves remain supported; native
source/revision checks and output arithmetic retain their existing rules.

Static fundamental factor inputs are part of the cross-sectional claim (ADR-142). New experiments
store value and quality mappings projected into retained panel order; `None` means that family was
not supplied. Forward promotion copies those exact snapshots, never the current fundamentals pool.
Legacy value/quality graduates without the required map remain readable but cannot be promoted.
ADR-143 makes those mappings defensive immutable copies, rejects non-finite values and keys outside
frozen universe order at both model boundaries, and explicitly serializes them back to the same JSON
object shape. Absent keys remain deliberate score missingness; `None` remains legacy/unsupplied.
ADR-144 makes a cross-sectional forward position's parameters and ordered universe defensive
immutable values as well, while preserving their JSON object/array representations. These fields
are reconstruction identity, not mutable lifecycle state.
ADR-145 deep-freezes the complete originating cross-sectional experiment graph, including its
ordered panel identity, trials, selected graduate, gate verdict, manifest components, reports,
issues, and issue context. The same JSON object/array schema remains durable, but already-validated
quality lineage cannot be mutated in place before a later store write or forward promotion.
ADR-147 deep-freezes the corresponding single-name experiment graph, including trial order and
parameters, selected graduate and gate verdict, fundamental screens, valuation flags, manifest,
quality issues, and nested context. Reload binds all evidence to one selected trial and symbol;
production valuation enrichment must re-enter validation rather than inject an unchecked model
copy. Legacy selected-index absence and the existing JSON schema remain unchanged.
ADR-375 adds admission_policy to that single-name claim graph. Outer null/absence
means unknown historical/direct-search rubric, never inferred off. A present frozen
object requires both nullable config keys; null legs mean inactive optional screens.
Complete active configs must reconstruct without changing canonical finite JSON,
including raw evidence types/default keys. Ordinary preconstructed configs retain
constructor coercions. Store revalidation preserves snapshots; old writers can drop
them when rewriting, and retention removes them with the row. No data migration or
new run-level archive is adopted. This records surviving-row rubrics only; source
availability/cutoff, requested roster and filtered/error outcomes remain unmeasured.
ADR-148 applies that complete durable boundary to single-name paper positions. Parameters, exit
reasons, score curves, and embedded evidence are defensive immutable copies; lifecycle state,
evidence symbol, counts, finite statistics, and non-empty curve geometry are validated on
construction, managed replacement, reload, and store write. Empty legacy curves and absent legacy
evidence remain explicit supported states.
ADR-249 re-enters complete Experiment validation at single-name freeze_graduate
before projecting a paper position. Unchecked source copies cannot lose their
invalid selected-trial, gate or business-veto evidence in the narrower projection.
Existing legacy selection/evidence absence and ADR-033's recorded failure cohort
remain supported; no paper criterion, threshold or generated record changes.
ADR-149 applies the same complete boundary to cross-sectional forward positions. Lifecycle reasons,
score curves, and ordered component evidence are defensive immutable copies. The boundary validates
open/retired identity, finite cost and score statistics, unique ordered universe membership, exact
evidence order plus one executed revision, and non-empty curve geometry on construction, managed
replacement, reload, and store write. Evidence-null and empty-curve compatibility remains explicit.
ADR-150 requires every persistent experiment-pool writer to revalidate incoming model dumps before
any filesystem mutation. This applies to monolithic and partitioned single-name pools and the
cross-sectional pool, preventing unchecked model copies from bypassing ADR-145/147 at write time.
ADR-250 re-enters complete CrossSectionalExperiment validation before forward
promotion projects its graduate and frozen inputs. Unchecked source copies cannot
discard invalid trial, gate or lineage relationships into a valid narrower position.
Existing absent lineage/holdout and None/partial/empty fundamental snapshots retain
their meanings; legacy required-snapshot refusals and all paper criteria remain.

ADR-155 hardens `data/fundamentals_pool.json`, the separate ADR-029 company-score record that feeds
cross-sectional factors. Each `FundamentalRecord` defensively freezes its flags, rejects non-finite
or out-of-range scores, constrains F-score to `[0, 9]`, and requires the combined score to equal the
quality/value product exactly when both legs exist. Merge revalidates existing and incoming rows
before deduplication; the durable JSON keeps flags as arrays and all prior field shapes unchanged.
ADR-373 separately requires finite numeric UndervaluationScore evidence at
validated construction/JSON and final producer return, preserving nullable
absence, finite values/coercions and existing flags/JSON shape. Nonfinite output
refuses rather than becoming unscored permission. Record-first hunt admission can
skip a symbol even with screening off, and a sweep shard may fail; prior provider
price acquisition can already occur. Unchecked copies, deep flag freezing,
score bounds and historical null recovery remain outside this correction (F316).
ADR-371 separately guards symbol projection: canonical CIK-keyed rows can share
a case-insensitive symbol label across companies. score_maps refuses multiple
distinct owners before missing-leg filtering; output keys keep original spelling.
The quality provider refuses only a requested ambiguous symbol, before frame
acquisition/search and without converting it to ordinary missingness. Existing
earlier value-provider ordering and same-CIK newest/tie behavior remain.
No source owner is inferred, pool row repaired or historical snapshot rewritten.

ADR-156 independently hardens the quality reports embedded by those research and forward claims.
Their issue/context graphs cannot drift under a stable report UUID, unsupported Python or non-finite
context leaves fail at validation, and memory/TimescaleDB writes revalidate unchecked copies.

---

## 5. The 8 quality checks (formal definitions)

Run by `DataQualityEngine` (`app/data/quality/`). All thresholds are configurable; defaults
shown. Checks FLAG potential issues — they do not guarantee correctness.

> **Build status:** implemented today = #1 survivorship (info), #2 split/dividend, #3
> corporate_action (ADR-113/114), #4 missing_bars, #5 price_anomaly, #6 stale_data (warnings),
> plus `insufficient_data`, `symbol_mismatch` (ADR-115), `duplicate_timestamp`, and
> `source_mismatch` (ADR-118) structural errors; #7 timezone is enforced at the PriceBar boundary.
> **NOT yet implemented:** #8 vendor_cross_validation (needs the Polygon adapter, Phase 3+).
> See ARCHITECTURE.md §0.6.

| # | Check id | What it flags | Default threshold | Severity |
|---|---|---|---|---|
| 1 | `survivorship_risk` | universe may exclude delisted symbols — **risk flag only, not solved** | n/a (always informational when universe is yfinance-sourced) | info |
| 2 | `split_dividend_consistency` | implausible `adj_factor` jump between consecutive bars | factor ratio outside [0.5, 2.0] step | warning |
| 3 | `corporate_action` | adjusted-price discontinuity suggesting delisting/merger/remap | adjusted-close gap > 50% (independent of adj_factor; ADR-114) | warning |
| 4 | `missing_bars` | gaps in the expected trading-day sequence | any missing expected session | warning |
| 5 | `price_anomaly` | single-bar move beyond threshold | abs(close-to-close) > 20% | warning |
| 6 | `stale_data` | symbol not updated within expected frequency | no new bar within N expected sessions (default 5) | warning |
| 7 | `timezone` | **enforced, not flagged** — non-UTC-coercible timestamp | naive timestamp at ingestion | error (raises ValidationError) |
| 8 | `vendor_cross_validation` | conflicting prices for a symbol across adapters | rel. diff > 1% on overlapping bars | warning |

Check 7 is enforced at the PriceBar boundary (§2), so by the time the engine runs, timestamps
are already UTC; the engine's role for tz is to confirm/record, not to coerce.

Before the time-series heuristics run, every non-empty list must contain exactly the normalized
symbol named by its `DataQualityReport` (ADR-115), exactly one bar per UTC timestamp, and exactly
one source matching the ingestion adapter (ADR-118). Mixed/mislabeled symbols, duplicate calendar
rows, or mixed/mislabeled sources emit structural errors and are not compared pairwise or stored by
the ingestion pipeline. Direct quality-engine callers that have no adapter identity may omit the
expected source, but a mixed-source list still fails. Pipeline reports persist the expected adapter
source even on a mismatch; direct checks derive source only from a non-empty homogeneous bar set.
Existing reports remain explicitly `None` rather than inferring history (ADR-135).

The ingestion pipeline also binds the adapter result to its requested half-open `[start, end)`
range (ADR-119). Any pre-start or end-inclusive/later timestamp emits `range_mismatch`, returns
before pairwise heuristics, and blocks the entire list from storage. Direct quality-engine callers
without an acquisition request may omit both expected bounds; supplying only one bound is invalid.
The request itself must contain two timezone-aware instants with `start < end` (ADR-132/133). The
pipeline enforces this before adapter access, and every public range-bearing API rejects the same
malformed interval before repository or adapter access; aware non-UTC offsets remain valid instants.

---

## 6. TimescaleDB storage (DDL)

Managed via Alembic migrations (`make migrate`). OHLCV is a hypertable.

```sql
-- price_bars: hypertable on timestamp_utc
CREATE TABLE price_bars (
    symbol        TEXT          NOT NULL,
    timestamp_utc TIMESTAMPTZ   NOT NULL,
    open          NUMERIC(18,6) NOT NULL,
    high          NUMERIC(18,6) NOT NULL,
    low           NUMERIC(18,6) NOT NULL,
    close         NUMERIC(18,6) NOT NULL,
    volume        BIGINT        NOT NULL,
    adj_factor    NUMERIC(10,6) NOT NULL,
    source        TEXT          NOT NULL,
    quality_flags JSONB,
    PRIMARY KEY (symbol, timestamp_utc, source)
);
SELECT create_hypertable('price_bars', 'timestamp_utc');
CREATE INDEX ix_price_bars_symbol_time ON price_bars (symbol, timestamp_utc DESC);

-- fundamentals: plain relational table
CREATE TABLE fundamentals (
    symbol      TEXT NOT NULL,
    report_date DATE NOT NULL,
    pe_ratio    NUMERIC, pb_ratio NUMERIC, ps_ratio NUMERIC, ev_ebitda NUMERIC,
    revenue     NUMERIC, net_income NUMERIC, market_cap NUMERIC,
    sector      TEXT, industry TEXT,
    source      TEXT NOT NULL,
    PRIMARY KEY (symbol, report_date, source)
);

-- data_quality_reports: one per ingested series; linked from ExperimentManifest
CREATE TABLE data_quality_reports (
    id         UUID PRIMARY KEY,
    symbol     TEXT        NOT NULL,
    source     TEXT,                    -- nullable only for legacy/direct unknown provenance
    checked_at TIMESTAMPTZ NOT NULL,
    passed     BOOLEAN     NOT NULL,
    issues     JSONB       NOT NULL
);
```

---

## 7. Mandatory query pattern

**Every** price query filters by `symbol`, `source`, AND a `timestamp_utc` range. Omitting the
symbol or range causes a full hypertable scan that times out on multi-year data (ADR-003).
Omitting source can combine multiple vendors at one timestamp or reuse the wrong adapter's cache
(ADR-134). No exceptions.

```sql
SELECT timestamp_utc, open, high, low, close, volume, adj_factor
FROM price_bars
WHERE symbol = :symbol
  AND source = :source
  AND timestamp_utc >= :start_utc
  AND timestamp_utc <  :end_utc            -- half-open [start, end)
ORDER BY timestamp_utc;                     -- ASC for backtests
```

- Ranges are half-open `[start, end)` to compose without double-counting boundaries.
- Source is the active adapter's exact canonical `Source`; ordinary reads never fall back across
  vendors. Explicit vendor cross-validation is a separate future operation.
- Ingestion verifies every returned bar belongs to the same half-open request before storage
  (ADR-119); repository filtering is not a substitute for adapter provenance validation.
- Bind parameters always (no string interpolation — injection + plan-cache).
- For "latest bar", still bound the range (e.g. last 7 days) then `ORDER BY ... DESC LIMIT 1`.

## Finite fundamental-screen minima (ADR-377 / FINDING-319)

FundamentalCriteria requires finite non-null min_revenue_growth_yoy and
min_net_margin at ordinary validated construction and JSON loading. NaN could
otherwise admit finite negative evidence through an enabled check. None still
disables that check; default zero, all finite values/coercions and screen
comparisons/reasons remain. This constructor contract does not revalidate
unchecked copies or certify FundamentalSnapshot numeric evidence/provenance.
No parser, provider fallback, search, graduation threshold, v14 or generated
record changes; no actual affected hunt or false graduate is established.

## Enabled fundamental metric validity (ADR-378 / FINDING-320)

An enabled screen_fundamentals check returns an explicit failure for NaN or
infinite metric evidence after its existing None branch. Finite comparisons and
missing-value reasons stay; disabled checks still ignore their metrics. No new
exception can become provider-fallback absence, and negative infinity stays vetoed.
Snapshot construction/parser/JSON remain unchanged; nonfinite numeric evidence
can still serialize as null. That durable loss and invalid-versus-unavailable
provider policy remain open under F320. No source-truth/PIT, historical effect,
threshold, search, v14 or generated-record change is claimed.

## Canonical fundamental snapshot validity (ADR-379 / FINDING-320)

FundamentalSnapshot requires finite values in all six numeric fields at validated
construction/JSON and parser return. Nullable fields, defaults, finite coercions
and JSON shape stay. Existing Experiment/store reconstruction refuses invalid
nested copies; invalid persisted numeric snapshots refuse on load. Three hunt
wrappers rethrow ValidationError before their existing ValueError/OSError-to-None
fallback, including already-rejected malformed nonnumeric fields. The universe
records per-symbol errors before search. Plain parser/availability ValueErrors,
OSError, history/Annual models and custom-provider fallbacks retain old semantics.
ADR-378's enabled consumer guards remain as defense for unchecked numeric copies.
Historical values lost to null are unrecoverable; no source-truth, PIT, universal
invalid/unavailable distinction, threshold or v14 change is claimed.

## Derived gross-profit measurability (ADR-380 / FINDING-321)

Only the history parser's revenue-minus-COGS fallback requires a finite result,
otherwise raising OverflowError before AnnualFundamentals/scoring. Native finite
subtraction and direct GrossProfit precedence stay. History providers propagate
this arithmetic error; the universe handles it per symbol before search. The
fundamental sweep counts/skips acquisition-time OverflowError and continues, also
covering existing huge-integer conversion overflow; other arithmetic exceptions
retain their old behavior. Earlier pool rows may remain under existing retention.
No recovery, None/zero fallback, broad Annual/history/scorer policy, FCF change,
threshold, v14, generated-record or general financial-score correctness claim.

## Annual fact selection limits (FINDING-322)

The shared selector uses FY/form metadata and latest filed row per reported fy;
input order resolves equal-filed collisions. It does not verify duration or
observation-period agreement. Synthetic mixed-period rows can change revenue and
screen verdict solely by row order, or bind an older end date to a newer fy.
Initial evidence used accepted synthetic shapes. Session5 added actual SEC
CompanyConcept rows through a reader artifact. Session21 freezes a complete raw
Apple CompanyFacts response: production first-tag precedence selects 91-day
FY2019/2020 revenue/EPS/net-income into history; latest FY2025 snapshot revenue
is annual. This resolves full-payload/tag/history exposure for one capture, not
population/run incidence. Under explicit synthetic prices of 10, six literal same-filing
annual substitutions change both own-history percentiles from 0 to 1/7 and the
composite score, while actual FCF-first growth/DCF stay exact. This is no actual-market,
admission or split-adjustment claim. Full bytes/attribution live in
`docs/evidence/FINDING-322/`; preserve them. Session22 adds a second frozen
Microsoft payload: unchanged first-tag precedence selects FY2018–2020 revenue,
net income and EPS quarters, with literal same-filing 365/366-day annual alternatives.
Latest FY2026 values are annual. Two chosen captures give no population/run/PIT
or current-error claim; no new prices, scores or financial substitutions are made.
Reporting changes no parser behavior. Runtime policy needs attributable frozen
vendor fixtures and a separate ADR/TDD, including instant balances, non-December
fiscal years and restatement ambiguity. ADR-116/117 adjacency is not period proof.

**Superseded in part by ADR-437 (2026-12-07).** FINDING-363 measured the incidence on 400
fresh names. 21.5% of selected revenue, NI and EPS rows were fourth-quarter rows. No
comparative-period rows were found. `_annual_facts` now admits a row with `start` and `end`
only if it lasts 350–380 days. Per fy, it keeps the latest filed row, then the latest `end`
within that filing. Instants (no `start`) are unchanged. The AAPL/MSFT captures above now
select the annual rows. Their tests in `test_selected_flow_facts.py` attest the new rows.

## Fiscal labels at valuation growth consumption (ADR-381 / FINDING-323)

The History/parser schema is unchanged. estimate_growth alone requires strictly
increasing fiscal_year labels for multi-row inputs, raising ValueError before
series selection. Empty/single-row growth stays None. Its CAGR denominator is
last label minus first label, not observation count minus one. This is conditional
label annualization and does not verify physical periods, PIT or missing years;
F322 stays open. DCF early base/shares returns can precede this consumption guard.
No generated data or historical inputs are reconstructed.

## ROA balance-period consumption limit (FINDING-324)

No History schema or parser change: the current quality scorer uses same-row
assets for ROA, whereas the cited paper uses beginning assets. Its ROA trend is
therefore a proxy; year-label adjacency does not certify balance-period identity.
Prior beginning assets need a third attributable balance observation. The
reporting-only clarification preserves runtime scores and generated records;
missingness, asset-domain, income-definition and F322 period policy need a
separate ADR/TDD before a correction. F324 session22 traces literal FY2020–22
Assets and annual FY2021/22 NetIncomeLoss in the frozen F322 payload: contiguous
dates and same-filing comparatives support a conditional beginning-assets trend
reversal. The unchanged offline prefix yields F-score 8 and quality 0.6675842309900554
but retains the 2025 citation envelope; it is not a PIT/historical production
record. Parsed numerator equivalence, population/run incidence and full paper
replication remain open. Exact source/ratio replay: `docs/evidence/FINDING-324/`.

## Attempted valuation growth-series validity (ADR-406 / FINDING-341)

estimate_growth keeps its short-history return, chronology-first validation and
fiscal-label span. In FCF/net-income/revenue order, each attempted series requires
all present observations finite before private CAGR eligibility; first invalid
value raises plain field/year-named ValueError for valuation growth. None/zero/
negative peers cannot hide another invalid present value. A qualifying earlier
series leaves lower-priority inputs unvalidated. Private native arithmetic,
finite eligibility, DCF early base/shares returns and schemas remain unchanged.
No catch/fallback/recovery or output-finiteness policy is added. Finite-derived
overflow/underflow/rounding, single-year DCF base validity, physical periods/PIT
and historical repair remain separate. No thresholds, v14 or generated-data change.

## Ordinary DCF configuration validity (ADR-382 / FINDING-325)

The DcfAssumptions model's four floating fields are finite on ordinary validated
construction and dictionary/JSON reload, including raw nested result inputs.
This preserves the nonnullable float JSON shape rather than serializing invalid
knobs to null. Existing instances/unchecked copies are separate; no new schema
field, coercion/range/count policy, default, arithmetic or provider fallback is
adopted. Complete disclosure and historical lost settings are not reconstructed.

## Finite numeric safety components (ADR-384 / FINDING-326)

SafetyScore requires finite non-null leverage_ratio/current_ratio at ordinary
construction and JSON validation, including financial_safety producer returns.
None, finite coercions, signed values and native formulas/clip thresholds stay.
Producer ValidationError propagates before quality clipping or distress comparison;
make_distress_provider keeps evaluation outside its acquisition fallback. A valid
insolvency veto plus invalid liquidity now refuses, never becomes unscored None.
A sweep scoring refusal may fail the shard before output; no skip/recovery policy
is added. Annual/history inputs, retained-earnings NaN-to-bool, nonfinite operands
producing finite ratios, unchecked instances and historical evidence stay outside
this numeric boundary. No threshold, accounting-v14 or generated-data change.

## Latest-year financial-safety input consumption (ADR-385 / FINDING-327)

financial_safety requires every present latest-year total_assets, total_equity,
total_current_assets, total_current_liabilities and retained_earnings value finite,
in that order, before arithmetic/comparisons and existing missing/zero shortcuts.
The first invalid field raises plain ValueError; None itself remains valid but
cannot hide another invalid operand. Consumer errors remain outside the distress
provider acquisition fallback; sweep scoring can fail before output. ADR-384
still refuses overflow from finite operands with ValidationError. Empty history,
finite native formulas/ranges/thresholds and global Annual/history schemas stay.
Older years, other fields/scorers, PIT/period claims and unchecked provenance are
outside this consumer guard; no historical evidence is recovered.

## Latest-year distress profitability inputs (ADR-404 / FINDING-339)

financial_distress preserves its empty-history return and existing financial_safety
evaluation first. After safety succeeds, present latest net_income and then
operating_cash_flow must be finite before sign comparisons. The first invalid
field raises plain ValueError naming financial distress; None cannot hide a
different invalid present operand, even when a veto would otherwise be impossible.
Safety source/finite-derived errors retain precedence. Provider consumer evaluation
stays outside acquisition recovery, so refusal propagates without None fallback.
Finite comparisons/reasons/order, missingness, older rows, global schemas and hunt
error handling stay. No thresholds, accounting-v14, generated records or frozen
evidence change; finite ratio precision and source-period/PIT truth remain separate.

## Latest-year gross-profitability operands (ADR-405 / FINDING-340)

gross_profitability keeps empty-history None, then requires present latest
gross_profit followed by total_assets finite before shared division/None/zero
shortcuts. Plain ValueError names the first invalid field and gross profitability;
None cannot hide an invalid present peer. Finite native division, signed/zero/
negative operands, older rows, global schemas and callers stay. Composite order
remains Piotroski, GP, safety: single-year GP refusal can now precede safety errors;
two-year Piotroski refusal still occurs first. No catch/fallback or recovery is added.
Finite-derived ratio overflow/underflow/rounding and existing record output refusal
remain separate from raw-input validity. No thresholds, search/gate/v14 identity,
generated records or frozen evidence change; source-period/PIT truth stays separate.

## Active Piotroski input consumption (ADR-389 / FINDING-330)

After the existing fewer-than-two-row zero return, piotroski_f_score preflights
present latest net_income,total_assets,operating_cash_flow,long_term_debt,
total_current_assets,total_current_liabilities,gross_profit,revenue, in that order.
Only adjacent fiscal labels add latest shares_diluted and prior net_income,
total_assets,long_term_debt,total_current_assets,total_current_liabilities,
gross_profit,revenue,shares_diluted. A first invalid value raises named plain
ValueError before ratios/boolean/missing/zero shortcuts; None itself stays valid.
Prior OCF/older rows/gap-disabled prior and share inputs stay ignored. Quality calls
F-score first, so this error may precede safety; sweep scoring may abort before
output. No new fallback/skip policy, global Annual/history/shared-ratio change,
finite formula/threshold/F324 ROA correction or historical repair is adopted.
Finite-derived ratio overflow and period/PIT truth remain separate limitations.

## Computed Piotroski ratio validity (ADR-390 / FINDING-331)

After its existing eleven native ratio assignments, piotroski_f_score requires
every present result finite before score booleans. First failure in assignment
order raises plain ValueError naming roa_t/roa_p/cfo_over_assets_t/lev_t/lev_p/
cr_t/cr_p/gm_t/gm_p/at_t/at_p. ADR-389 raw guards still precede division. Latest
ratios remain checked across fiscal gaps; prior ratios stay None when disabled.
Short histories, None/zero denominators, shared _ratio and native finite scores
stay. Consumer refusal can precede safety and abort sweep output; no fallback.
F331 remains open for finite underflow and rounding ties: this is no exact-real
comparison, paper/PIT certification or historical repair. No thresholds, v14,
generated records or frozen cohorts change.

## Nonzero Piotroski quotients rounded to zero (ADR-395 / FINDING-331)

After the complete ADR-390 finiteness loop, an additional ordered local guard
refuses a present zero ratio with two present nonzero original operands. Both
signed quotient zeros refuse; true signed-zero numerators remain valid. Plain
ValueError names the ratio and Piotroski F-score. Existing raw/nonfinite error
precedence, short history, None/zero denominators and gap-disabled prior ratios
stay; latest ratios are checked across gaps. Quality/record errors can abort
sweep output, with no fallback or skip. Shared division, native comparisons and
thresholds are unchanged. Nonzero subnormal projection and ordinary rounding
ties remain open; no exact score recovery, period/PIT or historical repair claim.

## Exact Piotroski pair predicates (ADR-397 / FINDING-331)

After all raw/nonfinite/zero-underflow guards, six available ratio-pair native
strict predicates must agree with exact accepted-operand Fraction predicates.
Integral scalars normalize viaint; other scalars use their native exact
as_integer_ratio protocol without float projection. A valid pair contains two
nonboolean Integral values and a nonzero denominator. Standard protocol exactness
is assumed; arbitrary custom method truthfulness is not certified. Unsupported
active precision refuses explicitly, adding an availability restriction.
Named plain ValueError propagates; no boolean/score replacement or skip occurs.
Existing signal order, missing/gap/short semantics and signed denominators remain;
latest accrual stays active across gaps. Accepted float truth does not recover
upstream decimal/source/PIT truth or correct F324's same-year ROA proxy. No shared
_ratio, raw signal, schema, threshold, v14 or generated-record change.

## Computed valuation multiples before ranking (ADR-398 / FINDING-334)

_ranked requires each present current multiple and every selected historical
multiple finite before missing-current/thin-history shortcuts. Named plain
ValueError identifies current P/E, historical P/E[ordinal], current P/S or
historical P/S[ordinal], in that order; ordinal counts selected entries from0.
The P/E stage still precedes P/S arithmetic. Invalid computed history refuses
even when current is absent or history is thin, an explicit availability cost.
No filtering/recovery/None substitution occurs. Eligibility, native formulas,
strict ranks, counts, flags and thresholds remain. Refusal precedes DCF/output
validation; record quality still runs first and sweep output may abort. Provider
acquisition fallback stays separate. Generic percentile_rank/direct constructors,
raw invalid operands yielding finite results, finite rounding/underflow and
source-period/PIT truth remain outside; no historical/generated repair or v14 change.

## Fundamental-pool filing attribution limit (FINDING-335)

FundamentalRecord keeps company identifiers, the latest selected fiscal-year
label, scores, flags and optional SIC metadata. compute_fundamental_record drops
the input history's entity/form/accession/URL/source envelope and any valuation
citation; records have no retained filing citation or established as-of timestamp.
Merge chooses the higher fiscal-year label, with incoming winning ties, rather
than establishing filing freshness. score_valuation retains four envelope fields
but separately defaults source to SEC EDGAR. These are reporting qualifications;
runtime scores, schema fields and merge behavior stay. Future nullable envelope
retention requires separate ADR/TDD/legacy-absence policy and would not certify
each fact's period, accession or PIT availability. F322 remains separate; no
historical/generated citation recovery, source fetch or threshold change occurs.

## Supplied fundamental-history citation retention (ADR-399 / FINDING-335)

New compute_fundamental_record results retain history_citation, including empty
histories. Seven required strict scalars copy symbol/cik/entity_name/form/
accession_number/source_url/source faithfully. The frozen, extra-forbidden nested
model always revalidates; its symbol/CIK must match the outer record. Unknown
legacy None is omitted in Python/JSON dumps; present metadata round-trips.
Scoring precedes attachment and keeps its error precedence. Merge keeps the
complete higher-year/incoming-tie winner, even when a legacy tie loses known
attribution; no cross-record citation borrowing. Older writers may discard new
metadata. This supersedes the prior new-producer omission qualification only;
per-fact/period/PIT, source authenticity, price/code provenance, as-of time and
filing freshness remain unestablished. No inferred historical citation, numeric
score/flag, schema-field removal, threshold, fingerprint or v14 change occurs.

## Supplied valuation source labels (ADR-400 / FINDING-336)

score_valuation now passes history.source to its final model, retaining supplied
validated strings exactly, including empty strings. The public model's SEC EDGAR
default and historical labels stay. Earlier computation/refusals still precede
construction; malformed unchecked source can newly fail final string validation
alongside other output errors, with no fallback or promised final error ordering.
Provider scoring stays outside acquisition recovery. This supersedes the prior
new-producer source-default caveat only; labels do not authenticate sources or
certify fact/period/PIT, price or code provenance. No numeric, schema/default,
threshold, fingerprint, v14, generated-history or cohort change occurs.

## Consumed valuation multiple operand validity (ADR-401 / FINDING-337)

compute_multiples checks nonfinite operands at their existing first numeric use,
returning finite originals without projection. P/E EPS/price and historical
price/EPS, then P/S revenue/price/shares and historical price/shares/revenue
retain branch/traversal order. None checks alone do not consume numbers; dormant
fields remain untouched. NaN/infinity in reached eligibility comparisons now
refuse by named plain ValueError rather than changing the ranking population.
Current P/S revenue precedes price then shares; finite nonpositive current shares
stay valid. Existing computed-result guards, finite expressions/flags/counts/
ranks, provider/hunt error handling and quality-before-valuation stay. No shared
schema/type policy, recovery, source/PIT truth, precision, historical/generated
repair, threshold, fingerprint, v14 or cohort change is adopted.

## Resolved backend DCF settings retention (ADR-402 / FINDING-325)

New score_valuation output retains actual intrinsic.assumptions, including
default and unsuccessful DCF outcomes. Optional dcf_assumptions=None remains
unknown/omitted for legacy/direct absence. Local before-field reconstruction
through unchanged DcfAssumptions requires exact finite canonical round-trip
JSON, returning a detached frozen model and refusing default injection, ignored
extras or unchecked coercions. Finite existing bounds/horizons stay. Attachment
follows old computations; malformed unchecked metadata can newly refuse even
when old DCF shortcuts skipped knobs, without fallback or final-error-order
promise. Existing Experiment/store dumps preserve it. This is backend settings
attribution, not score binding/full replay/source/PIT/code certification.
FundamentalRecord, projected API/UI disclosure and old-writer retention remain
separate; never infer historical defaults or rewrite generated data. No numeric
formula, threshold, fingerprint, v14 or cohort change is adopted.

## Consumed DCF share validity (ADR-407 / FINDING-342)

dcf_intrinsic_value checks each present latest shares_diluted operand finite
after existing missing/nonpositive base returns and before share eligibility.
Nonfinite shares raise plain field/year-named ValueError for DCF; None and finite
nonpositive shares retain their flagged returns. Historical shares and inactive
fields remain untouched. Native finite arithmetic, growth, assumptions, schemas
and consumer exceptions stay. This prevents infinity becoming zero or missingness;
it does not certify raw base validity, derived precision, periods/PIT or source
truth. No production incidence, admission effect, threshold, v14, generated-data
or frozen-cohort change is established.

## Selected DCF base validity (ADR-408 / FINDING-343)

After base/proxy selection and the no-base return, DCF requires the selected
latest base finite before its nonpositive test. Plain field/year-named ValueError
identifies free_cash_flow or net_income and DCF base. This intentionally replaces
nonfinite-base early returns preserved by ADR-406/407; refusal now precedes
shares, chronology and growth. Earlier caller quality/multiple refusals remain.
None and finite nonpositive bases retain their returns; present invalid FCF
cannot select a proxy, and valid FCF leaves inactive net income alone. Historical
growth policy, native finite arithmetic, schemas, assumptions and exception
boundaries stay. No source/PIT, derived-precision, incidence or admission claim,
threshold, v14, generated-data or frozen-cohort change is made.

## Final DCF share-division zero loss (ADR-409 / FINDING-344)

After unchanged native equity accumulation, compute per-share division once and
refuse plain ValueError when nonzero equity produces either signed zero quotient.
Genuine zero equity and every nonzero native quotient, including subnormals,
retain prior behavior. Early base/share returns, raw guards, chronology/growth,
settings, schemas and earlier arithmetic/errors stay. No None fallback/recovery;
existing record/provider propagation and per-symbol hunt error policy remain,
while sweep scoring can fail before output. Earlier arithmetic zero loss,
nonzero rounding and source/PIT truth are separate. No threshold, fingerprint,
v14, generated record, frozen cohort or historical reconstruction change.

## Period DCF discount zero loss (ADR-410 / FINDING-345)

Within each projection period, compute the native factor and discounted flow once.
Nonzero projected flow yielding zero quotient with a finite factor raises a named
period ValueError before accumulation. Genuine projected zeros and nonzero/
subnormal quotients, unchecked infinite factors and no-loop horizons retain prior
behavior. Native power/division errors before the guard remain; reached earlier
loss refusal can preempt later errors. No recovery or new setting/schema bounds. Earlier projection
zeros, terminal loss, cancellation and nonzero rounding remain separate. Custom
provider errors propagate into per-symbol hunt failures before downstream acquisition;
no default-record incidence is established. No threshold, fingerprint, v14,
generated record, frozen cohort or historical repair changes.


## Terminal DCF quotient zero loss (ADR-411 / FINDING-346)

The native terminal numerator and denominator are computed once before their
unchanged division. A nonzero numerator yielding signed zero terminal value with
a finite denominator refuses by named ValueError before final terminal discounting.
This includes loss when period PV remains nonzero. True numerator zeros, nonzero/
subnormal quotients, infinite native denominators and ordinary no-loop horizons
retain native behavior. ADR-410's two terminal-only loss controls intentionally
now refuse without removing their cases. Earlier errors propagate; reached new
refusal may preempt later power/metadata errors. Earlier multiplication/projection
loss, later terminal discount loss, cancellation and nonzero rounding stay separate.
No precision recovery, setting bounds or consumer fallback is introduced; custom
provider errors become hunt failures before downstream acquisition/search, screen
off or on. No default-record/vendor incidence, source/PIT truth, threshold,
fingerprint, v14, generated record or frozen-cohort change is established.


## Final terminal DCF discount zero loss (ADR-412 / FINDING-347)

The final native terminal discount factor and quotient are evaluated once.
Nonzero terminal value yielding signed zero discounted value with a finite
factor refuses before accumulation, including loss with nonzero period PV.
True zeros, nonzero/subnormal terminal quotients, infinite unchecked factors and
ordinary no-loop horizons stay native. ADR-410's two original signed period-
subnormal inputs now explicitly refuse lost terminal terms; separate genuine-
zero-terminal controls preserve those signed period subnormals. Earlier guards
and native power/division errors retain priority; new reached refusal may preempt
later share/metadata errors. Earlier multiplication/projection/subtraction loss,
cancellation, nonzero rounding and source/PIT truth remain separate. No recovery,
setting bounds, thresholds or consumer fallback changes. Custom-provider errors
become per-symbol hunt failures before downstream acquisition/search, screen on
or off. No default-record/vendor incidence, fingerprint, v14, generated record
or frozen-cohort change is established.

## Selected revenue/earnings period attribution (ADR-419)

Optional AnnualFundamentals.flow_facts retains selected revenue/net_income/EPS
(tag,unit,original-present fy/fp/form/filed/accn/start/end/frame/val JSON keys).
Finite JSON is detached/immutable; absent/null/original types remain distinct.
Optional FundamentalRecord.flow_fact_history carries normalized fiscal labels
and the exact supplied graph in year order whenever any is known; unknown years
stay explicit and wholly unknown legacy/direct/empty histories omit the field.
No numeric/selector, annual-duration, period alignment or PIT correction follows.
New metadata may refuse malformed JSON formerly ignored. Existing whole-winner
merge never borrows evidence; frozen/generated historical records remain unchanged.

## Original filing anchor witness (ADR-420 / FINDING-322)

One frozen Apple FY2019 original-filing capture now supplies DEI annual/fiscal
anchors and same-document revenue contexts absent from the CompanyFacts captures.
The known annual USD 260.174 billion and quarter USD 64.040 billion are separately bound to
issuer 320193, USD units and explicit dimensionless intervals. Raw acceptance,
filed and change labels remain distinct, unzoned source claims. Evidence and
portable offline reproduction live in docs/evidence/FINDING-322/AAPL-2019-original-filing/.
This fixes no production selector, score, availability/PIT panel or old cohort.
A future coherent opt-in annual-flow/instant-balance/availability policy requires
separate ADR/TDD/review; no guessed duration band or per-accession mining chain.

## Explicit annual anchor evaluation (ADR-421)

The opt-in anchored evaluator requires one externally audited original10-K/FY
nontransition annual interval/accession/issuer plus original-source and CompanyFacts
SHA256/URL/aware observed-time provenance. It checks actual CompanyFacts bytes and
issuer, then refuses as-of before either observation. Raw header labels do not
become historical public availability. All flows (including weighted shares) use
exact accession/start/end; balances require same accession/end and absent start.
First eligible ordered tag wins only if all eligible exact numeric values agree;
canonical source-row order preserves duplicates/absence. Missing optionals remain
None, required revenue refuses. Wrapper retains aligned history, no-price record,
source rows/missingness and provenance. These are supplied/aggregate source claims;
only revenue has ADR420's independent original-XBRL witness. Defaults stay.

## Finite current two-year coverage protocol (ADR-422)

One source-only study tests a frozen five-issuer roster with two original annual
anchors each. Its nonproduction harness must preserve full request/selection/
anchor/field evidence and actual observed-source availability; six supported DEI
claims, issuer/accession/report bindings and physical continuity precede quality
scoring. Accession prefix is submitter identity, not necessarily issuer identity.
Absent optional facts stay absent; strict coverage needs all 13 financial model
outputs, not every raw alternative concept. No current-price/value or historical
PIT claim follows. One reviewed frozen method and source attempt only; unsupported
source coverage and invalid-method outcomes remain separate, never retried.

ADR422 terminal closure (W45session9): NOTRUN/EXPIRED. Its fixed Nov7,2026
11:00UTC start window elapsed before final harness approval/START; registered
root and PRE manifest absent at recovery. Original protocol/roster and unfinished
offline methods are preserved in docs/evidence/ADR-422/, not adopted production
capability. Coverage and alpha remain NOT MEASURED. Never renew, retry, reroot or
replace the expired study; do not treat offline tests as target observations.

## Attributed beginning-assets ROA opt-in (ADR-423)

A separate network-free evaluator binds actual CompanyFacts bytes/CIK and an
aware observed-source cutoff to two supplied annual intervals, two literal USD
NetIncomeLoss groups and five Assets groups at three dates. Original closings
and same-filing comparatives must agree exactly before projection. Positive
Assets, exact period/accession/metadata agreement and complete supplied-history
hash/scalar bindings precede explicit scoring. Full original row keys and
history envelope remain. These are aggregate source claims, not audited DEI,
paper-numerator equivalence, unrelated-period or historical PIT proof.
Annual.period_end is revenue-derived and cannot establish these ROA dates.
Default parsers/schemas stay unchanged; optional ROA evidence travels with new
quality and no-price records, omitted when unknown; priced opt-in refuses.

## Prospective sealed-source evaluation (ADR-424)

Actual418 source attempts require pinned7048 active source-policy hash equality,
actual dependency/code/Decimal/default configuration identities and a durable
exclusive START before provider construction. Preserve original canonical bars,
full DQ report/warnings/UUID/time and passing dataset evidence; exactly64 ordered
sealed labels on each of413 series, no repair/drop/fill. Expected source failures
terminate UNEVALUABLE without subset economics. Storage/unexpected method errors
leave incomplete starts, never fabricated source outcomes. Window crossing stops
INCOMPLETE without another request or account output. No current source calls or
registered-root creation; synthetic injection refuses the production root.

ADR425 corrects the prepublication strict screen: exact Fraction means of original
canonical Decimal endpoint price ratios and fixed cost1/1000 determine net excess
and all-three strict positivity. Native funded_hold companion reports stay exact
to their old implementation; rational return/contrast strings retain the new
authoritative screen evidence. Display net_excess projects exact contrasts and
may differ from subtracting native report scalars; no epsilon or threshold change.

## Original-filing historical pilot (ADR453; scientific tag452)

Separate historical_original/historical_vendor bind original complete-SGML byte
slices, original DOM references, fixed US-GAAP precedence and two audited annual
contexts of350–380days each. Decoder preserves exact binary64/int/tag/timezone
payloads; only native America/New_York/US-Eastern historical labels are projected
to the fixed modeled exchange closes. Full-span actions remain separate from
post-2023 quote content. Private vendor caches and SPY's presealed NY timezone
avoid known shared-cache/current-SPY-bootstrap requests. No default431 or pinned
prospective input policy changed. This is conditional source capability, not
vendor truth or survivor-free PIT certification. Actual pilot evidence, failure
lessons and exposed roles are permanently quarantined from ADR454; only exact
pre-target code/fixture versions in ADR453's reviewed registry are reusable.
See FINDING380's outcome-free pointer, not the actual package, for routing.
