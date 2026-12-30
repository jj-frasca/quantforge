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


@pytest.fixture
def capture(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    def forbidden(*args, **kwargs):
        pytest.fail("opening must never request a vendor price history")

    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(download=forbidden))
    forecasts = tmp_path / "forecasts.csv"
    ESTIMATES.rename("price").to_csv(forecasts, index_label="symbol")
    monkeypatch.setattr(script, "FORECASTS", forecasts)
    target = tmp_path / "opening.csv"
    prices = tmp_path / "closes.csv"
    actions = tmp_path / "splits.csv"
    prices.write_text(
        "symbol,date,price,as_of,source\n"
        "HEI-A,2026-12-31,256,2027-01-04,synthetic\n"
        "AAA,2026-12-31,101,2027-01-04,synthetic\n"
        "BF-B,2026-12-31,52,2027-01-04,synthetic\n"
    )
    actions.write_text(
        "symbol,start,through,split_count,source\n"
        "AAA,2026-12-08,2027-01-04,0,synthetic\n"
        "BF-B,2026-12-08,2027-01-04,0,synthetic\n"
        "HEI-A,2026-12-08,2027-01-04,0,synthetic\n"
    )
    monkeypatch.setattr(
        sys, "argv", ["opening", str(target), "--closes", str(prices), "--splits", str(actions)]
    )
    return target, prices, actions


def test_offline_command_preserves_frozen_classes_and_opening_contract(capture):
    target, _, _ = capture
    script.main()
    table = pd.read_csv(target)
    assert opening_prices(table, ESTIMATES.to_frame("price")).to_dict() == {
        "AAA": 101,
        "BF.B": 52,
        "HEI": 256,
    }
    with pytest.raises(SystemExit, match="exists"):
        script.main()


@pytest.mark.parametrize(
    ("file_index", "old", "new"),
    [
        (1, "2026-12-31", "2027-01-04"),
        (1, "HEI-A", "HEI"),
        (1, "256", "9999"),
        (1, "synthetic", ""),
        (2, "2027-01-04", "2026-12-31"),
        (2, "2026-12-08", "2026-12-09"),
        (2, ",0,", ",1,"),
        (2, ",0,", ",,"),
        (2, "AAA", "BF-B"),
        (2, "HEI-A,2026-12-08,2027-01-04,0,synthetic\n", ""),
    ],
)
def test_unusable_opening_evidence_never_writes(capture, file_index, old, new):
    path = capture[file_index]
    path.write_text(path.read_text().replace(old, new, 1))
    with pytest.raises(ValueError):
        script.main()
    assert not capture[0].exists()
