"""The labour market idea uses only published figures and decides by a fixed rule."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import tight_labour as script

from app.research.lab import tight_labour as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("2001-01", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]
LEANING = np.linspace(-0.4, 0.4, 49)


def _changes() -> pd.Series:
    rng = np.random.default_rng(7)
    return pd.Series(rng.normal(0.0, 0.05, len(MONTHS)), MONTHS)


def _world(edge: float) -> script.Data:
    """`i00` falls most when workers are scarce. The first ten earn `edge` more every month."""
    changes = _changes()
    rng = np.random.default_rng(8)
    shared = rng.normal(0.01, 0.04, len(MONTHS))
    noise = rng.normal(0.0, 0.01, (len(MONTHS), 49))
    value = pd.DataFrame(shared[:, None] + np.outer(changes, LEANING) + noise, MONTHS, NAMES)
    value.iloc[:, :10] += edge
    ones = pd.DataFrame(1.0, MONTHS, NAMES)
    panel = IndustryPanel(value, value, ones, ones, pd.Series(shared, MONTHS))
    return panel, pd.Series(0.002, MONTHS), changes


def test_changes_are_capped_and_a_missing_month_is_bridged() -> None:
    months = pd.period_range("2025-08", periods=5, freq="M")
    table = pd.DataFrame(
        {
            "openings": [100.0, 110.0, 120.0, 121.0, 10.0],
            "unemployed": [100.0, 100.0, None, 100, 100],
        },
        months,
    )
    found = lab.tightness_changes(table)
    assert [str(month) for month in found.index] == ["2025-09", "2025-11", "2025-12"]
    assert found.to_list() == pytest.approx([np.log(1.1), np.log(1.1), -0.2])


def test_the_loading_is_the_part_the_market_does_not_explain() -> None:
    panel, bills, changes = _world(0.0)
    exact = pd.DataFrame(
        bills.to_numpy()[:, None]
        + np.outer(panel.market - bills, np.linspace(0.5, 1.5, 49))
        + np.outer(changes, LEANING),
        MONTHS,
        NAMES,
    )
    chosen = pd.PeriodIndex(["2004-02", "2020-06"], freq="M")
    found = lab.loadings(exact, panel.market, bills, changes, chosen)
    assert found.index.equals(chosen)
    assert found.to_numpy() == pytest.approx(np.vstack([LEANING, LEANING]))


@settings(max_examples=25, deadline=None)
@given(st.integers(38, len(MONTHS) - 1), st.integers(0, 48))
def test_figures_count_only_two_months_later(row: int, column: int) -> None:
    panel, bills, changes = _world(0.0)
    chosen = MONTHS[max(37, row - 1) : row + 3]
    before = lab.loadings(panel.value, panel.market, bills, changes, chosen)
    changes.iloc[row] += 0.1
    panel.value.iloc[row, column] += 0.1
    after = lab.loadings(panel.value, panel.market, bills, changes, chosen)
    same = after.index < MONTHS[row] + 2
    pd.testing.assert_frame_equal(before[same], after[same])
    if row + 2 < len(MONTHS):
        assert not before.loc[MONTHS[row] + 2].equals(after.loc[MONTHS[row] + 2])


def test_a_real_effect_is_found_and_none_is_not() -> None:
    found = lab.look(*_world(0.01))
    assert (found.look.start, found.look.end) == ("2004-03", "2026-10")
    result = found.ideas["hurt_by_scarce_workers"]
    assert result.supported and result.industries == 49
    assert result.yearly_vs_peers == pytest.approx(0.12 * 39 / 49, abs=0.03)
    assert not lab.look(*_world(0.0)).ideas["hurt_by_scarce_workers"].supported


def test_peers_that_all_beat_the_market_do_not_support_the_idea() -> None:
    panel, bills, changes = _world(-0.002)
    panel.value.loc[:, :] += 0.01
    found = lab.look(panel, bills, changes)
    assert found.look.ideas["hurt_by_scarce_workers"].supported
    assert found.ideas["hurt_by_scarce_workers"].yearly_vs_peers < 0.0
    assert not found.ideas["hurt_by_scarce_workers"].supported


def test_unusable_data_is_refused() -> None:
    panel, bills, changes = _world(0.0)
    with pytest.raises(ValueError, match="too few figures"):
        lab.look(panel, bills, changes.iloc[1:])
    with pytest.raises(ValueError, match="tested months"):
        lab.look(panel, bills, changes.iloc[:-10])
    panel.value.iloc[-1] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.look(panel, bills, changes)


def test_the_stored_table_is_whole() -> None:
    changes = script.changes()
    assert (str(changes.index[0]), str(changes.index[-1])) == ("2001-01", "2026-10")
    assert len(changes) == 309 and pd.Period("2025-10", "M") not in changes.index
    capped = changes.index[changes.abs() == lab.CAP].astype(str)
    assert list(capped) == ["2009-01", "2020-03", "2020-04", "2020-05", "2020-06"]


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.0))
    script.main(["check", "i.zip", "f.zip"])
    assert "272 months, 10 of 49 held" in capsys.readouterr().out
    args = ["run", "i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"hurt_by_scarce_workers"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:3])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
