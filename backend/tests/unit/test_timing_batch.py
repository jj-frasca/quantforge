"""The pre-registered timing batch cannot see later data, or open its holdout twice (ADR-500)."""

import hashlib
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scripts import timing_batch as script

from app.research.lab import timing_batch as batch
from app.research.lab.timing_batch import (
    MAX_SHARE,
    REASONS,
    RULES,
    MarketPanel,
    Rule,
    confirm,
    excess_returns,
    screen,
    select_survivors,
    sharpe_gap,
)

DAYS = 21


def _panel(start: str = "1926-07", end: str = "2004-12", *, trend: float = 0.0) -> MarketPanel:
    months = pd.period_range(start, end, freq="M")
    rng = np.random.default_rng(3)
    # With `trend`, good and bad years take turns, which every trend rule should find.
    mood = np.where((np.arange(len(months)) // 24) % 2 == 0, trend, -trend)
    daily = rng.normal(0.0004, 0.01, (len(months), DAYS)) + mood[:, None] / DAYS
    dates = [d for m in months for d in pd.bdate_range(m.start_time, periods=DAYS + 5)[:DAYS]]
    dates = [
        min(d, m.end_time.normalize()) for d, m in zip(dates, np.repeat(months, DAYS), strict=True)
    ]
    market = pd.Series((1.0 + daily).prod(axis=1) - 1.0, index=months)
    industries = market.to_numpy()[:, None] + rng.normal(0.0, 0.03, (len(months), 12))
    walk = pd.DataFrame(
        3.0 + np.cumsum(rng.normal(0.0, 0.1, (len(months), 5)), axis=0),
        index=months,
        columns=list(script.MACRO),
    )
    return MarketPanel(
        market=market,
        bills=pd.Series(0.002, index=months),
        daily=pd.Series(daily.ravel(), index=pd.DatetimeIndex(dates)),
        industries=pd.DataFrame(industries, index=months, columns=[f"I{i}" for i in range(12)]),
        macro=walk,
    )


@pytest.fixture(scope="module")
def panel() -> MarketPanel:
    return _panel()


def test_every_rule_is_named_once_and_every_family_has_a_reason() -> None:
    names = [rule.name for rule in RULES]
    assert len(names) == len(set(names))
    assert {rule.family for rule in RULES} == set(REASONS)


@pytest.mark.parametrize("rule", RULES, ids=lambda r: r.name)
def test_a_share_never_uses_a_later_month(rule: Rule, panel: MarketPanel) -> None:
    cut = pd.Period("1965-07", "M")

    def after(frame: Any, at: Any) -> Any:
        first, rest = (
            frame.loc[:at],
            frame.loc[at:].iloc[0 if isinstance(at, pd.Timestamp) else 1 :],
        )
        return pd.concat([first, rest * -0.7 + 0.01])

    changed = MarketPanel(
        market=after(panel.market, cut),
        bills=after(panel.bills, cut),
        daily=after(panel.daily, cut.end_time),
        industries=after(panel.industries, cut),
        macro=after(panel.macro, cut),
    )
    before = rule.shares(panel).loc[:cut]
    pd.testing.assert_series_equal(before, rule.shares(changed).loc[:cut])
    pd.testing.assert_series_equal(before, rule.shares(panel.until(cut)), rtol=1e-9)


@pytest.mark.parametrize("rule", RULES, ids=lambda r: r.name)
def test_shares_stay_in_bounds_and_change(rule: Rule, panel: MarketPanel) -> None:
    shares = rule.shares(panel).loc["1931-06":]
    assert shares.between(0.0, MAX_SHARE).all()
    assert shares.nunique() > 1 or rule.family == "shock_exit"


def _series(values: list[float], start: str = "2000-01") -> pd.Series:
    return pd.Series(values, index=pd.period_range(start, periods=len(values), freq="M"))


def test_known_shares() -> None:
    rising = _series([0.01] * 11 + [-0.30])
    small = MarketPanel(rising, rising * 0.0, pd.Series(dtype=float))
    assert batch.above_average(small, 6).tolist()[4:] == pytest.approx(
        [np.nan] + [1.0] * 6 + [0.0], nan_ok=True
    )
    assert batch.beats_bills(small, 6).iloc[-1] == 0.0
    assert batch.trend_vote(small).iloc[-1] == 0.0
    assert batch.fall_exit(small).iloc[-1] == 0.0
    assert batch.winter(small).tolist()[:6] == [MAX_SHARE] * 3 + [0.5] * 3
    assert batch.january(_with_january(-0.01)).tolist() == [0.5] * 11 + [1.0]
    assert batch.january(_with_january(0.01)).tolist() == [1.0] * 12
    cycle = batch.election_cycle(MarketPanel(_series([0.0] * 14, "2002-11"), rising, rising))
    assert cycle.tolist() == [0.8] + [MAX_SHARE] * 12 + [0.8]


def _with_january(first: float) -> MarketPanel:
    market = _series([first] + [0.0] * 11)
    return MarketPanel(market, market * 0.0, pd.Series(dtype=float))


def test_a_shock_day_halves_the_holding() -> None:
    months = pd.period_range("2000-01", periods=14, freq="M")
    days = pd.DatetimeIndex(
        [m.start_time + pd.Timedelta(days=d) for m in months for d in range(10)]
    )
    daily = pd.Series(np.tile([0.01, -0.01], 70), index=days)
    daily.iloc[-1] = -0.08
    panel = MarketPanel(pd.Series(0.0, index=months), pd.Series(0.0, index=months), daily)
    assert batch.shock_exit(panel).tolist()[-2:] == [1.0, 0.5]
    assert batch.daily_risk(panel, 3).iloc[5] == pytest.approx(0.01)


def test_costs_borrowing_and_drift() -> None:
    asset, bills = _series([0.0, 0.10, 0.0]), _series([0.0, 0.0, 0.0])
    out = excess_returns(_series([1.5, 1.5, 1.5]), asset, bills, cost_rate=0.01)
    lent = 0.5 * 0.005 / 12.0
    assert np.isnan(out.iloc[0])
    assert out.iloc[1] == pytest.approx(0.15 - lent - 0.015)
    drifted = 1.5 * 1.10 / (1.0 + out.iloc[1])
    assert out.iloc[2] == pytest.approx(-lent - 0.01 * abs(1.5 - drifted))


def test_the_gap_is_the_difference_between_the_sharpe_ratios() -> None:
    rng = np.random.default_rng(5)
    a, b = (pd.Series(rng.normal(0.01, 0.04, 400)) for _ in range(2))
    gap = sharpe_gap(a, b)
    expected = a.mean() / a.std(ddof=0) - b.mean() / b.std(ddof=0)
    assert gap.mean() == pytest.approx(expected)
    # A constant multiple has the same Sharpe ratio, so there is nothing to find.
    assert np.abs(sharpe_gap(a * 0.5, a)).max() < 1e-12


def test_a_rule_that_never_acts_scores_nothing(panel: MarketPanel) -> None:
    idle = Rule("idle", lambda p: pd.Series(1.0, index=p.market.index))
    result = batch.score(idle, panel, panel.market, slice("1940-01", "1950-12"))
    assert (result.ratio, result.p) == (0.0, 1.0)


def test_missing_data_is_refused(panel: MarketPanel) -> None:
    prices = MarketPanel(panel.market, panel.bills, panel.daily)
    with pytest.raises(ValueError, match="economic data"):
        batch.credit_fear(prices)
    with pytest.raises(ValueError, match="industry returns"):
        batch.low_dispersion(prices)


FEW = [r for r in RULES if r.family in ("above_average", "winter", "election_cycle", "breadth")]


def test_the_screen_ignores_everything_after_1999(panel: MarketPanel) -> None:
    cut = panel.until(batch.SCREEN_END)
    assert screen(panel, FEW) == screen(cut, FEW)
    result = screen(panel, FEW)
    assert (result.start, result.end, result.survivors) == ("1931-07", "1999-12", [])
    with pytest.raises(ValueError, match="holdout stays closed"):
        confirm(panel, panel.market, panel, result, FEW)


@pytest.mark.long(25)
def test_a_real_trend_is_screened_in_and_confirmed() -> None:
    strong = _panel(trend=0.05)
    screened = screen(strong, FEW)
    assert "above_average" in {name.rsplit("_", 1)[0] for name in screened.survivors}
    result = confirm(strong, strong.market, strong, screened, FEW)
    assert result.leads
    assert set(result.leads) <= set(screened.survivors)
    prices_only = {r.name for r in FEW if r.prices_only}
    assert {r.name for r in result.abroad} == set(screened.survivors) & prices_only
    faded = screened.model_copy(update={"overfitting_probability": 0.5})
    assert confirm(strong, strong.market, strong, faded, FEW).leads == []
    with pytest.raises(ValueError, match="missing months"):
        confirm(strong, strong.market.iloc[:-1], strong, screened, FEW)


def test_one_setting_per_family_and_at_most_five_go_through(panel: MarketPanel) -> None:
    base = screen(panel, FEW).results[0]
    many = [
        base.model_copy(update={"name": str(i), "family": str(i // 2), "p": 0.001 * (i + 1)})
        for i in range(16)
    ]
    assert select_survivors(many) == ["0", "2", "4", "6", "8"]
    assert select_survivors([base.model_copy(update={"p": 0.02})]) == []


def _factors(panel: MarketPanel) -> str:
    rows = zip(panel.market.index, panel.market - panel.bills, panel.bills, strict=True)
    lines = [f"{str(m).replace('-', '')},{x * 100:.6f},{b * 100:.6f}" for m, x, b in rows]
    return "Notes\n\n,Mkt-RF,RF\n" + "\n".join(lines) + "\n\nCopyright\n"


def _daily(panel: MarketPanel) -> str:
    lines = [f"{d:%Y%m%d}, {r * 100 - 0.01:.6f}, 0.01" for d, r in panel.daily.items()]
    return "Notes\n\n,Mkt-RF,RF\n" + "\n".join(lines) + "\n\nCopyright\n"


def _industries(panel: MarketPanel) -> str:
    assert panel.industries is not None
    lines = [
        str(m).replace("-", "") + "," + ",".join(f"{x * 100:.6f}" for x in row)
        for m, row in panel.industries.iterrows()
    ]
    header = "," + ",".join(panel.industries.columns)
    return f"  Average Value Weighted Returns -- Monthly\n{header}\n" + "\n".join(lines) + "\n"


def _write(folder: Path, panel: MarketPanel) -> dict[str, str]:
    assert panel.macro is not None
    texts = {
        "49_Industry_Portfolios_CSV.zip": _industries(panel),
        "F-F_Research_Data_Factors_CSV.zip": _factors(panel),
        "F-F_Research_Data_Factors_daily_CSV.zip": _daily(panel),
        "Developed_ex_US_3_Factors_CSV.zip": _factors(panel),
        "Developed_ex_US_3_Factors_Daily_CSV.zip": _daily(panel),
    }
    folder.mkdir()
    for name, text in texts.items():
        with zipfile.ZipFile(folder / name, "w") as archive:
            archive.writestr("data.csv", text)
    for name in script.MACRO:
        rows = "\n".join(f"{m}-01,{x:.4f}" for m, x in panel.macro[name].items())
        (folder / f"{name}.csv").write_text(f"observation_date,{name}\n{rows}\n")
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()}


@pytest.mark.long(25)
def test_each_stage_runs_once_and_in_order(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    strong = _panel(trend=0.05)
    monkeypatch.setattr(script, "FILES", _write(tmp_path / "data", strong))
    daily = pd.date_range("1999-12-01", "2004-12-31", freq="B")
    moves = np.random.default_rng(9).normal(0.0003, 0.01, len(daily))
    closes = pd.Series(100.0 * np.exp(np.cumsum(moves)), index=daily)
    monkeypatch.setattr(script, "fetch_total_return_closes", lambda: closes)
    args = [str(tmp_path / "data"), str(tmp_path / "out")]
    home, _ = script.load_panels(tmp_path / "data")
    np.testing.assert_allclose(home.market, strong.market, atol=1e-7)
    np.testing.assert_allclose(home.daily, strong.daily, atol=1e-7)
    assert home.macro is not None and strong.macro is not None
    assert home.macro["UNRATENSA"].iloc[10] == pytest.approx(
        strong.macro["UNRATENSA"].iloc[9], abs=1e-4
    )
    assert home.macro["AAA"].iloc[10] == pytest.approx(strong.macro["AAA"].iloc[10], abs=1e-4)
    with pytest.raises(SystemExit, match="screen first"):
        script.main(["confirm", *args])
    script.main(["screen", *args])
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["screen", *args])
    script.main(["confirm", *args])
    assert (tmp_path / "out" / "confirm.json").exists()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["confirm", *args])


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    _write(tmp_path / "data", _panel(end="1935-12"))
    with pytest.raises(SystemExit, match="not the registered file"):
        script.main(["screen", str(tmp_path / "data"), str(tmp_path / "out")])


def test_a_closed_holdout_stays_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, panel: MarketPanel
) -> None:
    monkeypatch.setattr(script, "FILES", _write(tmp_path / "data", panel))
    (tmp_path / "out").mkdir()
    empty = screen(panel, FEW)
    (tmp_path / "out" / "screen.json").write_text(empty.model_dump_json())
    with pytest.raises(SystemExit, match="stays closed"):
        script.main(["confirm", str(tmp_path / "data"), str(tmp_path / "out")])
