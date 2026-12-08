"""ADR-443: the sweep retries unpriced symbols once at shard end and flags the ones still unpriced."""

import importlib
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
from app.data.models.price_bar import PriceBar
from app.data.sources.edgar import SicClassification

sweep = importlib.import_module("scripts.fundamental_sweep")

_NOW = datetime(2026, 12, 8, 2, tzinfo=UTC)
_SIC = SicClassification(code=None, description=None)


def _history(fy: int = 2025, symbol: str = "AAA") -> FundamentalsHistory:
    return FundamentalsHistory(
        symbol=symbol,
        cik=1,
        entity_name="A Co",
        form="10-K",
        accession_number="a",
        source_url="u",
        years=(
            AnnualFundamentals(
                fiscal_year=fy,
                period_end=date(2026, 12, 1),
                revenue=1000.0,
                eps=2.0,
                shares_diluted=100.0,
                free_cash_flow=300.0,
            ),
        ),
    )


def _bar() -> PriceBar:
    return PriceBar(
        symbol="AAA",
        timestamp_utc=datetime(2026, 12, 4, 21, tzinfo=UTC),
        open=Decimal("20"),
        high=Decimal("20"),
        low=Decimal("20"),
        close=Decimal("20"),
        volume=1,
        adj_factor=Decimal("1"),
        source="yfinance",
    )


class _Flaky:
    """Empty on the first `failures` calls per symbol, then one bar."""

    def __init__(self, failures: int) -> None:
        self.failures = failures
        self.calls: dict[str, int] = {}

    def fetch_bars_and_splits(
        self, symbol: str, start: datetime, end: datetime
    ) -> tuple[list[PriceBar], list[tuple[date, float]]]:
        self.calls[symbol] = self.calls.get(symbol, 0) + 1
        if self.calls[symbol] <= self.failures:
            raise ValueError("empty download")
        return [_bar()], []


def _first_pass(adapter: _Flaky) -> Any:
    joined, price = sweep._join_prices(adapter, "AAA", _history(), _NOW)
    return sweep._score_record(joined, price, None, None, _NOW.date())


def test_score_record_given_no_price_flags_unpriced() -> None:
    record = sweep._score_record(_history(), None, None, None, _NOW.date())
    assert sweep.UNPRICED_FLAG in record.flags
    assert record.value_score is None


def test_score_record_given_price_has_no_unpriced_flag() -> None:
    record = sweep._score_record(_history(), 20.0, None, None, _NOW.date())
    assert sweep.UNPRICED_FLAG not in record.flags


def test_score_record_given_stale_year_keeps_only_the_stale_flag() -> None:
    record = sweep._score_record(_history(fy=2020), None, None, None, _NOW.date())
    assert sweep.UNPRICED_FLAG not in record.flags
    assert sweep.STALE_FISCAL_YEAR_FLAG in record.flags


def test_retry_unpriced_recovers_a_transient_failure() -> None:
    adapter = _Flaky(failures=1)
    first = _first_pass(adapter)
    assert sweep.UNPRICED_FLAG in first.flags
    records = [first]
    recovered = sweep._retry_unpriced(adapter, records, [(0, "AAA", _history(), _SIC)], _NOW)
    assert recovered == 1
    assert records[0].value_score is not None
    assert sweep.UNPRICED_FLAG not in records[0].flags
    assert adapter.calls["AAA"] == 2


def test_retry_unpriced_keeps_the_flagged_record_when_still_unpriced() -> None:
    adapter = _Flaky(failures=5)
    first = _first_pass(adapter)
    records = [first]
    assert sweep._retry_unpriced(adapter, records, [(0, "AAA", _history(), _SIC)], _NOW) == 0
    assert records[0] is first
    assert adapter.calls["AAA"] == 2  # exactly one retry


def test_needs_price_is_true_only_for_the_unpriced_flag() -> None:
    assert sweep._needs_price(sweep._score_record(_history(), None, None, None, _NOW.date()))
    assert not sweep._needs_price(sweep._score_record(_history(), 20.0, None, None, _NOW.date()))
    assert not sweep._needs_price(
        sweep._score_record(_history(fy=2020), None, None, None, _NOW.date())
    )
