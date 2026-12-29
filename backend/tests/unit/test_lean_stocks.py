"""The two ideas on stocks and orders use only published months and decide by a fixed rule."""

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import lean_stocks as script

from app.research.lab import lean_stocks as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1992-01", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]
GOODS, ORDERED = NAMES[:30], NAMES[:12]


def _frame(values: Any, names: list[str] = NAMES) -> pd.DataFrame:
    shape = (len(MONTHS), len(names))
    return pd.DataFrame(np.broadcast_to(values, shape), MONTHS, names).astype(float)


def _table() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(3)
    return {
        name: _frame(rng.uniform(80.0, 120.0, (len(MONTHS), len(names))), names)
        for name, names in (("stocks", GOODS), ("sales", GOODS), ("orders", ORDERED))
    }


def _world(edge: float, idea: str = "lean_stocks") -> script.Data:
    """The industries that `idea` holds earn `edge` more in the month after."""
    table = _table()
    score = lab.scores(table)[idea].reindex(columns=NAMES)
    good = score.rank(axis=1, ascending=False) <= lab.HELD[idea]
    rng = np.random.default_rng(4)
    shared = rng.normal(0.01, 0.04, len(MONTHS))
    value = _frame(shared[:, None] + rng.normal(0.0, 0.02, (len(MONTHS), 49)))
    value += edge * good.shift(1, fill_value=False).to_numpy(dtype=float)
    panel = IndustryPanel(value, value, _frame(1.0), _frame(1.0), pd.Series(shared, MONTHS))
    return panel, pd.Series(0.002, MONTHS), table


def test_scores_compare_stocks_with_sales_and_orders_with_sales() -> None:
    table = {
        "stocks": _frame(100.0, GOODS),
        "sales": _frame(50.0, GOODS),
        "orders": _frame(50.0, ORDERED),
    }
    table["stocks"].iloc[30, 2] = 110.0
    table["sales"].iloc[30, 3] = 80.0
    table["orders"].iloc[30, 4] = -10.0
    found = lab.scores(table)
    lean, booked = found["lean_stocks"], found["full_order_books"]
    assert lean.iloc[:17].isna().all().all() and lean.iloc[17:].notna().all().all()
    assert (lean.iloc[32, :5] == 0.0).all()
    assert lean.iloc[33, 2] == pytest.approx(-np.log(1.1))
    assert lean.iloc[33, 3] == pytest.approx(np.log(1.2))
    assert lean.iloc[45, 2] == pytest.approx(np.log(1.1))
    assert booked.iloc[33, 4] == pytest.approx(0.9)
    assert booked.iloc[33, 5] == pytest.approx(1.0)
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores({name: frame.drop(MONTHS[5]) for name, frame in table.items()})


@settings(max_examples=25, deadline=None)
@given(
    st.integers(20, len(MONTHS) - 4),
    st.integers(0, 11),
    st.sampled_from(["stocks", "sales", "orders"]),
)
def test_a_figure_changes_no_score_before_it_is_published(row: int, column: int, name: str) -> None:
    table = _table()
    before = lab.scores(table)
    table[name].iloc[row, column] *= 2.0
    after = lab.scores(table)
    for idea, score in before.items():
        pd.testing.assert_frame_equal(score.iloc[: row + 3], after[idea].iloc[: row + 3])
    assert any(not before[i].iloc[row + 3].equals(after[i].iloc[row + 3]) for i in before)


def test_the_highest_live_industries_are_held_and_ties_keep_the_order() -> None:
    score = _frame(0.0, ORDERED)
    score.iloc[:, 9] = 1.0
    live = _frame(1.0, ORDERED) > 0.0
    live.iloc[:, 0] = False
    weights = lab.highest(score, live, 4)
    assert weights.sum(axis=1).to_numpy() == pytest.approx(1.0)
    assert list(weights.columns[weights.iloc[0] > 0.0]) == [*ORDERED[1:4], ORDERED[9]]
    live.iloc[4, :5] = False
    with pytest.raises(ValueError, match="too few"):
        lab.highest(score, live, 4)


@pytest.mark.parametrize(("idea", "peers"), [("lean_stocks", 30), ("full_order_books", 12)])
def test_a_real_effect_is_found(idea: str, peers: int) -> None:
    found = lab.look(*_world(0.01, idea))
    assert (found.look.start, found.look.end) == ("1993-07", "2026-10")
    result = found.ideas[idea]
    assert result.supported and result.industries == peers
    costs = 2.0 * result.yearly_turnover * 0.001
    expected = 0.12 * (1.0 - lab.HELD[idea] / peers) - costs
    assert result.yearly_vs_peers == pytest.approx(expected, abs=0.015)
    other = next(name for name in lab.HELD if name != idea)
    assert not found.ideas[other].supported


def test_no_effect_is_not_supported() -> None:
    assert not any(idea.supported for idea in lab.look(*_world(0.0)).ideas.values())


def test_peers_that_all_beat_the_market_do_not_support_an_idea() -> None:
    panel, bills, table = _world(-0.002)
    panel.value.loc[:, GOODS] += 0.01
    found = lab.look(panel, bills, table)
    assert found.look.ideas["lean_stocks"].supported
    assert found.ideas["lean_stocks"].yearly_vs_peers < 0.0
    assert not found.ideas["lean_stocks"].supported


def test_unusable_data_is_refused() -> None:
    panel, bills, table = _world(0.0)
    unknown = {name: frame.rename(columns={"i00": "x"}) for name, frame in table.items()}
    with pytest.raises(ValueError, match="unknown industry"):
        lab.look(panel, bills, unknown)
    with pytest.raises(ValueError, match="tested months"):
        lab.look(panel, bills, {name: frame.iloc[:-2] for name, frame in table.items()})
    panel.value.iloc[-1] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.look(panel, bills, table)


def test_the_stored_table_is_whole() -> None:
    table = script.table()
    assert table["sales"].shape == table["stocks"].shape == (len(MONTHS), 30)
    assert table["orders"].shape == (len(MONTHS), 12)
    assert (table["sales"] > 0.0).all().all() and (table["stocks"] > 0.0).all().all()
    assert table["orders"].iloc[1:].notna().all().all()


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.01))
    script.main(["check", "i.zip", "f.zip"])
    assert "full_order_books: 400 months, 4 of 12 held" in capsys.readouterr().out
    args = ["run", "i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"lean_stocks"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:3])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
