"""The pre-registered industry batch cannot see later data, or open its holdout twice (ADR-499)."""

import hashlib
import zipfile
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts import industry_batch as script

from app.research.lab import industry_batch as batch
from app.research.lab.industry_batch import (
    REASONS,
    SETTINGS,
    IndustryPanel,
    Setting,
    build_panel,
    confirm,
    holm,
    momentum,
    net_returns,
    one_sided_p,
    parse_sections,
    screen,
    select_survivors,
    target_weights,
)

NAMES = [f"I{i:02d}" for i in range(25)]


def _panel(start: str = "1926-07", end: str = "2004-12", seed: int = 1) -> IndustryPanel:
    index = pd.period_range(start, end, freq="M")
    rng = np.random.default_rng(seed)
    market = pd.Series(rng.normal(0.008, 0.045, len(index)), index=index)
    shape = (len(index), len(NAMES))

    def frame(values: np.ndarray) -> pd.DataFrame:
        return pd.DataFrame(values, index=index, columns=NAMES)

    value = market.to_numpy()[:, None] + rng.normal(0.0, 0.03, shape)
    firms = 50 + np.cumsum(rng.integers(-1, 2, shape), axis=0).clip(-40, 400)
    return IndustryPanel(
        value=frame(value),
        equal=frame(value + rng.normal(0.0, 0.01, shape)),
        firms=frame(firms.astype(float)),
        size=frame(np.exp(np.cumsum(rng.normal(0.005, 0.03, shape), axis=0))),
        market=market,
    )


def _after(frame: Any, cut: pd.Period, other: Any) -> Any:
    """`frame` up to `cut`, then `other`."""
    return pd.concat([frame.loc[:cut], other.loc[cut + 1 :]])


@pytest.fixture(scope="module")
def panel() -> IndustryPanel:
    return _panel()


def test_every_setting_is_named_once_and_every_family_has_a_reason() -> None:
    names = [setting.name for setting in SETTINGS]
    assert len(names) == len(set(names))
    assert {setting.family for setting in SETTINGS} == set(REASONS)


@pytest.mark.parametrize("setting", SETTINGS, ids=lambda s: s.name)
def test_a_score_never_uses_a_later_month(setting: Setting, panel: IndustryPanel) -> None:
    cut = pd.Period("1960-06", "M")
    changed = IndustryPanel(
        **{name: _after(frame, cut, frame * 0.5 + 0.01) for name, frame in vars(panel).items()}
    )
    before = setting.scores(panel).loc[:cut]
    pd.testing.assert_frame_equal(before, setting.scores(changed).loc[:cut])
    pd.testing.assert_frame_equal(before, setting.scores(panel.until(cut)), rtol=1e-9)


@pytest.mark.parametrize("setting", SETTINGS, ids=lambda s: s.name)
def test_every_setting_ranks_industries_before_the_screen_starts(
    setting: Setting, panel: IndustryPanel
) -> None:
    scores = setting.scores(panel).loc[batch.SCREEN_START :]
    assert scores.shape[1] == len(NAMES)
    assert np.isfinite(scores.iloc[-240:].to_numpy()).any()


def test_known_scores() -> None:
    small = _panel(end="1946-12")
    value = small.value.to_numpy()
    total = np.log1p(value)
    assert momentum(small, 12).iloc[-1, 0] == pytest.approx(total[-12:, 0].sum())
    assert momentum(small, 12, 1).iloc[-1, 0] == pytest.approx(total[-12:-1, 0].sum())
    assert batch.long_reversal(small, 36).iloc[-1, 0] == pytest.approx(-total[-36:-12, 0].sum())
    market = small.market.to_numpy()[-36:]
    slope, intercept = np.polyfit(market, value[-36:, 0], 1)
    assert batch.low_beta(small, 36).iloc[-1, 0] == pytest.approx(-slope)
    residual = value[-36:, 0] - intercept - slope * market
    assert batch.low_own_risk(small, 36).iloc[-1, 0] == pytest.approx(-residual.std())
    assert batch.residual_momentum(small, 36).iloc[-1, 0] == pytest.approx(
        residual[-12:].mean() / residual.std()
    )
    assert batch.same_month(small, 5).iloc[-1, 0] == pytest.approx(
        np.mean([value[-12 * year, 0] for year in range(1, 6)])
    )
    cap = np.log(small.firms.to_numpy() * small.size.to_numpy())
    assert batch.low_issuance(small, 12).iloc[-1, 0] == pytest.approx(
        total[-13:-1, 0].sum() - (cap[-1, 0] - cap[-13, 0])
    )


def test_weights_hold_the_ten_best_or_everything(panel: IndustryPanel) -> None:
    scores = momentum(panel, 12)
    weights = target_weights(panel, scores)
    assert (weights[5] == 1.0 / len(NAMES)).all()
    assert np.count_nonzero(weights[-1]) == batch.HOLD
    assert scores.iloc[-1][weights[-1] > 0].min() >= scores.iloc[-1][weights[-1] == 0].max()
    np.testing.assert_allclose(weights.sum(axis=1), 1.0)


def test_an_industry_without_companies_is_not_held(panel: IndustryPanel) -> None:
    empty = replace(panel, firms=panel.firms.assign(I00=0.0))
    assert target_weights(empty, None)[:, 0].max() == 0.0


def test_costs_follow_the_amount_traded_after_prices_move() -> None:
    index = pd.period_range("2000-01", periods=3, freq="M")
    frame = pd.DataFrame({"A": [0.0, 0.10, 0.0], "B": [0.0, -0.10, 0.02]}, index=index)
    small = IndustryPanel(frame, frame, frame + 1.0, frame + 1.0, frame["A"])
    net = net_returns(small, np.full((3, 2), 0.5), cost_rate=0.01)
    assert np.isnan(net.iloc[0])
    assert net.iloc[1] == pytest.approx(-0.01)
    # 0.55 and 0.45 go back to 0.5 each: 0.10 is traded.
    assert net.iloc[2] == pytest.approx(0.01 - 0.01 * 0.10)


def test_p_values_are_fair_when_there_is_no_effect() -> None:
    rng = np.random.default_rng(7)
    p = [one_sided_p(pd.Series(rng.standard_normal(322))) for _ in range(2_000)]
    assert np.mean(np.array(p) <= 0.05) == pytest.approx(0.05, abs=0.015)
    assert one_sided_p(pd.Series(rng.standard_normal(322) + 1.0)) < 0.001


@given(st.lists(st.floats(0.0, 1.0), min_size=1, max_size=6))
def test_holm_never_lowers_a_p_value_and_keeps_the_order(p_values: list[float]) -> None:
    adjusted = holm(p_values)
    assert all(p <= a <= 1.0 for p, a in zip(p_values, adjusted, strict=True))
    order = np.argsort(p_values, kind="stable")
    assert list(np.array(adjusted)[order]) == sorted(adjusted)


def test_holm_matches_a_worked_example() -> None:
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def _result(name: str, family: str, p: float) -> batch.SettingResult:
    return batch.SettingResult(
        name=name,
        family=family,
        yearly_return=0.1,
        yearly_active_vs_market=0.01,
        yearly_active_vs_equal=0.01,
        active_ratio_vs_market=0.5,
        p_vs_market=p,
        p_vs_equal=p,
        p=p,
    )


def test_one_setting_per_family_and_at_most_five_go_through() -> None:
    results = [_result("a1", "a", 0.009), _result("a2", "a", 0.001), _result("b", "b", 0.02)]
    assert select_survivors(results) == ["a2"]
    many = [_result(str(i), str(i), 0.001 * (i + 1)) for i in range(8)]
    assert select_survivors(many) == ["0", "1", "2", "3", "4"]


def _with_trend(panel: IndustryPanel) -> IndustryPanel:
    """The first ten industries always earn more, which every trend rule should find."""
    boost = np.where(np.arange(len(NAMES)) < 10, 0.015, 0.0)
    return replace(panel, value=panel.value + boost)


def test_the_screen_ignores_everything_after_1999(panel: IndustryPanel) -> None:
    few = [s for s in SETTINGS if s.family in ("momentum", "low_beta")]
    changed = replace(panel, value=_after(panel.value, batch.SCREEN_END, panel.value * 0 + 0.5))
    first = screen(panel, few)
    assert first == screen(changed, few)
    assert (first.start, first.end) == ("1931-07", "1999-12")
    assert first.survivors == []


def test_a_real_effect_is_screened_in_and_confirmed(panel: IndustryPanel) -> None:
    few = [s for s in SETTINGS if s.family in ("momentum", "low_beta", "low_volatility")]
    strong = _with_trend(panel)
    screened = screen(strong, few)
    assert len(screened.survivors) == 1
    assert screened.survivors[0].startswith("momentum")
    result = confirm(strong, strong.market, screened, few)
    assert (result.start, result.end) == ("2000-01", "2004-12")
    assert result.leads == screened.survivors
    faded = screened.model_copy(update={"overfitting_probability": 0.5})
    assert confirm(strong, strong.market, faded, few).leads == []


def test_nothing_is_confirmed_without_a_survivor(panel: IndustryPanel) -> None:
    few = [s for s in SETTINGS if s.family == "momentum"]
    empty = screen(panel, few).model_copy(update={"survivors": []})
    with pytest.raises(ValueError, match="holdout stays closed"):
        confirm(panel, panel.market, empty, few)


def test_a_missing_benchmark_month_is_refused(panel: IndustryPanel) -> None:
    few = [s for s in SETTINGS if s.family == "momentum"]
    screened = screen(_with_trend(panel), few)
    with pytest.raises(ValueError, match="missing months"):
        confirm(_with_trend(panel), panel.market.iloc[:-1], screened, few)


def _section(title: str, frame: pd.DataFrame, scale: float = 100.0) -> str:
    lines = [f"  {title}", "," + ",".join(f"{c} " for c in frame.columns)]
    for month, row in frame.iterrows():
        cells = [f"{x * scale:.4f}" if np.isfinite(x) else " -99.99" for x in row]
        lines.append(f"{str(month).replace('-', '')}," + ",".join(cells))
    return "\n".join(lines) + "\n\n"


def _texts(panel: IndustryPanel) -> tuple[str, str]:
    industries = (
        "Notes, with a comma.\n\n"
        + _section("Average Value Weighted Returns -- Monthly", panel.value)
        + _section("Average Equal Weighted Returns -- Monthly", panel.equal)
        + "  Average Value Weighted Returns -- Annual\n,A,B\n1927, 1.0, 2.0\n\n"
        + _section("Number of Firms in Portfolios", panel.firms, 1.0)
        + _section("Average Firm Size", panel.size, 1.0)
        + "Copyright\n"
    )
    factors = pd.DataFrame({"Mkt-RF": panel.market - 0.002, "RF": 0.002})
    return industries, "Factor notes\n\n" + _section("", factors) + "Copyright\n"


def test_the_library_file_is_read_by_title_with_gaps() -> None:
    small = _panel(end="1930-12")
    small = replace(
        small, value=_after(small.value * np.nan, pd.Period("1926-12", "M"), small.value)
    )
    loaded = build_panel(*_texts(small))
    np.testing.assert_allclose(loaded.value, small.value, atol=1e-6)
    np.testing.assert_allclose(loaded.market, small.market, atol=2e-6)
    assert loaded.value.iloc[0].isna().all()


def test_damaged_library_files_are_refused() -> None:
    small = _panel(end="1930-12")
    industries, factors = _texts(small)
    with pytest.raises(ValueError, match="matching header"):
        parse_sections("T\n,A,B\n192607, 1.0\n")
    with pytest.raises(ValueError, match="repeats"):
        parse_sections("T\n,A\n192607, 1\nT\n,A\n192607, 1\n")
    lines = industries.splitlines()
    gap = "\n".join(line for line in lines if not line.startswith("192801"))
    with pytest.raises(ValueError, match="same months"):
        build_panel(gap, factors)
    short = "\n".join(line for line in factors.splitlines() if not line.startswith("192801"))
    with pytest.raises(ValueError, match="consecutive"):
        build_panel(gap, short)
    renamed = industries.replace("I00", "ZZZ", 1)
    with pytest.raises(ValueError, match="same industries"):
        build_panel(renamed, factors)


def _zip(path: Path, text: str) -> str:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("data.csv", text)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_each_stage_runs_once_and_in_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, panel: IndustryPanel
) -> None:
    strong = _with_trend(panel)
    industries, factors = _texts(strong)
    paths = [tmp_path / "i.zip", tmp_path / "f.zip"]
    args = [str(paths[0]), str(paths[1]), str(tmp_path / "out")]
    monkeypatch.setattr(script, "INDUSTRY_SHA256", _zip(paths[0], industries))
    monkeypatch.setattr(script, "FACTOR_SHA256", _zip(paths[1], factors))
    daily = pd.date_range("1999-12-01", "2004-12-31", freq="B", tz="America/New_York")
    closes = pd.Series(np.linspace(100.0, 120.0, len(daily)), index=daily)
    monkeypatch.setattr(script, "fetch_total_return_closes", lambda: closes)
    with pytest.raises(SystemExit, match="screen first"):
        script.main(["confirm", *args])
    script.main(["screen", *args])
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["screen", *args])
    script.main(["confirm", *args])
    assert (tmp_path / "out" / "sp500-total-return-monthly.csv").exists()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["confirm", *args])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    _zip(tmp_path / "i.zip", "x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.main(["screen", str(tmp_path / "i.zip"), str(tmp_path / "i.zip"), str(tmp_path)])


def test_month_returns_use_month_end_closes() -> None:
    index = pd.to_datetime(["2000-01-03", "2000-01-31", "2000-02-01", "2000-02-29"])
    returns = script.month_returns(pd.Series([1.0, 100.0, 5.0, 110.0], index=index))
    assert returns.iloc[-1] == pytest.approx(0.10)
