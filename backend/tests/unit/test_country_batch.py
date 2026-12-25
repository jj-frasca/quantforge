"""The country batch uses only known years, real costs and its fixed rule."""

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scripts import country_batch as script

from app.research.lab import country_batch as lab

YEARS = range(1950, 2021)
NAMES = ["USA"] + [f"c{n:02d}" for n in range(15)]


def _frame(values: Any) -> pd.DataFrame:
    shape = (len(YEARS), len(NAMES))
    return pd.DataFrame(np.broadcast_to(values, shape), list(YEARS), NAMES).astype(float)


def _flat() -> dict[str, pd.DataFrame]:
    return {
        "total": _frame(0.08),
        "dividend": _frame(0.03),
        "dividend_yield": _frame(0.03),
        "currency": _frame(1.0),
        "loans": _frame(50.0),
        "output": _frame(100.0),
        "investment": _frame(0.2),
    }


def _world(edge: float) -> dict[str, pd.DataFrame]:
    """Countries with the highest dividends earn `edge` more a year than the rest."""
    rng = np.random.default_rng(9)
    data = _flat()
    for name in ("dividend_yield", "loans", "investment"):
        data[name] = data[name] * rng.uniform(0.5, 1.5, (len(YEARS), len(NAMES)))
    high = (data["dividend_yield"].rank(axis=1, ascending=False) <= 5).shift(1, fill_value=False)
    noise = rng.normal(0.0, 0.05, (len(YEARS), len(NAMES)))
    data["total"] = _frame(0.10 + noise + edge * high.to_numpy(dtype=float))
    data["total"]["USA"] = 0.08
    return data


def test_returns_are_in_dollars_after_tax_on_foreign_dividends() -> None:
    data = _flat()
    data["currency"].loc[1970:, "c00"] = 2.0
    data["dividend"].loc[1970, "c01"] = np.nan
    returns = lab.dollar_returns(data, 0.15)
    assert returns.loc[1970, "USA"] == pytest.approx(0.08)
    assert returns.loc[1970, "c00"] == pytest.approx((1.08 - 0.0045) / 2.0 - 1.0)
    assert returns.loc[1970, "c01"] == pytest.approx(0.0755)
    assert lab.dollar_returns(data, 0.0).loc[1971, "c00"] == pytest.approx(0.08)


def test_economic_data_waits_a_year_and_prices_do_not() -> None:
    data = _flat()
    data["dividend_yield"].loc[1970, "c00"] = 0.09
    data["loans"].loc[1970, "c01"] = 80.0
    data["investment"].loc[1970, "c02"] = 0.3
    data["total"].loc[1970, "c03"] = -0.5
    found = lab.scores(data)
    assert set(found) == set(lab.REASONS)
    assert found["high_dividends"].loc[1970, "c00"] == 0.09
    assert found["little_credit"].loc[1970, "c01"] == 0.0
    assert found["little_credit"].loc[1971, "c01"] == pytest.approx(-0.3)
    assert found["little_building"].loc[1970, "c02"] == 0.0
    assert found["little_building"].loc[1971, "c02"] == pytest.approx(-0.1)
    losers = found["old_losers"]
    assert losers.loc[1970].idxmax() == losers.loc[1974].idxmax() == "c03"
    assert losers.loc[1975, "c03"] == pytest.approx(losers.loc[1975, "c04"])
    with pytest.raises(ValueError, match="consecutive"):
        lab.scores({name: table.drop(1960) for name, table in data.items()})


def test_a_real_effect_is_found_and_luck_is_not() -> None:
    result = lab.run_once(_world(0.10))
    found = result.ideas["high_dividends"]
    assert found.supported
    assert found.yearly_vs_all_countries == pytest.approx(0.10 * 11 / 16, abs=0.02)
    assert (result.start, result.end) == (1960, 2020)
    for idea in result.ideas.values():
        assert idea.adjusted_p >= idea.p_vs_us
        assert 0.0 <= idea.share_in_us <= 0.2 and 0.0 < idea.yearly_turnover <= 1.0
    data = _world(0.0)
    data["total"] -= 0.025
    assert not any(i.supported for i in lab.run_once(data).ideas.values())


def test_foreign_shares_that_all_beat_the_us_do_not_support_every_idea() -> None:
    data = _world(0.0)
    data["total"].loc[:, NAMES[1:]] += 0.05
    ideas = lab.run_once(data).ideas.values()
    assert all(i.adjusted_p <= lab.ALPHA for i in ideas)
    worse = [i for i in ideas if i.yearly_vs_all_countries <= 0.0]
    assert worse and not any(i.supported for i in worse)


def test_an_effect_in_one_part_only_is_not_supported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(lab, "MIDDLE", 2012)
    data = _world(0.3)
    data["total"].loc[2013:, NAMES[1:]] = 0.07
    idea = lab.run_once(data).ideas["high_dividends"]
    assert idea.adjusted_p <= lab.ALPHA and idea.second_half_vs_us < 0.0
    assert not idea.supported


def test_unusable_data_is_refused() -> None:
    data = _world(0.0)
    with pytest.raises(ValueError, match="registered tables"):
        lab.run_once({name: t for name, t in data.items() if name != "loans"})
    with pytest.raises(ValueError, match="same countries"):
        lab.run_once(data | {"loans": data["loans"].drop(columns="c00")})
    with pytest.raises(ValueError, match="every test year"):
        lab.run_once({name: table.loc[:2019] for name, table in data.items()})
    few = data["dividend_yield"].copy()
    few.iloc[30, :5] = np.nan
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(data | {"dividend_yield": few})
    total = data["total"].copy()
    total.loc[2000] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.run_once(data | {"total": total})


def test_the_script_runs_once_on_the_registered_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    wrong = tmp_path / "wrong.dta"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.main([str(wrong), str(tmp_path / "out")])
    monkeypatch.setattr(script, "tables", lambda _path: _world(0.10))
    script.main([str(wrong), str(tmp_path / "out")])
    assert '"high_dividends"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main([str(wrong), str(tmp_path / "out")])


def test_countries_without_share_returns_are_left_out() -> None:
    columns = dict.fromkeys(script.COLUMNS.values(), 1.0)
    rows = pd.DataFrame(
        [
            {"year": 1960.0, "country": "USA", **columns},
            {"year": 1960.0, "country": "Canada", **columns, "eq_tr": np.nan},
        ]
    )
    found = script.arrange(rows)
    assert set(found) == set(lab.FIELDS)
    assert all(list(t.columns) == ["USA"] and list(t.index) == [1960] for t in found.values())
