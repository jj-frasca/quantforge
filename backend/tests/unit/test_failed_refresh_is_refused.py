"""A refresh that fails must not leave a cut-off price history to be served as a full one."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException

from app.api.v1.backtest import _benchmark_comparison, _load_frame
from app.data.models import PriceBar
from app.data.sources.base import DataSourceAdapter
from app.data.storage.memory import InMemoryPriceBarRepository
from app.research.frames import bars_to_frame

START = datetime(2024, 1, 1, tzinfo=UTC)
END = datetime(2024, 7, 1, tzinfo=UTC)


def _bars(first: datetime, last: datetime) -> list[PriceBar]:
    days = [first + timedelta(days=n) for n in range((last - first).days)]
    return [
        PriceBar(
            symbol="SPY",
            timestamp_utc=day,
            open=100.0,
            high=110.0,
            low=99.0,
            close=100.0 + 0.01 * n,
            volume=1_000_000,
            source="yfinance",
            adj_factor=1.0,
            is_adjusted=True,
        )
        for n, day in enumerate(day for day in days if day.weekday() < 5)
    ]


class _Adapter(DataSourceAdapter):
    source = "yfinance"
    adapter_version = "unit-1"

    def __init__(self, bars: list[PriceBar]) -> None:
        self.bars = bars

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        return self.bars


def _cached_middle() -> InMemoryPriceBarRepository:
    repository = InMemoryPriceBarRepository()
    repository.save_bars(_bars(datetime(2024, 2, 1, tzinfo=UTC), datetime(2024, 5, 1, tzinfo=UTC)))
    return repository


def test_cached_bars_are_refused_when_the_refresh_is_not_stored() -> None:
    with pytest.raises(HTTPException) as refused:
        _load_frame("SPY", START, END, _Adapter([]), _cached_middle())
    assert refused.value.status_code == 422
    assert "2024-02-01 to 2024-04-30" in refused.value.detail


def test_a_stored_refresh_replaces_the_cut_off_history() -> None:
    whole = _bars(START, END)
    frame = _load_frame("SPY", START, END, _Adapter(whole), _cached_middle())
    assert len(frame) == len(whole)


def test_an_empty_store_still_reports_too_few_bars() -> None:
    assert _load_frame("SPY", START, END, _Adapter([]), InMemoryPriceBarRepository()).empty


def test_a_refused_benchmark_leaves_the_comparison_out() -> None:
    own = bars_to_frame(_bars(START, END))["close"]
    compared = _benchmark_comparison(
        "MSFT", START, END, _Adapter([]), _cached_middle(), own.pct_change().fillna(0.0), own
    )
    assert compared is None
