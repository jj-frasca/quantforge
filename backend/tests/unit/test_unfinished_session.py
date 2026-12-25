"""ADR-471: a search launched while New York trades must not end in an unfinished bar."""

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts import vendor_close_ready

from app.data.normalizers.ohlcv import RawBar
from app.data.sources.yfinance import YFinanceAdapter
from app.data.sources.yfinance_pending_close import (
    PendingCloseYFinanceAdapter,
    drop_unfinished_session,
)

NY = ZoneInfo("America/New_York")
NAN = float("nan")


def _bar(day: int, close: float = 100.5) -> RawBar:
    opened = datetime(2026, 12, day, tzinfo=NY).astimezone(UTC)
    return RawBar(opened, 100.0, 101.0, 99.0, close, close, 1000)


def _ny(day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 12, day, hour, minute, tzinfo=NY).astimezone(UTC)


ROWS = [_bar(14), _bar(15), _bar(16)]


def test_the_base_adapter_keeps_the_unfinished_bar():
    bars = YFinanceAdapter(downloader=lambda *_: ROWS).fetch_price_bars(
        "SYN", ROWS[0].timestamp, _ny(16, 13, 47)
    )
    assert len(bars) == 3


@pytest.mark.parametrize(
    ("end", "kept"),
    [
        (_ny(16, 9, 25), 2),  # launched before the open, fetched after it
        (_ny(16, 13, 47), 2),
        (_ny(16, 16, 14), 2),
        (_ny(16, 16, 15), 3),
        (_ny(16, 22, 38), 3),  # already the next day in UTC
        (_ny(17, 3), 3),
    ],
)
def test_todays_session_counts_only_once_it_has_settled(end, kept):
    adapter = PendingCloseYFinanceAdapter(downloader=lambda *_: ROWS)
    assert len(adapter.fetch_price_bars("SYN", ROWS[0].timestamp, end)) == kept
    assert adapter.unfinished_symbols == ({"SYN"} if kept == 2 else set())
    assert adapter.pending_symbols == set()


def test_an_unfinished_bar_does_not_hide_a_pending_close_behind_it():
    rows = [_bar(14), _bar(15, NAN), _bar(16)]
    adapter = PendingCloseYFinanceAdapter(downloader=lambda *_: rows)
    bars = adapter.fetch_price_bars("SYN", rows[0].timestamp, _ny(16, 8))
    assert [b.timestamp_utc for b in bars] == [rows[0].timestamp]
    assert adapter.unfinished_symbols == adapter.pending_symbols == {"SYN"}


def test_an_older_defect_is_still_rejected_mid_session():
    rows = [_bar(14, NAN), _bar(15), _bar(16)]
    adapter = PendingCloseYFinanceAdapter(downloader=lambda *_: rows)
    with pytest.raises(OSError, match="InvalidOperation"):
        adapter.fetch_price_bars("SYN", rows[0].timestamp, _ny(16, 13))


def test_an_empty_or_single_row_history_is_left_for_the_normalizer():
    assert drop_unfinished_session([], _ny(16, 13)) == []
    assert drop_unfinished_session(ROWS[-1:], _ny(16, 13)) == ROWS[-1:]


def test_the_readiness_probe_rejects_a_provisional_close(capsys):
    def ready(now: datetime) -> int:
        return vendor_close_ready.main(["2026-12-16"], download=lambda *_: ROWS, now=now)

    assert ready(_ny(16, 15, 31)) == 1
    out = capsys.readouterr().out
    assert "session still open" in out and "NOT READY" in out


@pytest.mark.parametrize(
    ("now", "ready"),
    [
        (_ny(16, 16, 15), False),
        (_ny(16, 19, 5), False),  # 00:05 UTC, when an evaluation day has just opened
        (_ny(17, 9, 29), False),
        (_ny(17, 9, 30), True),
        (_ny(18, 3), True),
    ],
)
def test_a_close_served_the_same_evening_is_not_ready_yet(now, ready, capsys):
    """ADR-472: Yahoo withdrew the 2026-12-16 close about four hours after first serving it."""
    code = vendor_close_ready.main(["2026-12-16"], download=lambda *_: ROWS, now=now)
    out = capsys.readouterr().out
    assert code == (0 if ready else 1)
    assert "SPY published" in out
    assert ("may still be withdrawn" in out) is not ready


def test_the_next_morning_rule_follows_summer_time():
    summer = datetime(2027, 6, 16, tzinfo=NY).date()
    assert vendor_close_ready.is_overnight(summer, datetime(2027, 6, 17, 13, 29, tzinfo=UTC))
    assert not vendor_close_ready.is_overnight(summer, datetime(2027, 6, 17, 13, 30, tzinfo=UTC))


@given(
    minutes=st.integers(0, 24 * 60 - 1),
    month=st.sampled_from([1, 7]),
    length=st.integers(2, 6),
)
def test_every_earlier_session_is_kept_at_any_launch_time(minutes, month, length):
    midnight = datetime(2026, month, 15, tzinfo=NY)
    end = (midnight + timedelta(minutes=minutes)).astimezone(UTC)
    rows = [
        RawBar((midnight - timedelta(days=i)).astimezone(UTC), 1.0, 1.0, 1.0, 1.0, 1.0, 1)
        for i in reversed(range(length))
    ]
    settled = minutes >= 16 * 60 + 15
    assert drop_unfinished_session(rows, end) == (rows if settled else rows[:-1])
