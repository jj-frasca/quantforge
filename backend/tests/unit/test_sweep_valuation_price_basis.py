"""ADR-428/429: the sweep joins dividend-unadjusted closes in each filing's split basis."""

import importlib
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from app.data.flow_facts import SelectedFlowFact, SelectedFlowFacts
from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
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
    def __init__(
        self, bars: list[PriceBar], splits: list[tuple[date, float]] | None = None
    ) -> None:
        self._bars = bars
        self._splits = splits or []

    def fetch_bars_and_splits(
        self, symbol: str, start: datetime, end: datetime
    ) -> tuple[list[PriceBar], list[tuple[date, float]]]:
        return self._bars, self._splits


class _Failing:
    def fetch_bars_and_splits(self, symbol: str, start: datetime, end: datetime) -> None:
        raise OSError("throttled")


def test_price_series_joins_dividend_unadjusted_close() -> None:
    # Canonical closes 80/90/100 back-adjusted by factors 0.8/0.9/1 -> vendor Close 100 each.
    bars = [_bar(4, "100", "1"), _bar(2, "80", "0.8"), _bar(3, "90", "0.9")]
    series, splits = sweep._price_series(
        _Adapter(bars), "DIV", date(2024, 1, 1), datetime(2024, 1, 5, tzinfo=UTC)
    )
    assert splits == []
    assert [d for d, _ in series] == [date(2024, 1, 2), date(2024, 1, 3), date(2024, 1, 4)]
    assert [c for _, c in series] == pytest.approx([100.0, 100.0, 100.0], rel=1e-12)


def test_price_series_latest_close_is_unchanged_when_factor_is_one() -> None:
    series, _ = sweep._price_series(
        _Adapter([_bar(2, "50", "0.5"), _bar(3, "123.45", "1")]),
        "DIV",
        date(2024, 1, 1),
        datetime(2024, 1, 5, tzinfo=UTC),
    )
    assert series[-1][1] == 123.45


def test_price_series_degrades_to_empty_on_a_fetch_failure() -> None:
    assert sweep._price_series(
        _Failing(), "X", date(2024, 1, 1), datetime(2024, 1, 5, tzinfo=UTC)
    ) == ([], [])


def _history(filed: str | None) -> FundamentalsHistory:
    facts = (
        SelectedFlowFacts(eps=SelectedFlowFact(tag="t", unit="USD/shares", row={"filed": filed}))
        if filed
        else None
    )
    return FundamentalsHistory(
        symbol="DIV",
        cik=1,
        entity_name="Div Co",
        form="10-K",
        accession_number="a",
        source_url="u",
        years=(
            AnnualFundamentals(
                fiscal_year=2023, period_end=date(2024, 1, 2), revenue=1.0, flow_facts=facts
            ),
        ),
    )


_NOW = datetime(2024, 1, 5, tzinfo=UTC)


def test_join_prices_applies_the_filing_split_basis() -> None:
    # 2:1 split on Jan 4, well after the filing: the Jan 2 close 100 is 200 in the filing basis.
    adapter = _Adapter([_bar(2, "100", "1"), _bar(4, "50", "1")], [(date(2024, 1, 4), 2.0)])
    joined, current = sweep._join_prices(adapter, "DIV", _history("2023-12-20"), _NOW)
    assert joined.years[0].price == pytest.approx(200.0)
    assert current == pytest.approx(100.0)


def test_join_prices_without_prices_is_quality_only() -> None:
    joined, current = sweep._join_prices(_Failing(), "DIV", _history("2023-12-20"), _NOW)
    assert joined.years[0].price is None
    assert current is None


def test_join_prices_fallback_window_with_a_split_has_no_current_price() -> None:
    history = _history(None).model_copy(
        update={"years": (_history(None).years[0].model_copy(update={"period_end": None}),)}
    )
    adapter = _Adapter([_bar(2, "100", "1"), _bar(4, "50", "1")], [(date(2024, 1, 4), 2.0)])
    assert sweep._join_prices(adapter, "DIV", history, _NOW)[1] is None
    plain = _Adapter([_bar(2, "100", "1"), _bar(4, "50", "1")])
    assert sweep._join_prices(plain, "DIV", history, _NOW)[1] == pytest.approx(50.0)
