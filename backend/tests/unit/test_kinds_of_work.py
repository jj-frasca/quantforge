"""The two ideas on kinds of work use only published tables and decide by a fixed rule."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import kinds_of_work as script

from app.research.lab import kinds_of_work as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("2004-01", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]
RANKED = NAMES[:44]
YEARS = range(2003, 2025)


def _frame(values: object) -> pd.DataFrame:
    shape = (len(MONTHS), len(NAMES))
    return pd.DataFrame(np.broadcast_to(np.asarray(values), shape), MONTHS, NAMES).astype(float)


def _work() -> lab.Work:
    rng = np.random.default_rng(5)
    mobile = pd.DataFrame(rng.uniform(2.0, 16.0, (len(YEARS), 44)), list(YEARS), RANKED)
    alike = {}
    for year in YEARS:
        half = np.triu(rng.uniform(0.0, 1.0, (44, 44)) ** 8, 1)
        alike[year] = pd.DataFrame(half + half.T, RANKED, RANKED)
    return lab.Work(mobile, alike)


def _world(edge: float, idea: str = "mobile_workers") -> script.Data:
    """The industries that `idea` holds earn `edge` more in the month after."""
    work = _work()
    rng = np.random.default_rng(6)
    shared = rng.normal(0.01, 0.04, len(MONTHS))
    value = _frame(shared[:, None] + rng.normal(0.0, 0.02, (len(MONTHS), 49)))
    for month in MONTHS[MONTHS > lab.START - 1]:
        score = lab.scores(value[RANKED], work, pd.PeriodIndex([month - 1]))[idea]
        value.loc[month, score.columns[score.iloc[0].rank(ascending=False) <= 10]] += edge
    panel = IndustryPanel(value, value, _frame(1.0), _frame(1.0), pd.Series(shared, MONTHS))
    return panel, pd.Series(0.002, MONTHS), work


def test_a_table_counts_from_december_of_the_next_year() -> None:
    assert [lab.table_year(pd.Period(m, "M")) for m in ("2004-12", "2005-11", "2005-12")] == [
        2003,
        2003,
        2004,
    ]


def test_scores_are_mobility_and_the_partners_last_month() -> None:
    returns = _frame(0.0)[["i00", "i01", "i02"]]
    returns.loc["2005-03"] = [0.10, 0.02, -0.04]
    alike = pd.DataFrame(
        [[0.0, 3.0, 1.0], [3.0, 0.0, 0.0], [1.0, 0.0, 0.0]], returns.columns, returns.columns
    )
    work = lab.Work(pd.DataFrame([[1.0, 2.0, 3.0]], [2003], returns.columns), {2003: alike})
    found = lab.scores(returns, work, pd.PeriodIndex(["2005-03"], freq="M"))
    assert found["mobile_workers"].iloc[0].tolist() == [1.0, 2.0, 3.0]
    assert found["shared_workers"].iloc[0].to_list() == pytest.approx([0.005, 0.10, 0.10])
    returns.loc["2005-03", "i02"] = np.nan
    found = lab.scores(returns, work, pd.PeriodIndex(["2005-03"], freq="M"))
    assert found["shared_workers"].loc["2005-03", "i00"] == pytest.approx(0.02)


@settings(max_examples=20, deadline=None)
@given(st.integers(12, len(MONTHS) - 1), st.integers(0, 43))
def test_later_returns_and_tables_change_no_score(row: int, column: int) -> None:
    returns = _frame(0.01)[RANKED]
    work = _work()
    chosen = MONTHS[11:row]
    if len(chosen) == 0:
        return
    before = lab.scores(returns, work, chosen)
    returns.iloc[row, column] = 0.9
    late = [year for year in YEARS if year > lab.table_year(chosen[-1])]
    work.mobile.loc[late] *= 2.0
    changed = {y: t * 2.0 if y in late else t for y, t in work.alike.items()}
    after = lab.scores(returns, lab.Work(work.mobile, changed), chosen)
    for idea, score in before.items():
        pd.testing.assert_frame_equal(score, after[idea])


@pytest.mark.parametrize("idea", ["mobile_workers", "shared_workers"])
def test_a_real_effect_is_found(idea: str) -> None:
    found = lab.look(*_world(0.01, idea))
    assert (found.look.start, found.look.end) == ("2005-01", "2026-10")
    result = found.ideas[idea]
    assert result.supported and result.industries == 44
    costs = 2.0 * result.yearly_turnover * 0.001
    assert result.yearly_vs_peers == pytest.approx(0.12 * 34 / 44 - costs, abs=0.015)


def test_no_effect_is_not_supported() -> None:
    assert not any(idea.supported for idea in lab.look(*_world(0.0)).ideas.values())


def test_peers_that_all_beat_the_market_do_not_support_an_idea() -> None:
    panel, bills, work = _world(-0.002)
    panel.value.loc[:, RANKED] += 0.01
    found = lab.look(panel, bills, work)
    assert found.look.ideas["mobile_workers"].supported
    assert found.ideas["mobile_workers"].yearly_vs_peers < 0.0
    assert not found.ideas["mobile_workers"].supported


def test_unusable_data_is_refused() -> None:
    panel, bills, work = _world(0.0)
    unknown = lab.Work(work.mobile.rename(columns={"i00": "x"}), work.alike)
    with pytest.raises(ValueError, match="unknown industry"):
        lab.look(panel, bills, unknown)
    with pytest.raises(ValueError, match="tested months"):
        lab.look(panel, bills, lab.Work(work.mobile.drop(2010), work.alike))
    panel.value.iloc[-1] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.look(panel, bills, work)


def test_the_stored_tables_are_whole() -> None:
    work = script.work()
    assert work.mobile.shape == (22, 44) and (work.mobile > 1.0).all().all()
    assert list(work.alike) == list(YEARS)
    for table in work.alike.values():
        assert list(table.columns) == list(work.mobile.columns) == list(table.index)
        assert (np.diag(table) == 0.0).all() and np.allclose(table, table.T)
        assert table.max().max() < 1.0


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.0))
    script.main(["check", "i.zip", "f.zip"])
    assert "shared_workers: 262 months, 10 of 44 held" in capsys.readouterr().out
    args = ["run", "i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"mobile_workers"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:3])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
