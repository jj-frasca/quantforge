"""The pre-registered calendar batch is causal, costed and run once (ADR-502)."""

import hashlib
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import calendar_batch as script

from app.research.lab import calendar_batch as batch
from app.research.lab.calendar_batch import (
    REASONS,
    RULES,
    DayPanel,
    Rule,
    confirm,
    holidays,
    monthly,
    monthly_net,
    screen,
)


def _panel(start: str = "1927-01-03", end: str = "2004-12-31", seed: int = 5) -> DayPanel:
    index = pd.bdate_range(start, end)
    rng = np.random.default_rng(seed)
    market = pd.Series(rng.normal(0.0004, 0.01, len(index)), index=index)
    return DayPanel(market, pd.Series(0.0001, index=index))


@pytest.fixture(scope="module")
def panel() -> DayPanel:
    return _panel()


def _on(name: str, panel: DayPanel, usual: float = 1.0) -> list[str]:
    (rule,) = [rule for rule in RULES if rule.name == name]
    shares = rule.shares(panel)
    return [str(day.date()) for day in shares.index[shares != usual]]


def test_every_rule_is_named_once_with_a_reason() -> None:
    assert len({rule.name for rule in RULES}) == len(RULES)
    assert {rule.family for rule in RULES} == set(REASONS)


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.name)
def test_a_share_never_uses_that_day_or_later(rule: Rule, panel: DayPanel) -> None:
    cut = 9_000
    other = _panel(seed=8).market * 3.0
    mixed = DayPanel(pd.concat([panel.market.iloc[:cut], other.iloc[cut:]]), panel.bills)
    before, after = rule.shares(panel), rule.shares(mixed)
    pd.testing.assert_series_equal(before.iloc[: cut + 1], after.iloc[: cut + 1])
    assert before.between(0.0, 1.5).all()


def test_holidays_match_the_published_calendar() -> None:
    assert date(2000, 4, 21) in holidays(2000)
    assert {date(2024, 1, 15), date(2024, 2, 19), date(2024, 5, 27), date(2024, 6, 19)} <= set(
        holidays(2024)
    )
    assert {date(2024, 9, 2), date(2024, 11, 28)} <= set(holidays(2024))
    assert date(1960, 5, 30) in holidays(1960)
    assert date(1997, 1, 20) not in holidays(1997)
    assert batch.closed_on(date(2021, 7, 4)) == date(2021, 7, 5)
    assert batch.closed_on(date(2020, 7, 4)) == date(2020, 7, 3)
    assert batch.closed_on(date(2022, 1, 1)) == date(2022, 1, 1)


def test_calendar_days_in_a_known_month() -> None:
    days = pd.bdate_range("2023-11-01", "2024-01-31")
    closed = pd.to_datetime(["2023-11-23", "2023-12-25", "2024-01-01", "2024-01-15"])
    index = days[~days.isin(closed)]
    panel = DayPanel(pd.Series(0.001, index=index), pd.Series(0.0, index=index))
    assert _on("turn_of_month_1_3", panel)[3:7] == [
        "2023-11-30",
        "2023-12-01",
        "2023-12-04",
        "2023-12-05",
    ]
    assert _on("pre_holiday", panel) == ["2023-11-22", "2023-12-22", "2023-12-29", "2024-01-12"]
    assert _on("post_holiday", panel) == ["2023-11-24", "2023-12-26", "2024-01-02", "2024-01-16"]
    assert _on("year_turn", panel) == [
        "2023-12-22",
        "2023-12-26",
        "2023-12-27",
        "2023-12-28",
        "2023-12-29",
        "2024-01-02",
        "2024-01-03",
    ]
    assert _on("expiry_week", panel)[5:10] == [f"2023-12-{day}" for day in range(11, 16)]
    assert _on("after_expiry", panel)[4:9] == [f"2023-12-{day}" for day in range(18, 23)]
    assert _on("quarter_end", panel) == ["2023-12-27", "2023-12-28", "2023-12-29"]
    assert _on("quarter_start", panel)[0] == "2024-01-02"
    assert _on("report_weeks", panel)[0] == "2024-01-10"
    assert _on("pay_day", panel)[:3] == ["2023-11-15", "2023-11-16", "2023-11-17"]
    assert _on("tax_losses", panel)[0] == "2023-12-01"
    assert _on("tax_bills", panel) == []
    assert _on("after_election", panel) == []


def test_election_and_tax_days() -> None:
    index = pd.bdate_range("2024-04-01", "2024-11-29")
    panel = DayPanel(pd.Series(0.001, index=index), pd.Series(0.0, index=index))
    assert _on("tax_bills", panel)[-1] == "2024-04-15"
    assert _on("after_election", panel) == [
        "2024-11-06",
        "2024-11-07",
        "2024-11-08",
        "2024-11-11",
        "2024-11-12",
    ]


def _with(returns: dict[str, float], start: str, end: str) -> DayPanel:
    index = pd.bdate_range(start, end)
    market = pd.Series(0.0, index=index)
    for day, value in returns.items():
        market.loc[day] = value
    return DayPanel(market, pd.Series(0.0, index=index))


def test_rules_that_follow_recent_returns() -> None:
    fell = _with({"2023-08-02": -0.05}, "2023-08-01", "2023-08-31")
    assert _on("rebalancing", fell) == ["2023-08-28", "2023-08-29", "2023-08-30", "2023-08-31"]
    assert batch.rebalancing(fell)[-1] == batch.HIGH
    assert batch.month_opening(fell)[-1] == batch.LOW
    assert batch.month_opening(fell)[2] == batch.FULL
    assert _on("week_reversal", fell)[0] == "2023-08-08"
    friday = _with({"2023-08-04": -0.01}, "2023-08-01", "2023-08-31")
    assert _on("weak_monday", friday) == ["2023-08-07"]
    noise = _panel(end="1927-12-30")
    market = noise.market.copy()
    market.iloc[100] = -0.2
    shocked = batch.big_fall(DayPanel(market, noise.bills))
    assert (shocked[101:106] == batch.HIGH).all()
    assert shocked[100] == batch.big_fall(noise)[100]


def test_memory_rules_learn_a_steady_pattern(panel: DayPanel) -> None:
    fridays = panel.market + 0.01 * (panel.index.weekday == 4)
    shares = pd.Series(batch.weekday_memory(DayPanel(fridays, panel.bills)), index=panel.index)
    late = shares.iloc[2_000:]
    assert (late[panel.index[2_000:].weekday == 4] == batch.HIGH).all()
    january = panel.market + 0.01 * (panel.index.month == 1)
    by_month = pd.Series(batch.month_memory(DayPanel(january, panel.bills)), index=panel.index)
    assert (by_month.loc["1950-01"] == batch.HIGH).all()
    first = panel.market + 0.02 * (panel.from_start == 1)
    by_session = batch.session_memory(DayPanel(first, panel.bills))[5_000:]
    assert (by_session[panel.from_start[5_000:] == 1] == batch.HIGH).all()


def test_costs_and_borrowing_are_charged() -> None:
    index = pd.bdate_range("2023-08-01", "2023-08-31")
    panel = DayPanel(pd.Series(0.0, index=index), pd.Series(0.0, index=index))
    shares = pd.Series(1.0, index=index)
    shares.iloc[5] = 1.5
    net = monthly_net(panel, shares, panel.market)
    cost = batch.TRADING_COST * 2.0 + 0.5 * batch.BORROWING_SPREAD / batch.DAYS_A_YEAR
    assert net.iloc[0] == pytest.approx(-cost, rel=1e-3)


def test_a_real_pattern_passes_and_later_days_are_not_screened(panel: DayPanel) -> None:
    few = [rule for rule in RULES if rule.family in ("turn_of_month", "monday", "expiry_week")]
    turned = panel.market + 0.003 * batch.turn(panel, 1, 3)
    strong = DayPanel(turned, panel.bills)
    screened = screen(strong, few)
    assert (screened.start, screened.end) == ("1931-07", "1999-12")
    assert screened.survivors[0].startswith("turn_of_month")
    changed = strong.market.copy()
    changed.loc["2000":] = 0.05
    assert screen(DayPanel(changed, strong.bills), few) == screened
    result = confirm(strong, strong.market, screened, few)
    assert (result.start, result.end) == ("2000-01", "2004-12")
    assert result.results[0].yearly_active_vs_equal > 0.0
    hopeless = screened.model_copy(
        update={"deflated_ratio": dict.fromkeys(screened.survivors, 0.0)}
    )
    with pytest.raises(ValueError, match="holdout stays closed"):
        confirm(strong, strong.market, hopeless, few)
    with pytest.raises(ValueError, match="missing days"):
        confirm(strong, strong.market.drop(strong.index[-5]), screened, few)


def test_holding_more_without_skill_is_not_rewarded(panel: DayPanel) -> None:
    always = Rule("always", lambda p: np.full(len(p.index), 1.5))
    few = [always, *RULES[2:5]]
    result = screen(DayPanel(panel.market + 0.001, panel.bills), few).results[0]
    assert result.yearly_active_vs_market > 0.05
    assert result.yearly_active_vs_equal <= 0.0
    assert result.p > 0.5


def test_months_compound_days() -> None:
    index = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-02-03"])
    assert monthly(pd.Series([0.1, 0.1, 0.2], index=index)).tolist() == pytest.approx([0.21, 0.2])


def _zip(path: Path, panel: DayPanel) -> str:
    excess = (panel.market - panel.bills) * 100.0
    rows = [
        f"{day:%Y%m%d}, {a:.6f}, 0, 0, {b:.6f}"
        for day, a, b in zip(panel.index, excess, panel.bills * 100.0, strict=True)
    ]
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("d.csv", "\n".join(["Text", "", ",Mkt-RF,SMB,HML,RF", *rows, "", "End"]))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_each_stage_runs_once_and_in_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, panel: DayPanel
) -> None:
    strong = DayPanel(panel.market + 0.003 * batch.turn(panel, 1, 3), panel.bills)
    archive, out = tmp_path / "d.zip", tmp_path / "out"
    monkeypatch.setattr(script, "SHA256", _zip(archive, strong))
    closes = (1.0 + strong.market.loc["1999-12":]).cumprod().tz_localize("America/New_York")
    monkeypatch.setattr(script, "fetch_total_return_closes", lambda: closes)
    args = [str(archive), str(out)]
    with pytest.raises(SystemExit, match="screen first"):
        script.main(["confirm", *args])
    script.main(["screen", *args])
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["screen", *args])
    script.main(["confirm", *args])
    assert sorted(path.name for path in out.iterdir()) == ["confirm.json", "screen.json"]
    (out / "confirm.json").rename(tmp_path / "old.json")
    screened = script.ScreenResult.model_validate_json((out / "screen.json").read_text())
    nobody = screened.model_copy(update={"overfitting_probability": 0.5})
    (out / "screen.json").write_text(nobody.model_dump_json())
    with pytest.raises(SystemExit, match="holdout stays closed"):
        script.main(["confirm", *args])
    monkeypatch.setattr(script, "SHA256", "0")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load_panel(archive)
