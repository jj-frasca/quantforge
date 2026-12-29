"""Countries with cool house prices (ADR-565), on made-up prices and returns."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import cool_houses as script

from app.research.lab import cool_houses as lab
from app.research.lab.follow_americans import positions

QUARTERS = pd.period_range("1970Q1", "2026Q2", freq="Q")
MONTHS = pd.period_range("1975-01", "2025-12", freq="M")
NAMES = [f"C{number:02d}" for number in range(15)]


def _prices() -> pd.DataFrame:
    steps = np.random.default_rng(3).normal(0.0, 0.02, (len(QUARTERS), 15))
    return pd.DataFrame(100.0 * np.exp(steps.cumsum(axis=0)), QUARTERS, NAMES)


def _world(edge: float) -> tuple[pd.Series, pd.Series, pd.DataFrame, pd.DataFrame]:
    """Countries earn `edge` more after they were chosen, and less after they were owed."""
    rng = np.random.default_rng(6)
    prices = _prices()
    side = np.sign(positions(lab.scores(prices).dropna())).shift(1).reindex(MONTHS).fillna(0.0)
    countries = pd.DataFrame(rng.normal(0.006, 0.04, (len(MONTHS), 15)), MONTHS, NAMES)
    market = pd.Series(rng.normal(0.008, 0.04, len(MONTHS)), MONTHS)
    return market, pd.Series(0.002, MONTHS), countries + edge * side, prices


def test_the_score_is_three_years_and_waits_six_months() -> None:
    prices = pd.DataFrame(100.0, QUARTERS, NAMES)
    prices.loc["2000Q1":, "C03"] = 50.0
    score = lab.scores(prices)
    assert score.loc["2000-08", "C03"] == 0.0
    np.testing.assert_allclose(score.loc["2000-09":"2003-08", "C03"], np.log(2.0))
    assert score.loc["2003-09", "C03"] == 0.0
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores(prices.drop(QUARTERS[4]))


@settings(max_examples=25, deadline=None)
@given(st.integers(12, len(QUARTERS) - 1), st.integers(0, 14))
def test_a_price_changes_no_score_before_it_is_published(row: int, column: int) -> None:
    prices = _prices()
    before = lab.scores(prices)
    prices.iloc[row, column] *= 2.0
    after = lab.scores(prices)
    known = QUARTERS[row].asfreq("M", how="end") + 6
    pd.testing.assert_frame_equal(before.loc[: known - 1], after.loc[: known - 1])
    assert after.loc[known].iloc[column] < before.loc[known].iloc[column]


def test_an_edge_is_found_and_noise_is_not() -> None:
    found = lab.look(*_world(0.01))
    assert (found.start, found.end) == ("1976-02", "2025-12")
    assert found.ideas["cool_houses"].supported
    assert not lab.look(*_world(0.0)).ideas["cool_houses"].supported


def test_prices_that_stop_early_are_refused() -> None:
    market, bills, countries, prices = _world(0.0)
    with pytest.raises(ValueError, match="tested months"):
        lab.look(market, bills, countries, prices.loc[:"2025Q1"])


def test_the_script_reads_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    houses = tmp_path / "h.csv"
    houses.write_text("quarter,country,price\n1970Q1,UK,1.5\n1970Q2,UK,1.6\n1970Q2,Japan,2.0\n")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load_houses(houses)
    monkeypatch.setattr(script, "registered", lambda path, _: path)
    table = script.load_houses(houses)
    assert table["UK"].tolist() == [1.5, 1.6] and np.isnan(table["Japan"].iloc[0])
    monkeypatch.setattr(script, "load", lambda *_: _world(0.01))
    script.main(["check", "h.csv", "c.zip", "f.zip"])
    assert "599 months, 15 to 15 countries ranked" in capsys.readouterr().out
    args = ["run", "h.csv", "c.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"cool_houses"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:4])
