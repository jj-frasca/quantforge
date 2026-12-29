"""The commodity batch uses only published prices and decides by its fixed rule."""

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import commodity_batch as script

from app.research.lab import commodity_batch as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1960-01", "2026-10", freq="M")
NAMES = [f"I{n}" for n in range(49)]


def _panel(value: np.ndarray, market: float = 0.01) -> IndustryPanel:
    frame = pd.DataFrame(value, MONTHS, NAMES)
    firms, size = (pd.DataFrame(1.0, MONTHS, NAMES) for _ in range(2))
    return IndustryPanel(frame, frame, firms, size, pd.Series(market, MONTHS))


def _prices() -> pd.DataFrame:
    steps = np.random.default_rng(3).normal(0.0, 0.04, (len(MONTHS), 3))
    return pd.DataFrame(100.0 * np.exp(steps.cumsum(axis=0)), MONTHS, list(lab.REASONS))


def _world(pull: float) -> tuple[IndustryPanel, pd.DataFrame]:
    """Industries gain or lose from the three-month change in metals that ended two months before."""
    prices = _prices()
    change = np.log(prices["metals_lag"]).diff(3).shift(2).fillna(0.0).to_numpy()
    noise = np.random.default_rng(5).normal(0.0, 0.02, (len(MONTHS), len(NAMES)))
    return _panel(0.01 + noise + pull * np.outer(change, np.linspace(-1.0, 1.0, 49))), prices


@pytest.fixture(scope="module")
def strong() -> tuple[IndustryPanel, pd.DataFrame]:
    return _world(0.3)


def test_the_score_is_the_fitted_slope_times_the_newest_usable_change() -> None:
    panel, prices = _world(0.1)
    found = lab.scores(panel, prices)["metals_lag"]
    row = MONTHS.get_loc(pd.Period("1990-06", "M"))
    log = np.log(prices["metals_lag"].to_numpy())
    known = np.array([log[s - 2] - log[s - 5] for s in range(row - 119, row + 1)])
    gap = panel.value["I7"].to_numpy()[row - 119 : row + 1] - 0.01
    slope = np.polyfit(known, gap, 1)[0]
    assert found.iloc[row]["I7"] == pytest.approx(slope * (log[row - 1] - log[row - 4]))


def test_the_newest_price_and_later_ones_are_not_used() -> None:
    panel, prices = _world(0.1)
    when = pd.Period("1995-03", "M")
    later = prices.copy()
    later.loc[when:] *= np.random.default_rng(1).uniform(0.5, 2.0, later.loc[when:].shape)
    value = panel.value.copy()
    value.loc[when + 1 :] = 0.5
    before, after = lab.scores(panel, prices), lab.scores(_panel(value.to_numpy()), later)
    for idea in lab.REASONS:
        pd.testing.assert_frame_equal(before[idea].loc[:when], after[idea].loc[:when])
        assert not np.allclose(before[idea].loc[when + 1], after[idea].loc[when + 1])


def test_an_unchanged_price_keeps_the_last_direction() -> None:
    panel, prices = _world(0.1)
    when = pd.Period("1995-03", "M")
    prices.loc[when - 1] = prices.loc[when - 4]
    found = lab.scores(panel, prices)["metals_lag"].loc[when]
    assert found.nunique() == len(NAMES)


def test_an_industry_needs_a_full_history() -> None:
    panel, prices = _world(0.1)
    value = panel.value.copy()
    value.loc[:"1979-12", "I0"] = np.nan
    found = lab.scores(_panel(value.to_numpy()), prices)["metals_lag"]["I0"]
    assert found.first_valid_index() == pd.Period("1989-12", "M")


def test_a_missing_or_impossible_price_is_refused() -> None:
    panel, prices = _world(0.1)
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores(panel, prices.drop(index=pd.Period("1980-01", "M")))
    prices.iloc[50, 1] = 0.0
    with pytest.raises(ValueError, match="above zero"):
        lab.scores(panel, prices)


def test_a_real_effect_is_found(strong: tuple[IndustryPanel, pd.DataFrame]) -> None:
    result = lab.run_once(*strong)
    assert result.end == "2026-10"
    found = result.ideas["metals_lag"]
    assert (found.start, result.ideas["energy_lag"].start) == ("1972-01", "1984-01")
    assert found.supported and found.yearly_vs_all_industries > 0.05
    for idea in result.ideas.values():
        assert idea.adjusted_p >= idea.p_vs_market
        assert 0.0 < idea.yearly_turnover <= 12.0


def test_an_effect_in_one_half_is_not_supported(
    strong: tuple[IndustryPanel, pd.DataFrame],
) -> None:
    value = strong[0].value.copy()
    value.loc["1999-06":] = 0.0095
    idea = lab.run_once(_panel(value.to_numpy()), strong[1]).ideas["metals_lag"]
    assert idea.adjusted_p <= lab.ALPHA and idea.second_half_vs_market < 0.0
    assert not idea.supported


def test_beating_the_market_with_every_industry_is_not_support() -> None:
    panel, prices = _world(0.0)
    result = lab.run_once(_panel(panel.value.to_numpy() + 0.01), prices)
    worse = [i for i in result.ideas.values() if i.yearly_vs_all_industries <= 0.0]
    assert worse and all(i.adjusted_p <= lab.ALPHA for i in result.ideas.values())
    assert not any(i.supported for i in worse)


def test_too_few_industries_stop_the_run(strong: tuple[IndustryPanel, pd.DataFrame]) -> None:
    value = strong[0].value.copy()
    value.loc[:"1965-01", NAMES[:25]] = np.nan
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(_panel(value.to_numpy()), strong[1])


def _workbook(path: Path, labels: tuple[str, str, str]) -> None:
    head = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    texts = [*labels, "1960M01", "1960M02"]
    shared = "".join(f"<si><t>{text}</t></si>" for text in texts)
    cells = (
        '<row r="6"><c r="C6" t="s"><v>0</v></c></row>'
        '<row r="7"><c r="E7" t="s"><v>1</v></c><c r="O7" t="s"><v>2</v></c></row>'
    )
    for row, name in ((10, 3), (11, 4)):
        cells += (
            f'<row r="{row}"><c r="A{row}" t="s"><v>{name}</v></c>'
            f'<c r="C{row}"><v>2.{row}</v></c><c r="E{row}"><v>22</v></c>'
            f'<c r="O{row}"><v>12.9</v></c></row>'
        )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("xl/sharedStrings.xml", f"<sst {head}>{shared}</sst>")
        archive.writestr(
            "xl/worksheets/sheet3.xml",
            f"<worksheet {head}><sheetData>{cells}</sheetData></worksheet>",
        )


def test_the_three_indices_are_read_from_the_banks_file(tmp_path: Path) -> None:
    path = tmp_path / "prices.xlsx"
    _workbook(path, ("Energy", "Agriculture **", "Metals  & Minerals".replace("&", "&amp;")))
    found = script.read_prices(path)
    assert list(found.columns) == list(lab.REASONS)
    assert found.loc[pd.Period("1960-02", "M")].tolist() == [2.11, 12.9, 22.0]
    assert len(found) == 2


def test_a_moved_column_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "prices.xlsx"
    _workbook(path, ("Agriculture **", "Energy", "Metals"))
    with pytest.raises(ValueError, match="column"):
        script.read_prices(path)


def test_a_changed_file_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "prices.xlsx"
    path.write_bytes(b"other")
    with pytest.raises(SystemExit, match="registered"):
        script.load(path, path, path)


def test_the_batch_runs_once(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["a.zip", "b.zip", "c.xlsx", str(tmp_path)])
