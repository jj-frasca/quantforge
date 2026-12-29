"""The ideas about who buys use only printed tables and decide by the fixed rule."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import buyers_batch as script
from scripts import linked_table

from app.research.lab import buyers_batch as lab
from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.linked_industries import GROUPS, PRINTED

MONTHS = pd.period_range("1973-01", "2026-10", freq="M")
LINKED = [name for names in GROUPS.values() for name in names]
NAMES = [*LINKED, "Gold", "Other"]


def _panel(value: np.ndarray, market: float = 0.01) -> IndustryPanel:
    frame = pd.DataFrame(value, MONTHS, NAMES)
    firms, size = (pd.DataFrame(1.0, MONTHS, NAMES) for _ in range(2))
    return IndustryPanel(frame, frame, firms, size, pd.Series(market, MONTHS))


def _buyers() -> pd.DataFrame:
    rng = np.random.default_rng(3)
    rows = [
        (year, group, *rng.uniform(1.0, 40.0, 2), 100.0) for year in PRINTED for group in GROUPS
    ]
    return pd.DataFrame(rows, columns=["table", "group", "government", "abroad", "total"])


def _dollar() -> pd.Series:
    steps = np.random.default_rng(4).normal(0.0, 0.02, len(MONTHS))
    return pd.Series(np.log1p(steps).cumsum(), MONTHS).rolling(12).sum()


def test_the_party_changes_on_inauguration_day() -> None:
    party = lab.democrat(pd.period_range("1974-12", "2026-10", freq="M"))
    assert not party["1976-12"] and party["1977-01"] and party["1980-12"]
    assert not party["1981-01"] and party["1993-01"] and not party["2001-01"]
    assert party["2009-01"] and not party["2017-01"] and party["2021-01"]
    assert not party["2025-01"] and not party["2026-10"]


def test_the_scores_turn_with_the_party_and_the_dollar() -> None:
    buyers, dollar = _buyers(), _dollar()
    found = lab.scores(buyers, dollar, MONTHS, NAMES)
    assert set(found) == set(lab.REASONS) == set(lab.STARTS)
    row = buyers[(buyers["table"] == 1967) & (buyers["group"] == "Guns")].iloc[0]
    state = found["state_customers"]["Guns"]
    assert state["1976-12"] == pytest.approx(-row["government"] / 100.0)
    assert state["1977-01"] == pytest.approx(row["government"] / 100.0)
    when = pd.Period("1985-06", "M")
    row = buyers[(buyers["table"] == 1977) & (buyers["group"] == "Trade")].iloc[0]
    expected = -np.sign(dollar[when]) * row["abroad"] / 100.0
    assert found["weak_dollar"].loc[when, "Rtail"] == pytest.approx(expected)
    assert found["weak_dollar"].loc[when, "Whlsl"] == pytest.approx(expected)
    assert found["weak_dollar"].loc[when, ["Gold", "Other"]].isna().all()


def test_a_table_is_used_only_from_the_end_of_the_year_it_was_printed() -> None:
    buyers = _buyers()
    changed = buyers.copy()
    changed.loc[changed["table"] == 1982, ["government", "abroad"]] /= 2.0
    before, after = (lab.scores(b, _dollar(), MONTHS, NAMES) for b in (buyers, changed))
    for idea in lab.REASONS:
        moved = (before[idea] - after[idea]).abs().max(axis=1) > 1e-12
        assert (moved[moved].index[0], moved[moved].index[-1]) == (
            pd.Period("1991-12", "M"),
            pd.Period("1994-11", "M"),
        )


def test_the_first_table_has_no_exports() -> None:
    found = lab.scores(_buyers(), _dollar(), MONTHS, NAMES)["weak_dollar"]
    assert found.loc[:"1979-11"].isna().all().all()
    assert found.loc["1979-12":, LINKED].notna().all().all()


def test_a_real_effect_is_found() -> None:
    buyers, dollar = _buyers(), _dollar()
    score = lab.scores(buyers, dollar, MONTHS, NAMES)["state_customers"][LINKED]
    value = 0.01 + np.random.default_rng(5).normal(0.0, 0.02, (len(MONTHS), len(NAMES)))
    for month in range(24, len(MONTHS)):
        best = np.argsort(-score.iloc[month - 1].to_numpy(), kind="stable")[:10]
        value[month, best] += 0.01
    result = lab.run_once(_panel(value), buyers, dollar)
    idea = result.ideas["state_customers"]
    assert (idea.start, result.ideas["weak_dollar"].start) == ("1975-01", "1980-01")
    assert idea.supported and idea.yearly_vs_all_industries > 0.05


def test_the_saved_tables_are_the_registered_ones() -> None:
    buyers, dollar = script.tables()
    assert set(buyers["table"]) == set(PRINTED) and set(buyers["group"]) == set(GROUPS)
    assert (buyers["government"] + buyers["abroad"] <= buyers["total"] + 0.2).all()
    guns = buyers[buyers["group"] == "Guns"]
    assert (guns["government"] / guns["total"] > 0.6).all()
    assert dollar.loc["1979-12":"2026-10"].notna().all()
    assert (np.diff(dollar.index.asi8) == 1).all()


def test_the_dollar_change_never_mixes_the_two_indices() -> None:
    months = pd.period_range("2017-01", "2020-12", freq="M")
    old = pd.Series(90.0, months).where(months <= pd.Period("2018-12", "M"))
    new = pd.Series(110.0, months).where(months >= pd.Period("2018-01", "M"))
    change = script.yearly_change(pd.DataFrame({"major": old, "advanced": new}))
    assert change.loc["2018-01":].tolist() == pytest.approx([0.0] * 36)


def test_only_sales_count_and_the_oldest_table_hides_exports(tmp_path: Path) -> None:
    for year, name in linked_table.SOURCES.items():
        lines = {
            1982: ["13960000000100", "13940000000050", "13930000000990"],
            1987: ["13   ,96    ,2       10.0", "13   ,94    ,2        5.0"],
            1992: ["13,96C,2,10", "13,94,2,5", "13,95,2,-9"],
        }.get(year, ["13 96 10.0", "13 94 5.0", "13 60 5.0", "13 93 9.0"])
        (tmp_path / name).write_text("\n".join(lines) + "\n\n")
    found = linked_table.final_sales(tmp_path).set_index("table")
    assert found.loc[1972, ["government", "abroad", "total"]].tolist() == [10.0, 5.0, 20.0]
    assert found.loc[1967, ["government", "abroad", "total"]].tolist() == [10.0, 0.0, 15.0]
    assert found.loc[1992, ["government", "abroad", "total"]].tolist() == [10.0, 5.0, 15.0]


def test_the_batch_runs_once(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["a.zip", "b.zip", str(tmp_path)])
