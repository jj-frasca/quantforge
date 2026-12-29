"""The inflation idea uses only published figures and decides by a fixed rule."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import inflation_risk as script

from app.research.lab import inflation_risk as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1926-07", "2026-10", freq="M")
FIGURES = pd.period_range("1913-01", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]
LEANING = np.linspace(-4.0, 4.0, 49)


def _prices() -> pd.Series:
    rng = np.random.default_rng(9)
    return pd.Series(10.0 * np.exp(rng.normal(0.003, 0.004, len(FIGURES)).cumsum()), FIGURES)


def _world(edge: float) -> script.Data:
    """`i00` falls most when inflation rises. The first ten earn `edge` more every month."""
    prices = _prices()
    shock = lab.shocks(prices).reindex(MONTHS)
    rng = np.random.default_rng(10)
    shared = rng.normal(0.01, 0.04, len(MONTHS))
    noise = rng.normal(0.0, 0.01, (len(MONTHS), 49))
    value = pd.DataFrame(shared[:, None] + np.outer(shock, LEANING) + noise, MONTHS, NAMES)
    value.iloc[:, :10] += edge
    ones = pd.DataFrame(1.0, MONTHS, NAMES)
    panel = IndustryPanel(value, value, ones, ones, pd.Series(shared, MONTHS))
    return panel, pd.Series(0.002, MONTHS), prices


def test_a_shock_is_the_change_in_yearly_inflation() -> None:
    prices = pd.Series(100.0, pd.period_range("2024-01", periods=30, freq="M"))
    prices.iloc[20:] = 110.0
    found = lab.shocks(prices)
    assert str(found.index[0]) == "2025-02"
    assert found.iloc[7] == pytest.approx(np.log(1.1)) and found.drop("2025-09").abs().max() == 0.0
    prices.iloc[21] = np.nan
    assert "2025-10" not in lab.shocks(prices).index.astype(str)


def test_loadings_match_a_direct_regression() -> None:
    panel, bills, prices = _world(0.0)
    chosen = pd.PeriodIndex(["1931-08", "2000-03"], freq="M")
    shock = lab.shocks(prices)
    found = lab.loadings(panel.value, bills, shock, chosen)
    for month in chosen:
        window = pd.period_range(month - 61, month - 2, freq="M")
        excess = panel.value["i07"].loc[window] - bills.loc[window]
        slope = np.polyfit(shock.loc[window], excess, 1)[0]
        assert found.loc[month, "i07"] == pytest.approx(slope)


@settings(max_examples=30, deadline=None)
@given(st.integers(61, len(MONTHS) - 3), st.booleans())
def test_figures_count_only_two_months_later(row: int, is_price: bool) -> None:
    panel, bills, prices = _world(0.0)
    month = MONTHS[row]
    chosen = pd.period_range(month, month + 2, freq="M")
    before = lab.loadings(panel.value, bills, lab.shocks(prices), chosen)
    if is_price:
        prices.loc[month] *= 1.5
    else:
        panel.value.loc[month] = 0.5
    after = lab.loadings(panel.value, bills, lab.shocks(prices), chosen)
    pd.testing.assert_frame_equal(before.iloc[:2], after.iloc[:2])
    assert not before.iloc[2].equals(after.iloc[2])


def test_a_real_effect_is_found_and_none_is_not() -> None:
    found = lab.look(*_world(0.01))
    assert (found.look.start, found.look.end) == ("1931-09", "2026-10")
    result = found.ideas["hurt_by_inflation"]
    assert result.supported and result.industries == 49
    assert result.yearly_vs_peers == pytest.approx(0.12 * 39 / 49, abs=0.02)
    assert not lab.look(*_world(0.0)).ideas["hurt_by_inflation"].supported


def test_peers_that_all_beat_the_market_do_not_support_an_idea() -> None:
    panel, bills, prices = _world(-0.002)
    panel.value.loc[:, :] += 0.01
    found = lab.look(panel, bills, prices)
    assert found.look.ideas["hurt_by_inflation"].supported
    assert found.ideas["hurt_by_inflation"].yearly_vs_peers < 0.0
    assert not found.ideas["hurt_by_inflation"].supported


def test_unusable_data_is_refused() -> None:
    panel, bills, prices = _world(0.0)
    with pytest.raises(ValueError, match="tested months"):
        lab.look(panel, bills, prices.iloc[:-10])
    with pytest.raises(ValueError, match="too few figures"):
        lab.look(panel, bills, prices.loc["1927-06":])
    panel.value.iloc[-1] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.look(panel, bills, prices)


def test_an_industry_that_loses_its_last_company_earns_nothing_for_the_month() -> None:
    panel, bills, prices = _world(0.0)
    whole = lab.look(panel, bills, prices).ideas["hurt_by_inflation"]
    month = pd.Period("1943-07", "M")
    lost = float(panel.value.loc[month, "i40"])
    panel.value.loc[month, "i40"] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.look(panel, bills, prices)
    panel.firms.loc[month, "i40"] = 0.0
    found = lab.look(panel, bills, prices).ideas["hurt_by_inflation"]
    assert found.peers_vs_market - whole.peers_vs_market == pytest.approx(
        -lost / 49.0 * 12.0 / 1142.0, abs=2e-5
    )


def test_the_stored_table_is_whole() -> None:
    prices = script.prices()
    assert prices.index.equals(FIGURES)
    assert list(prices.index[prices.isna()].astype(str)) == ["2025-10"]


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.0))
    script.main(["check", "i.zip", "f.zip"])
    assert "1142 months, 10 of at least 49 held" in capsys.readouterr().out
    args = ["run", "i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"hurt_by_inflation"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:3])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
