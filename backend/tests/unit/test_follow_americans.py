"""Following Americans abroad (ADR-564), on made-up trades and returns."""

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import follow_americans as script

from app.research.lab import follow_americans as lab
from app.research.lab.countries_on_top import SIZE

MONTHS = pd.period_range("1977-01", "2023-01", freq="M")
WHOLE = pd.period_range("1977-01", "2023-06", freq="M")
NAMES = [f"C{number:02d}" for number in range(15)]
NAME = "follow_americans"


def _flows(seed: int) -> pd.DataFrame:
    values = np.random.default_rng(seed).uniform(50.0, 150.0, (len(MONTHS), 15))
    return pd.DataFrame(values, MONTHS, NAMES)


def _world(edge: float) -> script.Data:
    """Countries earn `edge` more after they were chosen, and less after they were owed."""
    rng = np.random.default_rng(5)
    bought, sold = _flows(1), _flows(2)
    side = np.sign(lab.positions(lab.scores(bought, sold).iloc[11:]))
    lead = side.shift(1).reindex(WHOLE).fillna(0.0)
    countries = pd.DataFrame(rng.normal(0.006, 0.04, (len(WHOLE), 15)), WHOLE, NAMES)
    market = pd.Series(rng.normal(0.008, 0.04, len(WHOLE)), WHOLE)
    return market, pd.Series(0.002, WHOLE), countries + edge * lead, bought, sold


def test_the_score_is_a_year_of_net_buying_two_months_late() -> None:
    bought, sold = (pd.DataFrame(10.0, MONTHS, NAMES) for _ in range(2))
    bought.loc["1990-01", "C03"] = 50.0
    bought["C04"], sold["C04"] = 2.0, 2.0
    score = lab.scores(bought, sold)
    assert score.index[-1] == pd.Period("2023-03", "M")
    assert score.loc["1990-02", "C03"] == 0.0
    assert score.loc["1990-03", "C03"] == pytest.approx(40.0 / 280.0)
    assert score.loc["1991-03", "C03"] == 0.0
    assert score["C04"].isna().all()
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores(bought.drop(MONTHS[5]), sold.drop(MONTHS[5]))


def test_a_third_is_held_a_third_is_owed_and_missing_countries_are_left_out() -> None:
    score = pd.DataFrame(np.arange(15.0) * np.ones((3, 1)), MONTHS[:3], NAMES)
    score.iloc[1, 12:] = np.nan
    parts = lab.positions(score)
    np.testing.assert_allclose(parts.sum(axis=1), 0.0, atol=1e-12)
    np.testing.assert_allclose(parts.abs().sum(axis=1), SIZE)
    assert list(parts.columns[parts.iloc[0] > 0.0]) == NAMES[10:]
    assert list(parts.columns[parts.iloc[1] > 0.0]) == NAMES[8:12]
    assert list(parts.columns[parts.iloc[1] < 0.0]) == NAMES[:4]
    score.iloc[2, :7] = np.nan
    with pytest.raises(ValueError, match="too few"):
        lab.positions(score)


@settings(max_examples=25, deadline=None)
@given(st.integers(11, len(MONTHS) - 1), st.integers(0, 14), st.floats(200.0, 1e5))
def test_a_trade_changes_no_score_before_it_is_published(
    row: int, column: int, size: float
) -> None:
    bought, sold = _flows(1), _flows(2)
    before = lab.scores(bought, sold)
    bought.iloc[row, column] += size
    after = lab.scores(bought, sold)
    pd.testing.assert_frame_equal(before.iloc[:row], after.iloc[:row])
    assert after.index[row] == MONTHS[row] + 2
    assert after.iloc[row, column] > before.iloc[row, column]


def test_an_edge_is_found_and_noise_is_not() -> None:
    found = lab.look(*_world(0.01))
    assert (found.start, found.end) == ("1981-01", "2023-04")
    assert found.ideas[NAME].supported
    assert found.ideas[NAME].average_held == pytest.approx(SIZE)
    assert not lab.look(*_world(0.0)).ideas[NAME].supported


def test_unusable_data_is_refused() -> None:
    market, bills, countries, bought, sold = _world(0.0)
    with pytest.raises(ValueError, match="differ"):
        lab.look(market, bills, countries[NAMES[::-1]], bought, sold)
    with pytest.raises(ValueError, match="tested months"):
        lab.look(market, bills, countries.iloc[:-5], bought, sold)
    with pytest.raises(ValueError, match="tested months"):
        lab.look(market, bills, countries, bought.iloc[:-1], sold.iloc[:-1])
    countries.loc["2023-04"] = np.nan
    with pytest.raises(ValueError, match="no return"):
        lab.look(market, bills, countries, bought, sold)


def test_the_stored_table_is_whole() -> None:
    bought, sold = script.load_flows()
    assert bought.shape == sold.shape == (len(MONTHS), 20)
    assert bought.index.equals(MONTHS)
    missing = bought.isna().sum()
    assert sorted(missing[missing > 0].index) == ["Ireland", "NewZland"]


def test_the_country_files_are_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "c.zip"
    text = (
        "x\n Value-Weight Dollar Returns\n a\n b\n 197501 1.5 2\n 197502 -99.99 2\n 197503 3 2\n\n"
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("UK.Dat", text)
    monkeypatch.setattr(script, "registered", lambda found, _: found)
    table = script.load_countries(path, ["UK"])
    assert table["UK"].iloc[[0, 2]].tolist() == [0.015, 0.03]
    assert np.isnan(table["UK"].iloc[1]) and len(table) == 3


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.01))
    script.main(["check", "c.zip", "f.zip"])
    assert "508 months, 15 to 15 countries ranked" in capsys.readouterr().out
    args = ["run", "c.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert f'"{NAME}"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:3])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
