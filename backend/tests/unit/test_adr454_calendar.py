import hashlib
from pathlib import Path

import pandas as pd
import pytest

from app.research.cross_sectional.adr454_calendar import (
    SessionCalendar,
    check_panel_dates,
    expected_months,
    formation_dates_for,
    load_pinned_calendar,
    load_session_calendar,
    validate_calendar,
)


def _cal(start: str = "2011-06-01", end: str = "2014-06-30") -> SessionCalendar:
    return SessionCalendar(
        sessions=pd.bdate_range(start, end), start=pd.Timestamp(start), end=pd.Timestamp(end)
    )


def test_valid_calendar_passes() -> None:
    validate_calendar(_cal())


@pytest.mark.parametrize(
    "sessions",
    [
        pd.DatetimeIndex(["2012-01-03", "2012-01-03"]),
        pd.DatetimeIndex(["2012-01-04", "2012-01-03"]),
        pd.DatetimeIndex(["2012-01-03 10:00"]),
        pd.DatetimeIndex(["2012-01-03"]).tz_localize("America/New_York"),
        pd.DatetimeIndex(["2011-05-31"]),
        pd.DatetimeIndex([]),
    ],
    ids=["duplicate", "descending", "intraday", "tz-aware", "outside-bounds", "empty"],
)
def test_malformed_calendar_is_refused(sessions: pd.DatetimeIndex) -> None:
    cal = SessionCalendar(
        sessions=sessions, start=pd.Timestamp("2011-06-01"), end=pd.Timestamp("2014-06-30")
    )
    with pytest.raises(ValueError):
        validate_calendar(cal)


def test_inverted_bounds_are_refused() -> None:
    cal = SessionCalendar(
        sessions=pd.DatetimeIndex(["2012-01-03"]),
        start=pd.Timestamp("2013-01-01"),
        end=pd.Timestamp("2012-01-01"),
    )
    with pytest.raises(ValueError):
        validate_calendar(cal)


def test_formation_needs_the_calendar_to_reach_june_30() -> None:
    dates = formation_dates_for(_cal(end="2014-06-15"))
    assert dates == [
        pd.Timestamp("2011-06-30"),
        pd.Timestamp("2012-06-29"),
        pd.Timestamp("2013-06-28"),
    ]


def test_formation_on_weekend_june_30_uses_previous_session() -> None:
    cal = SessionCalendar(
        sessions=pd.bdate_range("2024-06-01", "2024-07-31"),
        start=pd.Timestamp("2024-06-01"),
        end=pd.Timestamp("2024-07-31"),
    )
    assert formation_dates_for(cal) == [pd.Timestamp("2024-06-28")]


def test_expected_months_span_whole_months_between_formations() -> None:
    cal = _cal()
    months = expected_months(cal, pd.Timestamp("2011-06-30"), pd.Timestamp("2014-06-30"))
    assert months[0] == pd.Period("2011-07", "M")
    assert months[-1] == pd.Period("2014-06", "M")
    assert len(months) == 36


def test_truncated_calendar_does_not_complete_a_partial_month() -> None:
    cal = _cal(end="2014-06-20")
    months = expected_months(cal, pd.Timestamp("2011-06-30"), pd.Timestamp("2014-06-20"))
    assert months[-1] == pd.Period("2014-05", "M")


def test_panel_with_exact_window_dates_passes() -> None:
    cal = _cal()
    check_panel_dates(
        pd.DatetimeIndex(cal.sessions), cal, pd.Timestamp("2011-06-30"), pd.Timestamp("2014-06-30")
    )


def test_panel_missing_a_whole_session_row_is_refused() -> None:
    cal = _cal()
    index = cal.sessions[cal.sessions != pd.Timestamp("2012-04-30")]
    with pytest.raises(ValueError, match="2012-04-30"):
        check_panel_dates(index, cal, pd.Timestamp("2011-06-30"), pd.Timestamp("2014-06-30"))


def test_panel_with_unexpected_date_is_refused() -> None:
    cal = _cal()
    index = cal.sessions.append(pd.DatetimeIndex(["2012-04-28"])).sort_values()
    with pytest.raises(ValueError, match="not a calendar session"):
        check_panel_dates(index, cal, pd.Timestamp("2011-06-30"), pd.Timestamp("2014-06-30"))


def test_panel_with_duplicate_or_unsorted_dates_is_refused() -> None:
    cal = _cal()
    dup = cal.sessions.append(cal.sessions[-1:])
    with pytest.raises(ValueError):
        check_panel_dates(dup, cal, pd.Timestamp("2011-06-30"), pd.Timestamp("2014-06-30"))
    with pytest.raises(ValueError):
        check_panel_dates(
            cal.sessions[::-1], cal, pd.Timestamp("2011-06-30"), pd.Timestamp("2014-06-30")
        )


def _write(tmp_path: Path, text: str) -> tuple[Path, str]:
    path = tmp_path / "sessions.csv"
    path.write_bytes(text.encode("ascii"))
    return path, hashlib.sha256(text.encode("ascii")).hexdigest()


def test_loader_verifies_hash_and_parses(tmp_path: Path) -> None:
    path, sha = _write(tmp_path, "session_date\n2011-06-01\n2011-06-02\n")
    cal = load_session_calendar(
        path, sha256=sha, start=pd.Timestamp("2011-06-01"), end=pd.Timestamp("2011-06-02")
    )
    assert list(cal.sessions) == [pd.Timestamp("2011-06-01"), pd.Timestamp("2011-06-02")]
    assert cal.source_sha256 == sha


def test_loader_refuses_wrong_hash(tmp_path: Path) -> None:
    path, _ = _write(tmp_path, "session_date\n2011-06-01\n")
    with pytest.raises(ValueError, match="sha256"):
        load_session_calendar(
            path, sha256="0" * 64, start=pd.Timestamp("2011-06-01"), end=pd.Timestamp("2011-06-01")
        )


@pytest.mark.parametrize(
    "text",
    ["date\n2011-06-01\n", "session_date\n2011-06-01", "session_date\r\n2011-06-01\r\n"],
    ids=["header", "no-terminal-newline", "crlf"],
)
def test_loader_refuses_malformed_file(tmp_path: Path, text: str) -> None:
    path, sha = _write(tmp_path, text)
    with pytest.raises(ValueError):
        load_session_calendar(
            path, sha256=sha, start=pd.Timestamp("2011-06-01"), end=pd.Timestamp("2011-06-01")
        )


def test_pinned_calendar_loads_from_the_repository() -> None:
    cal = load_pinned_calendar(Path(__file__).resolve().parents[3])
    assert len(cal.sessions) == 3792
    formations = formation_dates_for(cal)
    assert formations[0] == pd.Timestamp("2011-06-30")
    assert pd.Timestamp("2024-06-28") in formations
    assert len(formations) == 16
    assert pd.Timestamp("2025-01-09") not in cal.sessions
    assert len(expected_months(cal, formations[0], formations[-1])) == 180
