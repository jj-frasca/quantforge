"""The investment batch uses only published years and decides by its fixed rule."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import investment_batch as script
from scripts import investment_table

from app.research.lab import industry_investment as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1953-06", "2026-10", freq="M")
PAIRED = list(investment_table.INDUSTRIES)
NAMES = [*PAIRED, "RlEst", "Other"]
YEARS = pd.Index(range(1947, 2026), name="year")


def _panel(value: np.ndarray, market: float = 0.01) -> IndustryPanel:
    frame = pd.DataFrame(value, MONTHS, NAMES)
    firms, size = (pd.DataFrame(1.0, MONTHS, NAMES) for _ in range(2))
    return IndustryPanel(frame, frame, firms, size, pd.Series(market, MONTHS))


def _table(seed: int = 3) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    shape = (len(YEARS), len(PAIRED))
    total = pd.DataFrame(100.0 * np.exp(rng.normal(0.0, 0.2, shape)), YEARS, PAIRED)
    stock = pd.DataFrame(np.exp(rng.normal(0.02, 0.02, shape).cumsum(axis=0)), YEARS, PAIRED)
    return {
        "investment": total,
        "stock": stock,
        "research": total * rng.uniform(0.1, 0.5, shape),
    }


def _world(edge: float) -> tuple[IndustryPanel, dict[str, pd.DataFrame]]:
    """Industries that built least against their own past earn `edge` more a month."""
    table = _table()
    value = 0.01 + np.random.default_rng(5).normal(0.0, 0.02, (len(MONTHS), len(NAMES)))
    total = table["investment"].to_numpy()
    for month, when in enumerate(MONTHS):
        row = when.year - 2 - YEARS[0]
        if row >= 3:
            best = np.argsort(total[row] / total[row - 3 : row].mean(axis=0), kind="stable")[:10]
            value[month, best] += edge
    return _panel(value), table


@pytest.fixture(scope="module")
def strong() -> tuple[IndustryPanel, dict[str, pd.DataFrame]]:
    return _world(0.01)


def test_the_scores_are_the_registered_ratios() -> None:
    table = {name: frame.copy() for name, frame in _table().items()}
    for year, total in ((1957, 10.0), (1958, 20.0), (1959, 30.0), (1960, 40.0), (1955, 50.0)):
        table["investment"].loc[year, "Steel"] = total
    table["research"].loc[[1955, 1960], "Steel"] = [5.0, 8.0]
    table["stock"].loc[[1955, 1960], "Steel"] = [80.0, 100.0]
    found = lab.scores(table, MONTHS)
    assert set(found) == set(lab.REASONS)
    month = pd.Period("1961-12", "M")
    assert found["slow_building"].loc[month, "Steel"] == pytest.approx(-2.0)
    assert found["little_capacity"].loc[month, "Steel"] == pytest.approx(-1.25)
    assert found["more_research"].loc[month, "Steel"] == pytest.approx(0.1)


def test_a_year_is_used_only_from_the_end_of_the_next_one() -> None:
    table = _table()
    changed = {name: frame.copy() for name, frame in table.items()}
    for frame in changed.values():
        frame.loc[2000:] *= np.linspace(0.5, 2.0, len(PAIRED))
    changed["research"].loc[2000:] *= 0.5
    before, after = (lab.scores(t, MONTHS) for t in (table, changed))
    for idea in lab.REASONS:
        moved = (before[idea] - after[idea]).abs().max(axis=1) > 1e-12
        assert moved[moved].index[0] == pd.Period("2001-12", "M")


def test_a_missing_year_is_refused() -> None:
    table = {name: frame.drop(index=1980) for name, frame in _table().items()}
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores(table, MONTHS)


def test_a_real_effect_is_found(strong: tuple[IndustryPanel, dict[str, pd.DataFrame]]) -> None:
    result = lab.run_once(*strong)
    assert (result.start, result.end) == ("1954-01", "2026-10")
    found = result.ideas["slow_building"]
    assert found.supported
    assert found.yearly_vs_paired_industries > 0.05
    for idea in result.ideas.values():
        assert idea.adjusted_p >= idea.p_vs_market
        assert 0.0 < idea.yearly_turnover <= 12.0


def test_an_effect_in_one_half_is_not_supported(
    strong: tuple[IndustryPanel, dict[str, pd.DataFrame]],
) -> None:
    value = strong[0].value.copy()
    value.loc[lab.MIDDLE + 1 :] = 0.0099
    idea = lab.run_once(_panel(value.to_numpy()), strong[1]).ideas["slow_building"]
    assert idea.adjusted_p <= lab.ALPHA and idea.second_half_vs_market < 0.0
    assert not idea.supported


def test_beating_the_market_with_every_industry_is_not_support() -> None:
    panel, table = _world(0.0)
    result = lab.run_once(_panel(panel.value.to_numpy() + 0.01), table)
    worse = [i for i in result.ideas.values() if i.yearly_vs_paired_industries <= 0.0]
    assert worse and all(i.adjusted_p <= lab.ALPHA for i in result.ideas.values())
    assert not any(i.supported for i in worse)


def test_too_few_industries_stop_the_run(
    strong: tuple[IndustryPanel, dict[str, pd.DataFrame]],
) -> None:
    value = strong[0].value.copy()
    value.loc[:"1970-01", NAMES[:25]] = np.nan
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(_panel(value.to_numpy()), strong[1])


def test_the_table_adds_nothing_to_the_bureaus_figures(tmp_path: Path) -> None:
    assert len(PAIRED) == 47
    lines = {
        code: number
        for number, code in enumerate(sorted(set(investment_table.INDUSTRIES.values())), 2)
    }
    register = ["%SeriesCode,SeriesLabel,MetricName,CalculationType,DefaultScale,TableId:LineNo,P"]
    data = ["%SeriesCode,Period,Value"]
    for code, number in lines.items():
        for name, (prefix, suffix, table) in investment_table.TABLES.items():
            series = f"{prefix}{code}{suffix}"
            register.append(f'{series},"{name}","x","Level",-6,{table}:{number},NONE')
            data += [f'{series},{year},"1,{number:03d}.5"' for year in (1947, 1948)]
    (tmp_path / "register.txt").write_text("\n".join(register))
    (tmp_path / "data.txt").write_text("\n".join(data))
    out = tmp_path / "out.csv.gz"
    investment_table.main([str(out), str(tmp_path / "data.txt"), str(tmp_path / "register.txt")])
    rows = pd.read_csv(out)
    assert len(rows) == 2 * 47
    steel = rows[(rows["industry"] == "Steel") & (rows["year"] == 1948)].iloc[0]
    expected = 1000.5 + lines[investment_table.INDUSTRIES["Steel"]]
    assert steel[["investment", "research", "stock"]].tolist() == [expected] * 3


def test_a_series_outside_its_table_is_refused(tmp_path: Path) -> None:
    (tmp_path / "register.txt").write_text("%SeriesCode,a,b,c,d,TableId:LineNo,P\n")
    (tmp_path / "data.txt").write_text("%SeriesCode,Period,Value\n")
    with pytest.raises(ValueError, match="register"):
        investment_table.build(tmp_path / "data.txt", tmp_path / "register.txt")


def test_the_saved_table_is_the_registered_one() -> None:
    table = script.table()
    for frame in table.values():
        assert list(frame.index) == list(YEARS)
        assert set(frame.columns) == set(PAIRED)
        assert frame.notna().all().all()
    assert (table["investment"] > 0).all().all() and (table["stock"] > 0).all().all()
    assert (table["research"] <= table["investment"]).all().all()


def test_the_batch_runs_once(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["a.zip", "b.zip", str(tmp_path)])
