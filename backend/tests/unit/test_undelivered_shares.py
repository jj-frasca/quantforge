"""The undelivered shares idea uses only published figures and decides by a fixed rule (ADR-572)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import undelivered_shares as script

from app.research.lab import undelivered_shares as lab
from app.research.lab.industry_batch import IndustryPanel

IDEA = "few_undelivered"
MONTHS = pd.period_range("2011-07", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]


def _world(edge: float) -> script.Data:
    """`i00` has the fewest undelivered shares. The first ten earn `edge` more every month."""
    rng = np.random.default_rng(5)
    shared = rng.normal(0.01, 0.04, len(MONTHS))
    value = pd.DataFrame(shared[:, None] + rng.normal(0.0, 0.01, (len(MONTHS), 49)), MONTHS, NAMES)
    value.iloc[:, :10] += edge
    ones = pd.DataFrame(1.0, MONTHS, NAMES)
    panel = IndustryPanel(value, value, ones, ones, pd.Series(shared, MONTHS))
    undelivered = pd.DataFrame(
        np.arange(1.0, 50.0) + rng.normal(0.0, 0.1, (len(MONTHS), 49)), MONTHS, NAMES
    )
    return panel, pd.Series(0.002, MONTHS), undelivered, ones * 20


def test_the_score_is_a_yearly_average_known_a_month_late() -> None:
    undelivered = pd.DataFrame({"a": np.arange(len(MONTHS), dtype=float)}, MONTHS)
    companies = pd.DataFrame({"a": 5.0}, MONTHS)
    found = lab.scores(undelivered, companies, MONTHS[12:14])
    assert found["a"].to_list() == [-5.5, -6.5]


def test_an_industry_with_too_few_companies_has_no_score() -> None:
    _, _, undelivered, companies = _world(0.0)
    companies.iloc[20, 3] = 4
    found = lab.scores(undelivered, companies, MONTHS[20:23])
    assert found["i03"].isna().to_list() == [False, True, False]


@settings(max_examples=25, deadline=None)
@given(st.integers(0, len(MONTHS) - 1), st.integers(0, 48))
def test_figures_count_only_from_the_next_month(row: int, column: int) -> None:
    _, _, undelivered, companies = _world(0.0)
    chosen = MONTHS[12:]
    before = lab.scores(undelivered, companies, chosen)
    undelivered.iloc[row, column] += 50.0
    after = lab.scores(undelivered, companies, chosen)
    changed = chosen[(before != after).any(axis=1)]
    expected = [month for month in chosen if MONTHS[row] < month <= MONTHS[row] + 12]
    assert list(changed) == expected


def test_a_real_effect_is_found_and_none_is_not() -> None:
    found = lab.look(*_world(0.01))
    assert (found.look.start, found.look.end) == ("2012-08", "2026-10")
    result = found.ideas[IDEA]
    assert result.supported and result.industries == 49
    assert result.yearly_vs_peers == pytest.approx(0.12 * 39 / 49, abs=0.03)
    assert not lab.look(*_world(0.0)).ideas[IDEA].supported


def test_peers_that_all_beat_the_market_do_not_support_the_idea() -> None:
    panel, bills, undelivered, companies = _world(-0.002)
    panel.value.loc[:, :] += 0.01
    found = lab.look(panel, bills, undelivered, companies)
    assert found.look.ideas[IDEA].supported
    assert found.ideas[IDEA].yearly_vs_peers < 0.0
    assert not found.ideas[IDEA].supported


def test_unusable_data_is_refused() -> None:
    panel, bills, undelivered, companies = _world(0.0)
    with pytest.raises(ValueError, match="twelve months"):
        lab.look(panel, bills, undelivered.iloc[1:], companies)
    with pytest.raises(ValueError, match="twelve months"):
        lab.look(panel, bills, undelivered.drop(index=MONTHS[50]), companies)
    with pytest.raises(ValueError, match="same industries"):
        lab.look(panel, bills, undelivered.iloc[:, 1:], companies.iloc[:, 1:])
    panel.value.iloc[-1] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.look(panel, bills, undelivered, companies)


def test_the_stored_tables_are_whole() -> None:
    undelivered, companies = script.tables()
    for table in (undelivered, companies):
        assert table.shape == (185, 49)
        assert (str(table.index[0]), str(table.index[-1])) == ("2011-07", "2026-11")
        assert table.notna().all().all()
    assert undelivered.to_numpy().min() >= 0.0
    assert undelivered.to_numpy().max() <= 0.005
    assert companies.to_numpy().min() >= 1


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.0))
    script.main(["check", "i.zip", "f.zip"])
    assert "171 months, 10 of at least 49 held" in capsys.readouterr().out
    args = ["run", "i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert f'"{IDEA}"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:3])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
