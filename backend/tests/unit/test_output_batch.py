"""The output batch uses only published figures and decides by its fixed rule."""

import gzip
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import output_batch as script

from app.research.lab import output_batch as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1972-01", "2026-10", freq="M")
PAIRED = list(script.PAIRS)
NAMES = [*PAIRED, *(f"X{n}" for n in range(18))]


def _panel(value: np.ndarray, market: float = 0.01) -> IndustryPanel:
    frame = pd.DataFrame(value, MONTHS, NAMES)
    firms, size = (pd.DataFrame(1.0, MONTHS, NAMES) for _ in range(2))
    return IndustryPanel(frame, frame, firms, size, pd.Series(market, MONTHS))


def _series(seed: int) -> pd.DataFrame:
    steps = np.random.default_rng(seed).normal(0.0, 0.01, (len(MONTHS), len(PAIRED)))
    return pd.DataFrame(100.0 * np.exp(steps.cumsum(axis=0)), MONTHS, PAIRED)


def _world(edge: float) -> tuple[IndustryPanel, pd.DataFrame, pd.DataFrame]:
    """The ten industries whose output grew most earn `edge` more a month."""
    output = _series(3)
    value = 0.01 + np.random.default_rng(5).normal(0.0, 0.02, (len(MONTHS), len(NAMES)))
    level = output.to_numpy()
    for month in range(14, len(MONTHS)):
        growth = level[month - 2] / level[month - 14]
        value[month, np.argsort(-growth, kind="stable")[:10]] += edge
    return _panel(value), output, _series(4)


@pytest.fixture(scope="module")
def strong() -> tuple[IndustryPanel, pd.DataFrame, pd.DataFrame]:
    return _world(0.01)


def test_the_scores_are_the_registered_ones() -> None:
    panel, output, use = _world(0.0)
    when = pd.Period("1990-06", "M")
    found = lab.scores(panel, output, use)
    assert set(found) == set(lab.REASONS) == set(lab.STARTS)
    growth = output.loc[when - 1] / output.loc[when - 13] - 1.0
    assert found["output_growth"].loc[when, "Steel"] == pytest.approx(growth["Steel"])
    shares = (1.0 + panel.value.loc[when - 11 : when, PAIRED]).prod()
    gap = growth.rank()["Steel"] - shares.rank()["Steel"]
    assert found["quiet_growth"].loc[when, "Steel"] == pytest.approx(gap)
    average = use.loc[when - 60 : when - 1, "Steel"].mean()
    idle = -use.loc[when - 1, "Steel"] / average
    assert found["idle_plant"].loc[when, "Steel"] == pytest.approx(idle)
    assert found["idle_plant"].loc[when, NAMES[len(PAIRED) :]].isna().all()


def test_the_newest_figures_and_later_ones_are_not_used() -> None:
    panel, output, use = _world(0.0)
    when = pd.Period("1995-03", "M")
    changed = []
    for frame in (output, use):
        later = frame.copy()
        later.loc[when:] *= np.linspace(0.5, 2.0, len(PAIRED))
        changed.append(later)
    before, after = lab.scores(panel, output, use), lab.scores(panel, *changed)
    for idea in lab.REASONS:
        pd.testing.assert_frame_equal(before[idea].loc[:when], after[idea].loc[:when])
        assert not before[idea].loc[when + 1].equals(after[idea].loc[when + 1])


def test_missing_months_and_impossible_figures_are_refused() -> None:
    panel, output, use = _world(0.0)
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores(panel, output.drop(index=pd.Period("1980-01", "M")), use)
    use.iloc[50, 1] = 0.0
    with pytest.raises(ValueError, match="above zero"):
        lab.scores(panel, output, use)


def test_a_series_may_end_a_month_early() -> None:
    panel, output, use = _world(0.0)
    output.iloc[-1, 0] = np.nan
    found = lab.scores(panel, output, use)["output_growth"]
    assert found.iloc[-1].notna().sum() == len(PAIRED)


def test_both_tables_must_cover_the_same_industries() -> None:
    panel, output, use = _world(0.0)
    with pytest.raises(ValueError, match="same industries"):
        lab.run_once(panel, output, use[PAIRED[1:]])


def test_a_real_effect_is_found(
    strong: tuple[IndustryPanel, pd.DataFrame, pd.DataFrame],
) -> None:
    result = lab.run_once(*strong)
    assert result.end == "2026-10"
    found = result.ideas["output_growth"]
    assert (found.start, result.ideas["idle_plant"].start) == ("1974-01", "1977-02")
    assert found.supported and found.yearly_vs_all_industries > 0.05


def test_the_group_is_the_paired_industries_only(
    strong: tuple[IndustryPanel, pd.DataFrame, pd.DataFrame],
) -> None:
    value = strong[0].value.copy()
    value[NAMES[len(PAIRED) :]] = 0.5
    changed = lab.run_once(_panel(value.to_numpy()), *strong[1:])
    assert changed == lab.run_once(*strong)


def test_too_few_industries_stop_the_run(
    strong: tuple[IndustryPanel, pd.DataFrame, pd.DataFrame],
) -> None:
    value = strong[0].value.copy()
    value.loc[:"1975-01", NAMES[:7]] = np.nan
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(_panel(value.to_numpy()), *strong[1:])


def test_the_saved_figures_are_the_registered_ones() -> None:
    output, use = script.figures()
    assert len(PAIRED) == 31
    for frame in (output, use):
        assert list(frame.columns) == PAIRED
        assert frame.loc["1972-01":"2026-09"].notna().all().all()
        assert (np.diff(frame.index.asi8) == 1).all()


def test_a_figure_given_twice_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "x.txt.gz"
    path.write_bytes(gzip.compress(b'"G311"  1972  1.0 2.0\n"G311"  1972  1.0\n'))
    with pytest.raises(ValueError, match="two figures"):
        script.read_series(path)


def test_the_batch_runs_once(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["a.zip", "b.zip", str(tmp_path)])
