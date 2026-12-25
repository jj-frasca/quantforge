"""ADR-468: an unpublished newest close costs one row, never the whole symbol."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts import cross_sectional_hunt, shard_hunt, vendor_close_ready

from app.data.normalizers.ohlcv import RawBar
from app.data.sources.yfinance import YFinanceAdapter
from app.data.sources.yfinance_pending_close import (
    PendingCloseYFinanceAdapter,
    drop_pending_close,
)

NAN = float("nan")
END = datetime(2026, 12, 16, 3, 38, tzinfo=UTC)
NEWEST = datetime(2026, 12, 15, 5, tzinfo=UTC)


def _bar(ts: datetime, **changes: float) -> RawBar:
    return replace(RawBar(ts, 100.0, 101.0, 99.0, 100.5, 100.5, 1000), **changes)


def _rows(**newest: float) -> list[RawBar]:
    return [_bar(NEWEST - timedelta(days=1)), _bar(NEWEST, **newest)]


def test_the_observed_vendor_row_rejects_the_whole_symbol_without_the_fix():
    rows = _rows(close=NAN, adj_close=NAN)
    adapter = YFinanceAdapter(downloader=lambda *_: rows)
    with pytest.raises(OSError, match="InvalidOperation"):
        adapter.fetch_price_bars("SYN", NEWEST, END)


def test_only_the_pending_newest_row_is_dropped_and_counted():
    rows = _rows(close=NAN, adj_close=NAN)
    adapter = PendingCloseYFinanceAdapter(downloader=lambda *_: rows)
    bars = adapter.fetch_price_bars("SYN", NEWEST, END)
    assert [b.timestamp_utc for b in bars] == [rows[0].timestamp]
    assert adapter.pending_symbols == {"SYN"}


def test_published_rows_are_untouched():
    adapter = PendingCloseYFinanceAdapter(downloader=lambda *_: _rows())
    assert len(adapter.fetch_price_bars("SYN", NEWEST, END)) == 2
    assert adapter.pending_symbols == set()


@pytest.mark.parametrize(
    "newest",
    [
        {"close": NAN},
        {"adj_close": NAN},
        {"close": NAN, "adj_close": NAN, "open": NAN},
        {"close": NAN, "adj_close": NAN, "high": NAN},
        {"close": NAN, "adj_close": NAN, "low": NAN},
        {"close": float("inf"), "adj_close": float("inf")},
        {"close": 0.0, "adj_close": 0.0},
    ],
)
def test_any_other_defect_in_the_newest_row_is_still_rejected(newest):
    rows = _rows(**newest)
    assert drop_pending_close(rows, END) == rows
    adapter = PendingCloseYFinanceAdapter(downloader=lambda *_: rows)
    with pytest.raises((OSError, ValueError)):
        adapter.fetch_price_bars("SYN", NEWEST, END)


def test_an_interior_null_close_is_still_rejected():
    rows = [_bar(NEWEST - timedelta(days=1), close=NAN, adj_close=NAN), _bar(NEWEST)]
    assert drop_pending_close(rows, END) == rows


def test_a_stale_null_close_is_not_a_pending_one():
    rows = _rows(close=NAN, adj_close=NAN)
    assert drop_pending_close(rows, NEWEST + timedelta(days=6)) == rows


def test_a_symbol_with_nothing_but_a_pending_row_keeps_it_and_fails():
    rows = [_bar(NEWEST, close=NAN, adj_close=NAN)]
    assert drop_pending_close(rows, END) == rows


def test_two_pending_rows_are_not_explained_by_one_unpublished_session():
    pending = {"close": NAN, "adj_close": NAN}
    rows = [
        _bar(NEWEST - timedelta(days=2)),
        _bar(NEWEST - timedelta(days=1), **pending),
        _bar(NEWEST, **pending),
    ]
    adapter = PendingCloseYFinanceAdapter(downloader=lambda *_: rows)
    with pytest.raises(OSError, match="InvalidOperation"):
        adapter.fetch_price_bars("SYN", NEWEST, END)


@given(
    closes=st.lists(st.floats(min_value=1, max_value=1e4), min_size=1, max_size=20),
    pending=st.booleans(),
)
def test_output_is_always_the_input_or_the_input_without_its_last_row(closes, pending):
    first = NEWEST - timedelta(days=len(closes))
    rows = [_bar(first + timedelta(days=i), close=c, adj_close=c) for i, c in enumerate(closes)]
    if pending:
        rows.append(_bar(NEWEST, close=NAN, adj_close=NAN))
    assert drop_pending_close(rows, END) == rows[: len(closes)]


def test_scheduled_searches_use_the_tolerant_adapter():
    assert issubclass(shard_hunt.DiscoveryPriceAdapter, PendingCloseYFinanceAdapter)
    assert cross_sectional_hunt.PendingCloseYFinanceAdapter is PendingCloseYFinanceAdapter


SESSION = NEWEST.date()


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        (_rows(), "published"),
        (_rows(close=NAN, adj_close=NAN), "pending"),
        (_rows(adj_close=NAN), "pending"),
        (_rows()[:1], "absent"),
        ([], "absent"),
    ],
)
def test_readiness_states(rows, expected):
    assert vendor_close_ready.close_state(rows, SESSION) == expected


def test_readiness_needs_every_probe_and_never_prints_a_price(capsys):
    def download(symbol: str, start: datetime, end: datetime) -> list[RawBar]:
        return _rows(close=NAN, adj_close=NAN) if symbol == "QQQ" else _rows()

    assert vendor_close_ready.main([SESSION.isoformat()], download=download) == 1
    out = capsys.readouterr().out
    assert "QQQ pending" in out and "NOT READY" in out
    assert "100" not in out and "101" not in out and "99" not in out

    assert vendor_close_ready.main([SESSION.isoformat()], download=lambda *_: _rows()) == 0
    assert "NOT READY" not in capsys.readouterr().out


def test_a_failed_probe_is_not_ready(capsys):
    def download(*_: object) -> list[RawBar]:
        raise RuntimeError("throttled")

    assert vendor_close_ready.main([SESSION.isoformat()], download=download) == 1
    assert "RuntimeError" in capsys.readouterr().out
