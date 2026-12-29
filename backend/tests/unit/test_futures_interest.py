"""Three ideas from the reports on who holds futures (ADR-552), on made-up reports."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.futures_interest import NOTES, START, known_at_month_ends, look, signals

MONTHS = pd.period_range("2002-12", END, freq="M")
DAYS = pd.date_range("2001-01-02", "2026-12-22", freq="W-TUE")
RANDOM = np.random.default_rng(5)
BILLS = pd.Series(0.001, index=MONTHS)
MARKET = pd.Series(RANDOM.normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _positions() -> pd.DataFrame:
    """Sixteen commodities that grow and shrink together, and speculators who change sides."""
    swing = np.cumsum(RANDOM.normal(0.0, 0.02, len(DAYS)))
    names = [f"c{number}" for number in range(16)] + [NOTES]
    parts = []
    for name in names:
        size = 1e5 * np.exp(swing + RANDOM.normal(0.0, 0.01, len(DAYS)))
        lean = 0.2 * np.sin(np.arange(len(DAYS)) / 20.0)
        parts.append(
            pd.DataFrame(
                {
                    "market": name,
                    "day": DAYS,
                    "open_interest": size,
                    "long": size * (0.3 + lean),
                    "short": size * 0.3,
                }
            )
        )
    return pd.concat(parts, ignore_index=True)


POSITIONS = _positions()
CHOSEN = signals(POSITIONS, MONTHS)


def _funds(edge: float) -> pd.DataFrame:
    """Funds that gain `edge` more in the months after a signal to hold them."""
    held = CHOSEN.shift(1).fillna(0.0)
    noise = np.random.default_rng(6).normal(0.001, 0.015, (len(MONTHS), 2))
    return pd.DataFrame(
        {
            "DBC": noise[:, 0] + edge * held["commodities_when_interest_grows"],
            "IEF": noise[:, 1] + edge * held["notes_when_interest_fades"],
        }
    )


def test_a_report_counts_a_week_later_and_a_late_one_after_its_span() -> None:
    table = pd.DataFrame({"x": np.arange(len(DAYS))}, index=DAYS)
    months = pd.PeriodIndex(["2010-06", "2013-10", "2013-11", "2018-12", "2019-02"], freq="M")
    seen = known_at_month_ends(table, months)["x"].astype(int)
    dates = [str(DAYS[place].date()) for place in seen]
    assert dates == ["2010-06-22", "2013-09-24", "2013-11-19", "2018-12-18", "2018-12-18"]


def test_the_two_uses_of_open_interest_are_opposites() -> None:
    known = CHOSEN.loc[START - 1 :]
    both = known["commodities_when_interest_grows"] + known["notes_when_interest_fades"]
    assert both.eq(1.0).all()


def test_speculators_who_are_shorter_than_usual_mean_hold_notes() -> None:
    changed = POSITIONS.copy()
    changed.loc[(changed["market"] == NOTES) & (changed["day"] >= "2020-01-01"), "long"] = 0.0
    found = signals(changed, MONTHS)["notes_when_speculators_are_short"]
    assert found.loc["2020-02":"2020-12"].eq(1.0).all()
    pd.testing.assert_frame_equal(signals(changed, MONTHS).loc[:"2019"], CHOSEN.loc[:"2019"])


def test_an_edge_is_found_and_noise_is_not() -> None:
    result = look(MARKET, BILLS, POSITIONS, _funds(0.015))
    assert (result.start, result.end) == (str(START), str(END))
    assert result.ideas["commodities_when_interest_grows"].supported
    assert result.ideas["notes_when_interest_fades"].supported
    noise = look(MARKET, BILLS, POSITIONS, _funds(0.0))
    assert not any(found.supported for found in noise.ideas.values())


def test_missing_data_is_refused() -> None:
    funds = _funds(0.0)
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, POSITIONS, funds.drop(pd.Period("2015-05", "M")))
    with pytest.raises(ValueError, match="no report"):
        look(MARKET, BILLS, POSITIONS[POSITIONS["day"] < "2026-01-01"], funds)
    with pytest.raises(ValueError, match="no report"):
        look(MARKET, BILLS, POSITIONS[POSITIONS["market"].isin(["c1", "c2", NOTES])], funds)
