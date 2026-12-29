"""The new-rules idea uses only published months and decides by its fixed rule."""

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import new_rules as script

from app.research.lab import new_rules as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1995-01", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]
REGULATORS = {name: [f"a{n}", "both"] for n, name in enumerate(NAMES[:29])}
AGENCIES = [f"a{n}" for n in range(29)] + ["both"]


def _frame(values: Any, names: list[str] = NAMES) -> pd.DataFrame:
    shape = (len(MONTHS), len(names))
    return pd.DataFrame(np.broadcast_to(values, shape), MONTHS, names).astype(float)


def _rules() -> pd.DataFrame:
    counts = np.random.default_rng(1).poisson(8.0, (len(MONTHS), len(AGENCIES)))
    return _frame(counts, AGENCIES)


def _world(edge: float) -> script.Data:
    """The industries with the fewest new rules earn `edge` more in the month after."""
    rules = _rules()
    score = lab.scores(rules, REGULATORS)
    quiet = (score.rank(axis=1, ascending=False) <= 10).shift(1, fill_value=False)
    rng = np.random.default_rng(2)
    shared = rng.normal(0.01, 0.04, len(MONTHS))
    value = _frame(shared[:, None] + rng.normal(0.0, 0.02, (len(MONTHS), 49)))
    value[NAMES[:29]] += edge * quiet.to_numpy(dtype=float)
    panel = IndustryPanel(value, value, _frame(1.0), _frame(1.0), pd.Series(shared, MONTHS))
    return panel, pd.Series(0.002, MONTHS), rules, REGULATORS


def test_the_score_compares_the_last_year_with_the_five_years_before() -> None:
    rules = _frame(10.0, AGENCIES)
    rules.iloc[72:84, 3] = 20.0
    score = lab.scores(rules, REGULATORS)
    assert score.iloc[:71].isna().all().all() and score.iloc[71:].notna().all().all()
    assert score.iloc[71:, 0].abs().max() == pytest.approx(0.0)
    assert score.iloc[83, 3] == pytest.approx(-np.log((360 + 5) / (240 + 5)))
    assert score.iloc[95, 3] == pytest.approx(-np.log((240 + 5) / (264 + 5)))
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores(rules.drop(MONTHS[5]), REGULATORS)


@settings(max_examples=25, deadline=None)
@given(st.integers(72, len(MONTHS) - 2), st.integers(0, 29), st.integers(1, 500))
def test_a_later_rule_never_changes_an_earlier_score(row: int, agency: int, extra: int) -> None:
    rules = _rules()
    before = lab.scores(rules, REGULATORS)
    rules.iloc[row, agency] += extra
    after = lab.scores(rules, REGULATORS)
    pd.testing.assert_frame_equal(before.iloc[:row], after.iloc[:row])
    assert not before.iloc[row].equals(after.iloc[row])


def test_ten_live_industries_are_held_and_ties_keep_the_order() -> None:
    score = _frame(0.0, NAMES[:29])
    score.iloc[:, 20] = 1.0
    live = _frame(1.0, NAMES[:29]) > 0.0
    live.iloc[:, 0] = False
    weights = lab.fewest(score, live)
    assert weights.sum(axis=1).to_numpy() == pytest.approx(1.0)
    assert list(weights.columns[weights.iloc[0] > 0.0]) == [*NAMES[1:10], NAMES[20]]
    live.iloc[4, :12] = False
    with pytest.raises(ValueError, match="too few"):
        lab.fewest(score, live)


def test_a_real_effect_is_found() -> None:
    found = lab.look(*_world(0.01))
    idea = found.look.ideas["few_new_rules"]
    assert (found.look.start, found.look.end) == ("2001-01", "2026-10")
    assert found.supported and idea.supported
    costs = 2.0 * found.yearly_turnover * 0.001
    assert found.yearly_vs_regulated_industries == pytest.approx(0.12 * 19 / 29 - costs, abs=0.015)
    assert 0.0 < found.yearly_turnover <= 12.0


def test_no_effect_is_not_supported() -> None:
    assert not lab.look(*_world(0.0)).supported


def test_regulated_industries_that_all_beat_the_market_do_not_support_the_idea() -> None:
    panel, bills, rules, regulators = _world(-0.002)
    panel.value.loc[:, NAMES[:29]] += 0.01
    found = lab.look(panel, bills, rules, regulators)
    assert found.look.ideas["few_new_rules"].supported
    assert found.yearly_vs_regulated_industries < 0.0
    assert not found.supported


def test_unusable_data_is_refused() -> None:
    panel, bills, rules, regulators = _world(0.0)
    with pytest.raises(ValueError, match="unknown industry"):
        lab.look(panel, bills, rules, {**regulators, "x": ["a1"]})
    with pytest.raises(ValueError, match="tested months"):
        lab.look(panel, bills, rules.iloc[:-2], regulators)
    panel.value.iloc[-1] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.look(panel, bills, rules, regulators)


def test_the_stored_tables_fit_each_other() -> None:
    rules, regulators = script.tables()
    assert len(regulators) == 29
    assert {name for found in regulators.values() for name in found} == set(rules.columns)
    assert rules.index.equals(MONTHS)


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.01))
    script.main(["check", "i.zip", "f.zip"])
    assert "310 months, 10 of 29 industries held" in capsys.readouterr().out
    args = ["run", "i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"few_new_rules"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:3])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
