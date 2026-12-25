"""The producer-price batch uses only published months and decides by its fixed rule."""

import gzip
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scripts import producer_price_batch as script
from scripts import producer_price_table

from app.research.lab import producer_prices as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1958-01", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]
GOODS = NAMES[:26]


def _frame(values: Any, names: list[str] = NAMES) -> pd.DataFrame:
    shape = (len(MONTHS), len(names))
    return pd.DataFrame(np.broadcast_to(values, shape), MONTHS, names).astype(float)


def _table() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(6)
    return {
        name: _frame(rng.uniform(90.0, 110.0, (len(MONTHS), 26)), GOODS)
        for name in ("output", "input")
    }


def _world(edge: float) -> tuple[IndustryPanel, dict[str, pd.DataFrame]]:
    """Goods makers whose prices rose most earn `edge` more a month."""
    table = _table()
    score = lab.scores(table)["rising_prices"].reindex(columns=NAMES)
    high = (score.rank(axis=1, ascending=False) <= 10).shift(1, fill_value=False)
    noise = np.random.default_rng(7).normal(0.0, 0.02, (len(MONTHS), 49))
    value = _frame(0.01 + noise + edge * high.to_numpy(dtype=float))
    market = pd.Series(0.01, MONTHS)
    return IndustryPanel(value, value, _frame(1.0), _frame(1.0), market), table


def test_scores_wait_until_the_month_is_published() -> None:
    table = {name: _frame(100.0, GOODS) for name in ("output", "input")}
    table["output"].iloc[70, 4] = 110.0
    table["input"].iloc[70, 5] = 110.0
    scores = lab.scores(table)
    assert set(scores) == set(lab.REASONS)
    assert (scores["rising_prices"].iloc[71] == 0.0).all()
    assert scores["rising_prices"].iloc[72, 4] == pytest.approx(0.1)
    assert scores["wider_margins"].iloc[72, 4] == pytest.approx(0.1)
    assert scores["wider_margins"].iloc[72, 5] == pytest.approx(-0.1)
    assert scores["long_slump"].iloc[72, 4] == pytest.approx(-0.1)
    assert scores["rising_prices"].iloc[:14].isna().all().all()
    assert scores["long_slump"].iloc[:62].isna().all().all()
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores({name: frame.drop(MONTHS[5]) for name, frame in table.items()})


def test_a_real_effect_is_found_and_is_measured_against_its_peers() -> None:
    result = lab.run_once(*_world(0.01))
    assert (result.start, result.end) == ("1964-01", "2026-10")
    found = result.ideas["rising_prices"]
    assert found.supported
    costs = 2.0 * found.yearly_turnover * 0.001
    expected = 0.12 * 16 / 26 - costs
    assert found.yearly_vs_goods_industries == pytest.approx(expected, abs=0.01)
    assert result.goods_industries_vs_market == pytest.approx(0.12 * 10 / 26, abs=0.015)
    for idea in result.ideas.values():
        assert idea.adjusted_p >= idea.p_vs_market
        assert 0.0 < idea.yearly_turnover <= 12.0


def test_goods_makers_that_all_beat_the_market_do_not_support_an_idea() -> None:
    industries, table = _world(0.0)
    industries.value.loc[:, GOODS] += 0.01
    result = lab.run_once(industries, table)
    worse = [i for i in result.ideas.values() if i.yearly_vs_goods_industries <= 0.0]
    assert worse and all(i.adjusted_p <= lab.ALPHA for i in result.ideas.values())
    assert not any(i.supported for i in worse)


def test_an_effect_in_one_half_only_is_not_supported() -> None:
    industries, table = _world(0.04)
    industries.value.loc[lab.MIDDLE + 1 :] = 0.009
    idea = lab.run_once(industries, table).ideas["rising_prices"]
    assert idea.adjusted_p <= lab.ALPHA and idea.second_half_vs_market < 0.0
    assert not idea.supported


def test_no_effect_is_not_supported() -> None:
    assert not any(i.supported for i in lab.run_once(*_world(0.0)).ideas.values())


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
    industries.firms.loc["2000-01":, GOODS[:7]] = 0.0
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(industries, table)


def test_the_table_reads_the_official_files(tmp_path: Path) -> None:
    def line(series: str, year: int, period: str, value: str) -> str:
        return f"{series}    \t{year}\t{period}\t   {value}\t\n"

    first, second, out = tmp_path / "a", tmp_path / "b", tmp_path / "out.csv.gz"
    first.write_text(
        "series_id\tyear\tperiod\tvalue\tfootnote_codes\n"
        + line("WPU01", 1957, "M12", "1.0")
        + line("WPU01", 1958, "M01", "50.5")
        + line("WPU01", 1958, "M13", "9.0")
        + line("WPS01", 1958, "M01", "60.0")
        + line("WPU0652", 1958, "M01", "-")
    )
    second.write_text(line("WPU02", 1958, "M01", "30.1") + line("WPU051", 1958, "M02", "7.0"))
    producer_price_table.main([str(out), str(first), str(second)])
    assert gzip.decompress(out.read_bytes()).decode().splitlines() == [
        "month,industry,output,input",
        "1958-01,Agric,50.5,",
        "1958-01,Food,30.1,50.5",
        "1958-01,Smoke,,50.5",
        "1958-02,Coal,7.0,",
        "1958-02,Util,,7.0",
    ]


def test_the_script_runs_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.01))
    args = ["i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"rising_prices"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)


def test_the_committed_table_covers_every_month() -> None:
    for score in lab.scores(script.table()).values():
        ready = score.loc[lab.START - 1 : lab.END - 1].notna().sum(axis=1)
        assert ready.min() >= lab.MIN_INDUSTRIES
