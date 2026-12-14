"""One shard of the fundamental discovery sweep (ADR-029 Layer 3).

Usage: PYTHONPATH=. uv run python scripts/fundamental_sweep.py SHARD_INDEX N_SHARDS OUT_DIR

Walks shard `SHARD_INDEX` of `N_SHARDS` of the FULL SEC CIK universe (every US public filer, from
SEC's company_tickers map), fetches each company's fundamentals history from EDGAR (free, no key),
computes a `FundamentalRecord` (quality always; value when a recent price is available), and writes
THIS shard's records to OUT_DIR/fundamentals_shard_{index}.json (its own file — no write race). A
matrix of N shards works through the whole universe over time; the consolidation job folds them into
`data/fundamentals_pool.json`. Fundamentals update quarterly, so a slow full sweep + revisit is right.

Live network (EDGAR + best-effort yfinance price); local-only / cloud matrix, never in CI. Per-symbol
errors (ETFs with no 10-K, delisted tickers, EDGAR/yfinance hiccups) are recorded and skipped so one
bad name never crashes the shard — the same resilience the price hunt learned the hard way.
"""

import json
import sys
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from app.data.fundamentals import FundamentalsHistory
from app.data.sources.edgar import SecEdgarFundamentalsSource, SicClassification
from app.data.sources.retry import CLOUD
from app.data.sources.yfinance_splits import SplitAwareYFinanceAdapter
from app.research.fundamentals.record import FundamentalRecord, compute_fundamental_record
from app.research.fundamentals.staleness import STALE_FISCAL_YEAR_FLAG, is_stale_fiscal_year
from app.research.lab.sharding import shard_universe
from app.research.valuation.price_join import (
    SplitEvent,
    attach_filing_basis_prices,
    is_clean_split,
)

USER_AGENT = "QuantForge-research-bot"
_EDGAR_MIN_INTERVAL_S = 0.15  # SEC asks for <= 10 req/s; stay well under.
UNPRICED_FLAG = "no current price — value not scored (ADR-443)"


def _price_series(
    adapter: SplitAwareYFinanceAdapter, symbol: str, since: date, now: datetime
) -> tuple[list[tuple[date, float]], list[SplitEvent]]:
    """Best-effort ascending dividend-unadjusted (date, close) series (ADR-428) from `since` to
    `now`, plus the vendor split events from the same download (ADR-429), for joining onto each
    fiscal year's period end (ADR-022/FINDING-052). Any failure (rate limit, delisting) -> empty
    series, which degrades the record to quality-only rather than crashing the sweep."""
    start = datetime.combine(since, datetime.min.time(), tzinfo=UTC)
    try:
        bars, splits = adapter.fetch_bars_and_splits(symbol, start, now)
    except (ValueError, OSError):
        return [], []
    # attach_fiscal_year_prices/asof_close require ascending order and raise otherwise; don't trust
    # the adapter's raw return order (bars_to_frame and the in-memory repository both sort
    # defensively for the same reason rather than assuming vendor order).
    ordered = sorted(bars, key=lambda b: b.timestamp_utc)
    # Valuation divides by EDGAR per-share figures, which are never dividend-restated, so undo
    # the canonical dividend back-adjustment (ADR-428). Split basis is applied later (ADR-429).
    closes = [(bar.timestamp_utc.date(), float(bar.close / bar.adj_factor)) for bar in ordered]
    return closes, splits


def _join_prices(
    adapter: SplitAwareYFinanceAdapter, symbol: str, history: FundamentalsHistory, now: datetime
) -> tuple[FundamentalsHistory, float | None]:
    """Fetch a price series spanning `history`'s fiscal years and join it on (ADR-022), so the
    own-history P/E and P/S percentile legs of UndervaluationScore are actually computable —
    passing only the latest close (the prior behavior) left every year's `price` None, which
    `compute_multiples` requires to build its percentile history (FINDING-052). Falls back to a
    14-day latest-close-only window (old behavior, quality-only percentile legs) when no year has
    a `period_end` to anchor the series start on. Prices are in each filing's split basis
    (ADR-429); a clean split inside the fallback window leaves no current price."""
    since = min((y.period_end for y in history.years if y.period_end is not None), default=None)
    if since is None:
        price, splits = _price_series(adapter, symbol, (now - timedelta(days=14)).date(), now)
        if not price or any(is_clean_split(ratio) for _, ratio in splits):
            return history, None
        return history, price[-1][1]
    closes, splits = _price_series(adapter, symbol, since, now)
    if not closes:
        return history, None
    return attach_filing_basis_prices(history, closes, splits)


def _score_record(
    history: FundamentalsHistory,
    price: float | None,
    sic_description: str | None,
    sic_code: str | None,
    as_of: date,
) -> FundamentalRecord:
    """Score one company; a stale latest fiscal year gets no price, so no value score (ADR-436).
    A non-stale record without a current price is flagged rather than silently quality-only
    (ADR-443)."""
    if not history.years or not is_stale_fiscal_year(history.years[-1].fiscal_year, as_of):
        record = compute_fundamental_record(history, price, sic_description, sic_code)
        if price is None and history.years:
            return record.model_copy(update={"flags": (*record.flags, UNPRICED_FLAG)})
        return record
    record = compute_fundamental_record(history, None, sic_description, sic_code)
    return record.model_copy(update={"flags": (*record.flags, STALE_FISCAL_YEAR_FLAG)})


def _sic_classification(edgar: SecEdgarFundamentalsSource, symbol: str) -> SicClassification:
    """Best-effort SIC classification, code + description (ADR-095/146). Any failure -> both None,
    same degrade-not-crash shape as `_price_series` — a missing classification is not worth losing
    the whole record over."""
    try:
        return edgar.fetch_sic(symbol)
    except (ValueError, OSError, KeyError):
        return SicClassification(code=None, description=None)


def _identity_fault(requested_cik: int, history: FundamentalsHistory) -> str | None:
    """Why EDGAR's response cannot be scored as the requested issuer, or None (ADR-461). The
    parser maps an absent `cik` to 0, so absent and zero share one class."""
    if requested_cik <= 0 or history.cik <= 0:
        return "missing_or_zero"
    if history.cik != requested_cik:
        return "mismatch"
    return None


def _needs_price(record: FundamentalRecord) -> bool:
    return UNPRICED_FLAG in record.flags


def _retry_unpriced(
    adapter: SplitAwareYFinanceAdapter,
    records: list[FundamentalRecord],
    pending: list[tuple[int, str, FundamentalsHistory, SicClassification]],
    now: datetime,
) -> int:
    """One more price attempt per first-pass-unpriced symbol, once the vendor session is warm
    (ADR-443); replace the record only when it is now priced. Returns the number recovered."""
    recovered = 0
    for index, symbol, history, sic in pending:
        joined_history, price = _join_prices(adapter, symbol, history, now)
        if price is None:
            continue
        records[index] = _score_record(joined_history, price, sic.description, sic.code, now.date())
        recovered += 1
    return recovered


def main() -> None:
    shard_index = int(sys.argv[1])
    n_shards = int(sys.argv[2])
    out_dir = Path(sys.argv[3])

    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    adapter = SplitAwareYFinanceAdapter(retry=CLOUD)
    symbols = shard_universe(edgar.primary_tickers(), n_shards, shard_index)
    now = datetime.now(UTC)

    print(
        f"Fundamental sweep shard {shard_index}/{n_shards}: {len(symbols)} companies (EDGAR)...\n"
    )
    records: list[FundamentalRecord] = []
    pending: list[tuple[int, str, FundamentalsHistory, SicClassification]] = []
    errors = 0
    no_annual = 0
    identity_faults = {"missing_or_zero": 0, "mismatch": 0}
    for symbol in symbols:
        try:
            history = edgar.fetch_history(symbol)
        except (ValueError, OSError, KeyError, OverflowError):
            errors += 1
            continue
        finally:
            time.sleep(_EDGAR_MIN_INTERVAL_S)
        if not history.years:
            no_annual += 1
            continue  # no annual fundamentals (ETF/index) -> nothing to score
        fault = _identity_fault(edgar.cik_for(symbol), history)
        if fault is not None:
            identity_faults[fault] += 1
            continue
        joined_history, price = _join_prices(adapter, symbol, history, now)
        try:
            sic = _sic_classification(edgar, symbol)
        finally:
            time.sleep(_EDGAR_MIN_INTERVAL_S)  # a second EDGAR call per symbol (ADR-095)
        record = _score_record(joined_history, price, sic.description, sic.code, now.date())
        if _needs_price(record):
            pending.append((len(records), symbol, history, sic))
        records.append(record)

    recovered = _retry_unpriced(adapter, records, pending, now)
    print(
        f"identity faults: {sum(identity_faults.values())} "
        f"(missing_or_zero {identity_faults['missing_or_zero']}, "
        f"mismatch {identity_faults['mismatch']}); no annual facts: {no_annual}"
    )
    print(f"unpriced after first pass: {len(pending)}; recovered by second pass: {recovered}")

    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"fundamentals_shard_{shard_index}.json"
    payload = [r.model_dump(mode="json") for r in records]
    out_file.write_text(json.dumps(payload, indent=2) + "\n")

    scored = sum(1 for r in records if r.quality_score is not None)
    print(
        f"shard {shard_index}: {len(records)} record(s) ({scored} scored), {errors} error(s) "
        f"-> {out_file}"
    )


if __name__ == "__main__":
    main()
