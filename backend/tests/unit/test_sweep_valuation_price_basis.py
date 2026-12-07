"""ADR-428: the sweep's valuation price join uses dividend-unadjusted closes."""

import importlib
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from app.data.models.price_bar import PriceBar

sweep = importlib.import_module("scripts.fundamental_sweep")


def _bar(day: int, close: str, adj_factor: str) -> PriceBar:
    return PriceBar(
        symbol="DIV",
        timestamp_utc=datetime(2024, 1, day, 21, tzinfo=UTC),
        open=Decimal(close),
        high=Decimal(close),
        low=Decimal(close),
        close=Decimal(close),
        volume=1,
        adj_factor=Decimal(adj_factor),
        source="yfinance",
    )


class _Adapter:
    def __init__(self, bars: list[PriceBar]) -> None:
        self._bars = bars

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        return self._bars


def test_price_series_joins_dividend_unadjusted_close() -> None:
    # Canonical closes 80/90/100 back-adjusted by factors 0.8/0.9/1 -> vendor Close 100 each.
    bars = [_bar(4, "100", "1"), _bar(2, "80", "0.8"), _bar(3, "90", "0.9")]
    series = sweep._price_series(
        _Adapter(bars), "DIV", date(2024, 1, 1), datetime(2024, 1, 5, tzinfo=UTC)
    )
    assert [d for d, _ in series] == [date(2024, 1, 2), date(2024, 1, 3), date(2024, 1, 4)]
    assert [c for _, c in series] == pytest.approx([100.0, 100.0, 100.0], rel=1e-12)


def test_price_series_latest_close_is_unchanged_when_factor_is_one() -> None:
    series = sweep._price_series(
        _Adapter([_bar(2, "50", "0.5"), _bar(3, "123.45", "1")]),
        "DIV",
        date(2024, 1, 1),
        datetime(2024, 1, 5, tzinfo=UTC),
    )
    assert series[-1][1] == 123.45
