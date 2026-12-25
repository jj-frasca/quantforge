"""The employment batch uses only published months and decides by its fixed rule."""

import gzip
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scripts import labour_batch as script
from scripts import labour_table

from app.research.lab import labour_batch as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1990-01", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]


def _frame(values: Any) -> pd.DataFrame:
    return pd.DataFrame(np.broadcast_to(values, (len(MONTHS), 49)), MONTHS, NAMES).astype(float)


def _table() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(6)
    return {
        name: _frame(rng.uniform(90.0, 110.0, (len(MONTHS), 49)))
        for name in ("jobs", "hours", "wages")
    }


def _world(edge: float) -> tuple[IndustryPanel, dict[str, pd.DataFrame]]:
    """Industries that hired least earn `edge` more a month."""
    table = _table()
    score = lab.scores(table)["slow_hiring"]
    high = (score.rank(axis=1, ascending=False) <= 10).shift(1, fill_value=False)
    noise = np.random.default_rng(7).normal(0.0, 0.02, (len(MONTHS), 49))
    value = _frame(0.01 + noise + edge * high.to_numpy(dtype=float))
    market = pd.Series(0.01 + edge * 10.0 / 49.0, MONTHS)
    return IndustryPanel(value, value, _frame(1.0), _frame(1.0), market), table


def test_scores_wait_until_the_month_is_published() -> None:
    table = {name: _frame(100.0) for name in ("jobs", "hours", "wages")}
    for frame in table.values():
        frame.iloc[20, 4] = 110.0
    scores = lab.scores(table)
    assert set(scores) == set(lab.REASONS)
    assert scores["slow_hiring"].iloc[22, 4] == 0.0
    assert scores["slow_hiring"].iloc[23, 4] == pytest.approx(-0.1)
    assert scores["longer_hours"].iloc[23, 4] == pytest.approx(0.1)
    assert scores["slow_wages"].iloc[23, 4] == pytest.approx(-0.1)
    assert scores["slow_hiring"].iloc[:15].isna().all().all()
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores({name: frame.drop(MONTHS[5]) for name, frame in table.items()})


def test_a_real_effect_is_found_and_the_others_are_not() -> None:
    result = lab.run_once(*_world(0.01))
    assert (result.start, result.end) == ("1991-05", "2026-10")
    assert result.ideas["slow_hiring"].supported
    assert not result.ideas["longer_hours"].supported
    assert not result.ideas["slow_wages"].supported
    for idea in result.ideas.values():
        assert idea.adjusted_p >= idea.p_vs_market
        assert 0.0 < idea.yearly_turnover <= 12.0


def test_an_effect_in_one_half_only_is_not_supported() -> None:
    industries, table = _world(0.04)
    industries.value.loc[lab.MIDDLE + 1 :] = 0.017
    idea = lab.run_once(industries, table).ideas["slow_hiring"]
    assert idea.adjusted_p <= lab.ALPHA and idea.second_half_vs_market < 0.0
    assert not idea.supported


def test_a_missing_return_of_a_held_industry_is_refused() -> None:
    industries, table = _world(0.0)
    industries.value.loc["2010-01"] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.run_once(industries, table)


def test_unusable_tables_are_refused() -> None:
    industries, table = _world(0.0)
    unknown = {name: frame.rename(columns={"i00": "x"}) for name, frame in table.items()}
    with pytest.raises(ValueError, match="unknown industry"):
        lab.run_once(industries, unknown)
    few = {name: frame.iloc[:, :29] for name, frame in table.items()}
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(industries, few)


def test_the_table_reads_the_official_file(tmp_path: Path) -> None:
    def line(series: str, year: int, period: str, value: str) -> str:
        return f"{series}    \t{year}\t{period}\t   {value}\t\n"

    data, out = tmp_path / "ce.data", tmp_path / "out.csv.gz"
    data.write_text(
        "series_id\tyear\tperiod\tvalue\tfootnote_codes\n"
        + line("CEU3231100001", 1989, "M12", "1.0")
        + line("CEU3231100001", 1990, "M01", "50.5")
        + line("CEU3231100007", 1990, "M01", "40.1")
        + line("CEU3231100008", 1990, "M01", "-")
        + line("CEU3231100001", 1990, "M13", "9.0")
        + line("CEU3232910001", 1990, "M02", "7.0")
        + line("CEU3232910008", 1990, "M02", "11.0")
        + line("CES3231100001", 1990, "M01", "60.0")
        + line("CEU0000000001", 1990, "M01", "99.0")
    )
    labour_table.main([str(data), str(out)])
    assert gzip.decompress(out.read_bytes()).decode().splitlines() == [
        "month,industry,jobs,hours,wages",
        "1990-01,Food,50.5,40.1,",
        "1990-02,Beer,7.0,,11.0",
        "1990-02,Soda,7.0,,11.0",
    ]


def test_the_script_runs_once_on_registered_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.01))
    args = ["i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"slow_hiring"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)


def test_the_committed_table_covers_every_month() -> None:
    for score in lab.scores(script.table()).values():
        assert score.loc[lab.START - 1 : lab.END - 1].notna().sum(axis=1).min() >= 30
