"""ADR-449 custody live glue, on a non-cohort ETF and a pre-entry week only (no cohort prices)."""

from datetime import date

import pytest

from app.research.cross_sectional.cohort_custody import fetch_raw


@pytest.mark.live
def test_fetch_raw_returns_raw_rows_with_new_york_dates_and_actions() -> None:
    rows = fetch_raw("QQQ", date(2026, 11, 2), date(2026, 11, 7))
    assert [r["date"] for r in rows] == [
        "2026-11-02",
        "2026-11-03",
        "2026-11-04",
        "2026-11-05",
        "2026-11-06",
    ]
    for row in rows:
        assert set(row) == {"date", "close", "adj_close", "div", "split"}
        assert row["close"] > 0
        assert row["adj_close"] > 0
        assert row["split"] == 0.0
