import pandas as pd
import pytest
from scripts import frozen_opening_prices as script

from app.research.equity.forecast_record import OPENING_DAY, opening_prices

DAYS = pd.to_datetime([OPENING_DAY, "2027-01-04"])
ESTIMATES = pd.Series({"AAA": 100.0, "BF.B": 50.0, "HEI": 250.0})


def _quotes() -> tuple[pd.DataFrame, pd.DataFrame]:
    closes = pd.DataFrame(
        {"AAA": [101.0, 90.0], "BF-B": [52.0, 53.0], "HEI-A": [256.0, 257.0]}, index=DAYS
    )
    return closes, closes * 0.0


def test_the_table_has_the_close_of_the_opening_day_in_the_units_of_the_estimate() -> None:
    table = script.opening_table(ESTIMATES, *_quotes())
    assert table.to_numpy().tolist() == [
        ["AAA", OPENING_DAY, 101.0],
        ["BF.B", OPENING_DAY, 52.0],
        ["HEI", OPENING_DAY, 256.0],
    ]
    accepted = opening_prices(table, ESTIMATES.to_frame("price"))
    assert accepted.to_dict() == {"AAA": 101.0, "BF.B": 52.0, "HEI": 256.0}


def test_a_company_without_a_close_that_day_stops_the_table() -> None:
    closes, splits = _quotes()
    closes.loc[OPENING_DAY, "BF-B"] = float("nan")
    with pytest.raises(ValueError, match=r"no close on 2026-12-31: BF\.B"):
        script.opening_table(ESTIMATES, closes, splits)


def test_no_trading_on_the_opening_day_stops_the_table() -> None:
    closes, splits = _quotes()
    with pytest.raises(ValueError, match="no closes for 2026-12-31"):
        script.opening_table(ESTIMATES, closes.iloc[1:], splits.iloc[1:])


@pytest.mark.parametrize("day", [0, 1])
def test_a_split_stops_the_table_even_after_the_opening_day(day: int) -> None:
    """Yahoo rewrites earlier closes after a split, so they no longer match the estimate."""
    closes, splits = _quotes()
    splits.iloc[day, 0] = 1.5
    with pytest.raises(ValueError, match="split since the estimates: AAA"):
        script.opening_table(ESTIMATES, closes, splits)


def test_a_large_move_is_listed_for_a_look() -> None:
    table = script.opening_table(ESTIMATES, *_quotes())
    table.loc[0, "price"] = 87.0
    assert script.moved(ESTIMATES, table) == ["AAA -13.0%"]
