"""The announcement-day ideas use only planned dates and are judged on later years (ADR-533)."""

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from app.research.lab.announcement_days import IDEAS, look, shares
from app.research.lab.calendar_batch import DayPanel


def _dates() -> dict[str, set[date]]:
    """A meeting every sixth Wednesday, jobs on the first Friday, prices on the 13th."""
    fed = {date(1994, 2, 2) + timedelta(weeks=6 * n) for n in range(290)}
    months = pd.period_range("2002-01", "2026-12", freq="M")
    jobs = {
        pd.offsets.WeekOfMonth(week=0, weekday=4).rollforward(m.start_time).date() for m in months
    }
    cpi = {date(m.year, m.month, 13) for m in months}
    return {"fed": fed, "jobs": jobs, "cpi": cpi}


def _panel(extra: dict[date, float] | None = None, seed: int = 3) -> DayPanel:
    index = pd.bdate_range("1994-01-03", "2026-10-30")
    noise = np.random.default_rng(seed).normal(0.0, 0.005, len(index))
    market = pd.Series(noise - noise.mean() + 0.0003, index=index)
    for day, more in (extra or {}).items():
        if pd.Timestamp(day) in market.index:
            market.loc[pd.Timestamp(day)] += more
    return DayPanel(market, pd.Series(0.0001, index=index))


def test_more_is_held_on_the_announcement_day_only() -> None:
    share = shares(_panel(), _dates())
    meeting = pd.Timestamp("1994-03-16")
    assert share["fed_day"].loc[meeting] == 1.5
    assert share["fed_day"].loc[meeting - pd.offsets.BDay()] == 1.0
    assert share["fed_day"].loc[meeting + pd.offsets.BDay()] == 1.0
    assert set(share["fed_weeks"].unique()) == {0.5, 1.5}


def test_a_report_on_a_meeting_day_counts_for_the_meeting() -> None:
    dates = _dates()
    dates["cpi"] = {*dates["cpi"], date(2012, 2, 8)}
    dates["fed"] = {*dates["fed"], date(2012, 2, 8)}
    share = shares(_panel(), dates)
    assert share["fed_day"].loc["2012-02-08"] == 1.5
    assert share["report_days"].loc["2012-02-08"] == 1.0


def test_the_even_weeks_follow_the_published_day_count() -> None:
    dates = _dates()
    dates["fed"] = {date(2017, 6, 14), date(2017, 9, 20), date(2026, 12, 9)}
    share = shares(_panel(), dates)["fed_weeks"]
    # 4 July is a holiday, so session 19 after 14 June falls on 12 July.
    days = share.loc["2017-06-13":"2017-07-20"]
    held = [str(day.date()) for day in days.index[days == 1.5]]
    assert held[0] == "2017-06-14"
    assert held[1:4] == ["2017-06-15", "2017-06-16", "2017-06-19"]
    assert held[4] == "2017-06-27"
    assert "2017-07-12" in held
    assert "2017-07-11" not in held
    assert share.loc["2017-09-19"] == 1.5
    assert share.loc["2017-09-18"] == 0.5


def test_a_missing_next_meeting_is_refused() -> None:
    dates = _dates()
    dates["fed"] = {day for day in dates["fed"] if day < date(2026, 10, 1)}
    with pytest.raises(ValueError, match="next meeting"):
        shares(_panel(), dates)


def test_early_returns_are_refused() -> None:
    panel = _panel()
    short = DayPanel(panel.market.loc[:"2026-08"], panel.bills.loc[:"2026-08"])
    with pytest.raises(ValueError, match="too early"):
        look(short, _dates())


def test_a_planted_effect_is_found_and_only_there() -> None:
    dates = _dates()
    found = look(_panel(dict.fromkeys(dates["fed"], 0.006)), dates).ideas
    assert found["fed_day"].supported
    assert found["fed_day"].yearly_vs_market > found["fed_day"].yearly_vs_matched > 0.0
    assert not found["report_days"].supported


def test_an_effect_that_ended_before_the_test_is_not_support() -> None:
    dates = _dates()
    old = {day: 0.006 for day in dates["fed"] if day < date(2011, 4, 1)}
    result = look(_panel(old), dates).ideas["fed_day"]
    assert result.known_years_vs_matched > 0.0
    assert result.known_years_p < 0.05
    assert not result.supported


def test_holding_more_of_a_rising_market_is_not_support() -> None:
    panel = _panel()
    rising = DayPanel(panel.market + 0.0015, panel.bills)
    result = look(rising, _dates()).ideas["report_days"]
    assert result.yearly_vs_market > 0.0
    assert result.p_vs_matched > 0.05
    assert not result.supported


def test_every_idea_is_tested_after_its_paper() -> None:
    assert {name: str(idea.start) for name, idea in IDEAS.items()} == {
        "fed_day": "2011-04",
        "report_days": "2010-01",
        "fed_weeks": "2017-01",
    }


def test_the_saved_dates_cover_every_planned_announcement() -> None:
    path = Path(__file__).parents[3] / "docs/evidence/ADR-533/dates.csv"
    saved = pd.read_csv(path, parse_dates=["date"])
    counts = saved.groupby(["kind", saved["date"].dt.year]).size()
    # The March 2020 meeting was cancelled, and a shutdown dropped one report of each kind in 2025.
    assert all(counts["fed"][year] == (7 if year == 2020 else 8) for year in range(1994, 2027))
    for kind in ("jobs", "cpi"):
        assert all(counts[kind][year] == 12 for year in range(2003, 2025)), kind
        assert counts[kind][2025] == 11, kind
