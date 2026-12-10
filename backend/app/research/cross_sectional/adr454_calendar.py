"""Exchange-session calendar preflight for ADR-454 (implementation choice 18).

The calendar is an independently sourced input with declared inclusive bounds. A price panel
never supplies the session grid or the evaluation bounds; it must carry exactly the calendar's
sessions inside the window, so an absent whole row refuses instead of compounding two days
into one or silently dropping a month.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

FIRST_FORMATION_YEAR = 2011
HEADER = "session_date"


@dataclass(frozen=True)
class SessionCalendar:
    sessions: pd.DatetimeIndex
    start: pd.Timestamp
    end: pd.Timestamp
    source_sha256: str = ""


def validate_calendar(calendar: SessionCalendar) -> None:
    s = calendar.sessions
    if calendar.start > calendar.end:
        raise ValueError("calendar start is after its end")
    if len(s) == 0:
        raise ValueError("calendar has no sessions")
    if s.tz is not None:
        raise ValueError("calendar sessions must be timezone-naive civil dates")
    if not bool((s == s.normalize()).all()):
        raise ValueError("calendar sessions must be dates, not times")
    if not s.is_unique or not s.is_monotonic_increasing:
        raise ValueError("calendar sessions must be strictly increasing")
    if s[0] < calendar.start or s[-1] > calendar.end:
        raise ValueError("calendar sessions fall outside its declared bounds")


def formation_dates_for(calendar: SessionCalendar) -> list[pd.Timestamp]:
    """Last session on or before 30 June, for each year the calendar covers through 30 June."""
    s = calendar.sessions
    out: list[pd.Timestamp] = []
    for year in sorted({d.year for d in s if d.year >= FIRST_FORMATION_YEAR}):
        june_30 = pd.Timestamp(year, 6, 30)
        if calendar.end < june_30:
            continue
        eligible = s[(s <= june_30) & (s.year == year)]
        if len(eligible):
            out.append(eligible[-1])
    return out


def expected_months(
    calendar: SessionCalendar, first: pd.Timestamp, last: pd.Timestamp
) -> pd.PeriodIndex:
    """Months the declared bounds cover whole and whose every session lies in [first, last]."""
    s = calendar.sessions
    months = sorted(set(s.to_period("M")))
    kept = [
        m
        for m in months
        if m.start_time >= calendar.start
        and m.end_time.normalize() <= calendar.end
        and bool(((s[s.to_period("M") == m] >= first) & (s[s.to_period("M") == m] <= last)).all())
    ]
    return pd.PeriodIndex(kept, freq="M")


def check_panel_dates(
    index: pd.DatetimeIndex, calendar: SessionCalendar, first: pd.Timestamp, last: pd.Timestamp
) -> None:
    if not index.is_unique or not index.is_monotonic_increasing:
        raise ValueError("price panel dates must be strictly increasing")
    unexpected = index.difference(calendar.sessions)
    if len(unexpected):
        raise ValueError(f"price panel date {unexpected[0].date()} is not a calendar session")
    window = calendar.sessions[(calendar.sessions >= first) & (calendar.sessions <= last)]
    absent = window.difference(index)
    if len(absent):
        raise ValueError(f"price panel lacks calendar session {absent[0].date()}")


def load_session_calendar(
    path: Path, *, sha256: str, start: pd.Timestamp, end: pd.Timestamp
) -> SessionCalendar:
    """Read an ASCII/LF ``session_date`` file whose SHA-256 must match the pinned value."""
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != sha256:
        raise ValueError(f"calendar sha256 {digest} does not match the pinned {sha256}")
    text = data.decode("ascii")
    if "\r" in text or not text.endswith("\n"):
        raise ValueError("calendar must use LF line endings with a terminal newline")
    lines = text[:-1].split("\n")
    if lines[0] != HEADER:
        raise ValueError(f"calendar header must be {HEADER!r}")
    sessions = pd.DatetimeIndex(pd.to_datetime(lines[1:], format="%Y-%m-%d"))
    calendar = SessionCalendar(sessions=sessions, start=start, end=end, source_sha256=digest)
    validate_calendar(calendar)
    return calendar


@dataclass(frozen=True)
class PinnedCalendar:
    path: str
    sha256: str
    start: pd.Timestamp
    end: pd.Timestamp


PINNED_CALENDAR = PinnedCalendar(
    path="docs/evidence/ADR-454/calendar/xnys-sessions-2011-06-01_2026-06-30.csv",
    sha256="4171b19fb07cd09e50cd288ae9aa5728ace345d23b21f2f1b2e72eb2b6b198a5",
    start=pd.Timestamp("2011-06-01"),
    end=pd.Timestamp("2026-06-30"),
)


def load_pinned_calendar(repo_root: Path) -> SessionCalendar:
    """The ADR-457 XNYS calendar, refused unless its bytes match the pinned hash."""
    pin = PINNED_CALENDAR
    return load_session_calendar(
        repo_root / pin.path, sha256=pin.sha256, start=pin.start, end=pin.end
    )
