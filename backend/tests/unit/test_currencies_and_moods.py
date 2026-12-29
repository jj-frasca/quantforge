"""Cheap currencies and gloomy consumers (ADR-566, ADR-567), on made-up figures and returns."""

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import currencies_and_moods as script

from app.research.lab import currencies_and_moods as lab
from app.research.lab.follow_americans import positions

IDEAS = list(lab.REASONS)
KNOWN = pd.period_range("1970-01", "2026-10", freq="M")
MONTHS = pd.period_range("1975-01", "2025-12", freq="M")
NAMES = [f"C{number:02d}" for number in range(15)]


def _figures() -> pd.DataFrame:
    steps = np.random.default_rng(8).normal(0.0, 0.02, (len(KNOWN), 15))
    return pd.DataFrame(100.0 * np.exp(steps.cumsum(axis=0)), KNOWN, NAMES)


def _returns(idea: str, edge: float) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
    """Countries earn `edge` more after they were chosen, and less after they were owed."""
    rng = np.random.default_rng(10)
    side = np.sign(positions(lab.scores(idea, _figures()).dropna())).shift(1)
    noise = pd.DataFrame(rng.normal(0.006, 0.04, (len(MONTHS), 15)), MONTHS, NAMES)
    market = pd.Series(rng.normal(0.008, 0.04, len(MONTHS)), MONTHS)
    return market, pd.Series(0.002, MONTHS), noise + edge * side.reindex(MONTHS).fillna(0.0)


def test_a_currency_is_cheap_against_five_years_before() -> None:
    figures = pd.DataFrame(100.0, KNOWN, NAMES)
    figures.loc["2000-01":, "C03"] = 50.0
    score = lab.scores("cheap_currencies", figures)["C03"]
    assert score["2000-04"] == 0.0 and score["2005-05"] == 0.0
    np.testing.assert_allclose(score["2000-05":"2005-04"], np.log(2.0))
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores("cheap_currencies", figures.drop(KNOWN[4]))


def test_a_mood_is_gloomy_against_its_five_year_average() -> None:
    figures = pd.DataFrame(100.0, KNOWN, NAMES)
    figures.loc["2000-01":, "C03"] = 94.0
    score = lab.scores("gloomy_consumers", figures)["C03"]
    assert score["2000-04"] == 0.0
    assert score["2000-05"] == pytest.approx(6.0)
    assert score["2002-11"] == pytest.approx(3.0)
    assert score["2005-05"] == pytest.approx(0.0)


@settings(max_examples=25, deadline=None)
@given(st.sampled_from(IDEAS), st.integers(60, len(KNOWN) - 1), st.integers(0, 14))
def test_a_figure_changes_no_score_before_it_is_published(idea: str, row: int, column: int) -> None:
    figures = _figures()
    before = lab.scores(idea, figures)
    figures.iloc[row, column] *= 2.0
    after = lab.scores(idea, figures)
    known = KNOWN[row] + 4
    pd.testing.assert_frame_equal(before.loc[: known - 1], after.loc[: known - 1])
    assert after.loc[known].iloc[column] < before.loc[known].iloc[column]


@pytest.mark.parametrize("idea", IDEAS)
def test_an_edge_is_found_and_noise_is_not(idea: str) -> None:
    found = lab.look(idea, *_returns(idea, 0.01), _figures())
    assert (found.start, found.end) == (str(lab.STARTS[idea]), "2025-12")
    assert found.ideas[idea].supported
    assert not lab.look(idea, *_returns(idea, 0.0), _figures()).ideas[idea].supported


@pytest.mark.parametrize("idea", IDEAS)
def test_figures_that_stop_early_are_refused(idea: str) -> None:
    with pytest.raises(ValueError, match="tested months"):
        lab.look(idea, *_returns(idea, 0.0), _figures().loc[:"2025-06"])


def test_the_script_accepts_only_registered_files(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong"
    wrong.write_bytes(b"x")
    for idea in IDEAS:
        with pytest.raises(SystemExit, match="not the registered file"):
            script.load_figures(wrong, idea)
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load_returns(wrong, wrong, ["UK"])


def test_the_script_reads_the_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(script, "registered", lambda path, _: path)
    figures, countries, factors = (tmp_path / name for name in ("f.csv", "c.zip", "k.zip"))
    figures.write_text("month,country,rate\n1970-01,UK,1.5\n1970-02,UK,1.6\n1970-02,Japan,2.0\n")
    table = script.load_figures(figures, IDEAS[0])
    assert table["UK"].tolist() == [1.5, 1.6] and np.isnan(table["Japan"].iloc[0])
    with zipfile.ZipFile(countries, "w") as archive:
        archive.writestr("UK.Dat", " Value-Weight Dollar Returns\n a\n b\n 197501 1.5 2\n\n")
    with zipfile.ZipFile(factors, "w") as archive:
        archive.writestr("F.csv", "x\n\n,Mkt-RF,SMB,HML,RF\n197501, 3.0, 0, 0, 0.5\n")
    market, bills, returns = script.load_returns(countries, factors, ["UK"])
    assert market.iloc[0] == pytest.approx(0.035) and bills.iloc[0] == pytest.approx(0.005)
    assert returns["UK"].tolist() == [0.015]


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    idea = "gloomy_consumers"
    monkeypatch.setattr(script, "load_figures", lambda *_: _figures())
    monkeypatch.setattr(script, "load_returns", lambda *_: _returns(idea, 0.01))
    args = [idea, "r.csv", "c.zip", "f.zip"]
    script.main(args)
    assert "456 months, 15 to 15 countries ranked" in capsys.readouterr().out
    script.main([*args, "--out", str(tmp_path / "out")])
    assert f'"{idea}"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main([*args, "--out", str(tmp_path / "out")])
