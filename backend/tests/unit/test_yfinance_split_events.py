"""ADR-429: one yfinance download yields both canonical bars and vendor split events."""

import math
from datetime import UTC, date, datetime

import pytest

from app.data.normalizers.ohlcv import RawBar
from app.data.sources.retry import RetryPolicy
from app.data.sources.yfinance_splits import SplitAwareYFinanceAdapter, SplitEvent

_START = datetime(2024, 1, 1, tzinfo=UTC)
_END = datetime(2024, 1, 10, tzinfo=UTC)


def _row(day: int, close: float) -> RawBar:
    return RawBar(
        timestamp=datetime(2024, 1, day, 21, tzinfo=UTC),
        open=close,
        high=close,
        low=close,
        close=close,
        adj_close=close,
        volume=10,
    )


def test_fetch_bars_and_splits_uses_one_download_and_returns_both() -> None:
    calls: list[str] = []

    def download(
        symbol: str, start: datetime, end: datetime
    ) -> tuple[list[RawBar], list[SplitEvent]]:
        calls.append(symbol)
        return [_row(2, 50.0), _row(3, 25.0)], [(date(2024, 1, 3), 2.0)]

    bars, splits = SplitAwareYFinanceAdapter(downloader=download).fetch_bars_and_splits(
        "SPL", _START, _END
    )
    assert calls == ["SPL"]
    assert [float(b.close) for b in bars] == [50.0, 25.0]
    assert all(b.symbol == "SPL" and b.source == "yfinance" for b in bars)
    assert splits == [(date(2024, 1, 3), 2.0)]


@pytest.mark.parametrize("bad", [math.nan, math.inf, -2.0, 0.0])
def test_an_invalid_split_ratio_is_a_value_error(bad: float) -> None:
    def download(
        symbol: str, start: datetime, end: datetime
    ) -> tuple[list[RawBar], list[SplitEvent]]:
        return [_row(2, 50.0)], [(date(2024, 1, 2), bad)]

    with pytest.raises(ValueError, match="split"):
        SplitAwareYFinanceAdapter(downloader=download).fetch_bars_and_splits("SPL", _START, _END)


def test_vendor_errors_normalize_to_oserror() -> None:
    def download(
        symbol: str, start: datetime, end: datetime
    ) -> tuple[list[RawBar], list[SplitEvent]]:
        raise RuntimeError("YFRateLimitError")

    with pytest.raises(OSError, match="yfinance fetch failed"):
        SplitAwareYFinanceAdapter(downloader=download).fetch_bars_and_splits("SPL", _START, _END)


def test_a_throttled_fetch_is_retried() -> None:
    attempts: list[int] = []

    def download(
        symbol: str, start: datetime, end: datetime
    ) -> tuple[list[RawBar], list[SplitEvent]]:
        attempts.append(1)
        if len(attempts) == 1:
            raise OSError("throttled")
        return [_row(2, 50.0)], []

    adapter = SplitAwareYFinanceAdapter(
        downloader=download, retry=RetryPolicy(attempts=2, base_delay=0.0)
    )
    bars, splits = adapter.fetch_bars_and_splits("SPL", _START, _END)
    assert len(attempts) == 2 and len(bars) == 1 and splits == []


@pytest.mark.live
def test_live_split_events_for_a_known_splitter() -> None:
    bars, splits = SplitAwareYFinanceAdapter().fetch_bars_and_splits(
        "AAPL", datetime(2020, 8, 1, tzinfo=UTC), datetime(2020, 9, 30, tzinfo=UTC)
    )
    assert bars and (date(2020, 8, 31), 4.0) in splits
