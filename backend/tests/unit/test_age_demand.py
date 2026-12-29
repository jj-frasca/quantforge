"""The age idea looks ahead only through people already alive and counted."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import age_demand as script

from app.research.lab import age_demand as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1950-01", "2026-10", freq="M")
PAIRED = [f"I{n}" for n in range(26)]
NAMES = [*PAIRED, "X"]
YEARS = pd.Index(range(1950, 2025), name="year")
AGES = pd.Index(range(0, 105, 5), name="age")


def _panel(value: np.ndarray, market: float = 0.01) -> IndustryPanel:
    frame = pd.DataFrame(value, MONTHS, NAMES)
    firms, size = (pd.DataFrame(1.0, MONTHS, NAMES) for _ in range(2))
    return IndustryPanel(frame, frame, firms, size, pd.Series(market, MONTHS))


def _people() -> pd.DataFrame:
    steps = np.random.default_rng(3).normal(0.01, 0.05, (len(YEARS), len(AGES)))
    return pd.DataFrame(1000.0 * np.exp(steps.cumsum(axis=0)), YEARS, AGES)


def _spending() -> pd.DataFrame:
    size = (len(PAIRED), len(lab.HEADS))
    return pd.DataFrame(np.random.default_rng(4).uniform(1.0, 10.0, size), PAIRED, list(lab.HEADS))


def test_a_steady_population_keeps_its_ages() -> None:
    people = pd.DataFrame(1000.0, YEARS, AGES)
    ahead = lab.look_ahead(lab.by_five(people), 1)
    assert ahead.loc[1960].tolist() == pytest.approx([1000.0] * 15 + [6000.0])


def test_a_large_generation_moves_up_ten_years() -> None:
    people = pd.DataFrame(1000.0, YEARS, AGES)
    for year in YEARS:
        age = (year - 1970) // 5 * 5
        if age >= 0:
            people.loc[year, age] = 1500.0
    ahead = lab.look_ahead(lab.by_five(people), 2)
    assert ahead.loc[1980, 20] == pytest.approx(1500.0)
    assert ahead.loc[1980, 25] == pytest.approx(1000.0)


def test_the_score_is_growth_between_five_and_ten_years_ahead() -> None:
    people, spending = _people(), _spending()
    found = lab.demand_growth(people, spending)
    one, two = (lab.heads(lab.look_ahead(lab.by_five(people), n)) for n in (1, 2))
    per_person = spending / lab.heads(lab.by_five(people)).loc[2024]
    expected = np.log(
        (two.loc[1990] @ per_person.loc["I3"]) / (one.loc[1990] @ per_person.loc["I3"])
    )
    assert found.loc[1990, "I3"] == pytest.approx(expected)
    assert found.index[0] == 1955


def test_a_count_is_used_only_from_the_end_of_the_next_year() -> None:
    people = _people()
    changed = people.copy()
    changed.loc[2000] *= np.linspace(0.5, 2.0, len(AGES))
    before, after = (lab.scores(p, _spending(), MONTHS, NAMES) for p in (people, changed))
    moved = (before - after).abs().max(axis=1) > 1e-12
    assert moved[moved].index[0] == pd.Period("2001-12", "M")


def test_missing_people_are_refused() -> None:
    with pytest.raises(ValueError, match="consecutive"):
        lab.demand_growth(_people().drop(index=1980), _spending())
    people = _people()
    people.iloc[4, 4] = 0.0
    with pytest.raises(ValueError, match="above zero"):
        lab.demand_growth(people, _spending())


def test_a_real_effect_is_found_and_other_industries_are_left_out() -> None:
    people, spending = _people(), _spending()
    score = lab.scores(people, spending, MONTHS, NAMES)
    value = 0.01 + np.random.default_rng(5).normal(0.0, 0.02, (len(MONTHS), len(NAMES)))
    for month in range(1, len(MONTHS)):
        row = score.iloc[month - 1][PAIRED]
        if row.notna().all():
            value[month, np.argsort(-row.to_numpy(), kind="stable")[:10]] += 0.01
    result = lab.run_once(_panel(value), people, spending)
    idea = result.ideas["ageing_demand"]
    assert (idea.start, result.end) == ("1957-01", "2026-10")
    assert idea.supported and idea.adjusted_p == idea.p_vs_market
    value[:, -1] = 0.5
    assert lab.run_once(_panel(value), people, spending) == result


def test_the_saved_tables_are_the_registered_ones() -> None:
    people, spending = script.tables()
    assert list(people.index) == list(YEARS) and list(people.columns) == list(AGES)
    assert (people > 0.0).all(axis=None) and (spending > 0.0).all(axis=None)
    assert spending.shape == (26, 7)
    # Total spending of households whose head is 25 to 34: 20.34 million households at $5,712.
    assert spending.loc["Food", 25] == pytest.approx(20340 * 5712)
    assert spending.loc["Insur", 75] == pytest.approx(15792 * (5098 + 1323 + 547))


def test_the_idea_runs_once(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["a.zip", "b.zip", str(tmp_path)])
