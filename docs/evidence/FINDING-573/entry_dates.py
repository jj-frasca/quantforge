"""Classify frozen dates only. Run from backend with PYTHONPATH=."""

from collections import Counter
from pathlib import Path

import pandas as pd

from app.research.cross_sectional.adr454_calendar import load_pinned_calendar
from scripts.odd_lots import OFFERS, OFFERS_SHA256, _registered


def classify(sessions: pd.DatetimeIndex, filed: str, entry: str | None) -> str:
    if pd.isna(filed) or pd.isna(entry):
        return "missing"
    start, end = pd.Timestamp(filed), pd.Timestamp(entry)
    if min(start, end) < sessions[0] or max(start, end) > sessions[-1]:
        return "outside"
    if end not in sessions:
        return "off grid"
    if end <= start:
        return "not later"
    return str(
        sessions.searchsorted(end, "right") - sessions.searchsorted(start, "right")
    )


def audit() -> None:
    sessions = load_pinned_calendar(Path(__file__).resolve().parents[3]).sessions
    rows = pd.read_csv(
        _registered(OFFERS, OFFERS_SHA256),
        usecols=["filed", "entry_day"],
        dtype=str,
    )
    counts = Counter()
    off_session_filings = 0
    for filed, entry in rows.itertuples(index=False, name=None):
        label = classify(sessions, filed, entry)
        counts[label] += 1
        if label.isdigit() and pd.Timestamp(filed) not in sessions:
            off_session_filings += 1
    assert counts.total() == 384
    print(sorted(counts.items()))
    print("Off-session filings among counted lags:", off_session_filings)


def controls() -> None:
    sessions = pd.to_datetime(["2025-01-03", "2025-01-06", "2025-01-08"])
    assert classify(sessions, "2025-01-03", "2025-01-06") == "1"
    assert classify(sessions, "2025-01-04", "2025-01-08") == "2"
    assert classify(sessions, "2025-01-03", "2025-01-07") == "off grid"
    assert classify(sessions, "2025-01-03", None) == "missing"
    assert classify(sessions, "2025-01-02", "2025-01-03") == "outside"
    assert classify(sessions, "2025-01-03", "2025-01-03") == "not later"


if __name__ == "__main__":
    controls()
    audit()
