"""ADR-454's test on ADR-480's monthly legs, on synthetic data only."""

import dataclasses
import json
from collections.abc import Callable
from datetime import date
from itertools import pairwise

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.total_returns import Step
from app.research.cross_sectional import adr480_runner as runner
from app.research.cross_sectional.adr454_calendar import SessionCalendar
from app.research.cross_sectional.adr480_inputs import total_return_panel
from app.research.cross_sectional.adr480_runner import (
    Adr480Inputs,
    Adr480Result,
    decide_size,
    evaluate_adr480,
)
from app.research.cross_sectional.fixed_b_test import fixed_b_reference
from app.research.cross_sectional.preregistered_account import (
    AccountStep,
    TerminalEvent,
    annual_buy_and_hold_returns,
)
from app.research.cross_sectional.preregistered_formation import AnnualFiling, Member

DRAWS = 5_000


def _month(i: int) -> str:
    return f"{i // 12}-{i % 12 + 1:02d}"


def _inputs(
    years: int, alpha: float, seed: int = 0, n: int = 25, gap: bool = False
) -> Adr480Inputs:
    sessions = pd.bdate_range("2011-01-03", f"{2011 + years}-07-15")
    rng = np.random.default_rng(seed)
    symbols = [f"S{i:02d}" for i in range(n)]
    first, last = 2011 * 12 + 5, (2011 + years) * 12 + 5
    steps: dict[str, list[Step]] = {}
    market = rng.normal(0.006, 0.04, size=last - first)
    for j, s in enumerate(symbols):
        path = []
        for k, i in enumerate(range(first, last)):
            gross = market[k] + rng.normal(0, 0.04) + (alpha / 12 if j >= n - 5 else 0.0)
            path.append(Step(s, _month(i), _month(i + 1), 1, gross, 1.0, 0.0, 0.0, False, ()))
        steps[s] = path
    if gap:
        # S00 misses 2012-01 to 2012-03: one step spans four months.
        path = steps["S00"]
        cut = [p for p in path if not ("2012-01" <= p.by <= "2012-03")]
        k = next(i for i, p in enumerate(cut) if p.by == "2012-04")
        cut[k] = Step("S00", "2011-12", "2012-04", 4, 0.01, 1.0, 0.0, 0.0, False, ("gap",))
        steps["S00"] = cut
    calendar = SessionCalendar(sessions=sessions, start=sessions[0], end=sessions[-1])
    panel = total_return_panel(steps, sessions)
    members = {
        f: [Member(cik=s, symbol=s, sic=3570, dollar_volume=2.0) for s in symbols]
        for f in runner.formation_dates_for(calendar)
    }
    filings = [
        AnnualFiling(
            cik=s,
            form="10-K",
            filed=date(y, 2, 20),
            fiscal_year_end=date(y - 1, 12, 31),
            gross_profit=float(i),
            revenues=None,
            cost_of_revenue=None,
            total_assets=100.0,
        )
        for i, s in enumerate(symbols)
        for y in range(2011, 2012 + years)
    ]
    return Adr480Inputs(calendar, panel, members, filings)


def _sizes(value: float) -> Callable[..., dict[tuple[float, str], float]]:
    def fake(*_: object, **__: object) -> dict[tuple[float, str], float]:
        return {(0.0, "t5"): value}

    return fake


def _evaluate(
    inputs: Adr480Inputs, *, calibration_reps: int = 100, reference_draws: int = DRAWS
) -> Adr480Result:
    decision = decide_size(
        inputs.calendar, calibration_reps=calibration_reps, reference_draws=reference_draws
    )
    return evaluate_adr480(inputs, decision)


def test_the_window_is_every_month_after_the_first_formation() -> None:
    result = _evaluate(_inputs(years=3, alpha=0.0), calibration_reps=200, reference_draws=DRAWS)
    assert result.verdict == "NOT_RUN_SHORT"
    assert result.n_months == 36


def test_a_planted_edge_is_a_lead_and_a_null_is_not(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    lead = _evaluate(_inputs(years=10, alpha=0.30), reference_draws=DRAWS)
    assert lead.n_months == 120
    assert lead.branch == "fixed_b"
    assert lead.verdict == "LEAD"
    null = _evaluate(_inputs(years=10, alpha=0.0, seed=3), reference_draws=DRAWS)
    assert null.verdict == "NULL"
    assert null.p_value is not None and null.active_mean_annual is not None
    assert all(v == 0.0 for shares in null.carried_share.values() for v in shares.values())


def test_the_test_and_its_bound_come_from_one_fixed_b_reference(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    result = _evaluate(_inputs(years=10, alpha=0.0, seed=3), reference_draws=DRAWS)
    reference = fixed_b_reference(120, draws=DRAWS, seed=454)
    critical = reference.critical(0.05)
    assert result.test_lag == reference.lag == 14
    assert result.critical_value == critical
    assert result.t_statistic is not None and result.active_mean_annual is not None
    se = result.active_mean_annual / result.t_statistic
    assert result.upper_bound_annual == pytest.approx(result.active_mean_annual + critical * se)
    assert result.p_value == reference.p(result.t_statistic)
    assert result.active_skewness is not None and np.isfinite(result.active_skewness)
    assert result.size_calibration == {"0.0/t5": 0.05}
    assert result.hac_calibration == result.bootstrap_calibration == {}


def test_a_failed_size_check_computes_no_return(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.0601))
    monkeypatch.setattr(runner, "_schedules", None)
    result = _evaluate(_inputs(years=10, alpha=0.3), reference_draws=DRAWS)
    assert result.verdict == "NOT_RUN_SIZE"
    assert result.size_calibration == {"0.0/t5": 0.0601}
    assert result.accounts == {} and result.p_value is None


def test_a_size_decision_for_another_calendar_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    other = decide_size(_inputs(years=11, alpha=0.0).calendar, reference_draws=DRAWS)
    with pytest.raises(ValueError, match="another calendar"):
        evaluate_adr480(_inputs(years=10, alpha=0.0), other)


def test_an_input_refusal_after_the_size_check_keeps_its_sizes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.0)
    del inputs.members_by_formation[runner.formation_dates_for(inputs.calendar)[3]]
    result = _evaluate(inputs)
    assert result.verdict == "NOT_RUN_INPUT" and "no membership" in result.reason
    assert result.size_calibration == {"0.0/t5": 0.05}
    assert result.n_months == 120


def test_identical_legs_are_an_undefined_test_not_a_null(monkeypatch: pytest.MonkeyPatch) -> None:
    """Dot's zero-active fixture (2026-12-22): both legs earn the same nonflat return."""
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.0)
    prices = inputs.panel.prices
    for name in prices.columns:
        prices[name] = prices["S00"]
    result = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict == "UNDEFINED_TEST"
    assert "no variation" in result.reason
    assert result.p_value is None and result.upper_bound_annual is None
    assert result.p_bonferroni_3_passes is None
    assert result.gate_conditions == {} and result.cost_sensitivity is None
    assert set(result.accounts) == {"book", "benchmark"}
    json.dumps(dataclasses.asdict(result), allow_nan=False)


def test_carried_months_over_two_percent_of_a_leg_refuse(monkeypatch: pytest.MonkeyPatch) -> None:
    """S00, the lowest score, is held only by the benchmark: 3 of 25 x 12 months is 1 %."""
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    ok = _evaluate(_inputs(years=10, alpha=0.0, gap=True), reference_draws=DRAWS)
    assert ok.verdict != "NOT_RUN_INPUT"
    assert ok.carried_share["benchmark"][2012] == pytest.approx(3 / 300)
    refused = _evaluate(_inputs(years=10, alpha=0.0, n=10, gap=True), reference_draws=DRAWS)
    assert refused.verdict == "NOT_RUN_INPUT"
    assert refused.accounts == {}
    assert "carried" in refused.reason


def test_a_held_class_whose_prices_stop_without_an_ending_refuses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.0)
    inputs.panel.prices.loc[pd.Timestamp("2015-01-01") : pd.Timestamp("2015-05-31"), "S03"] = np.nan
    result = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict == "NOT_RUN_INPUT"
    assert "S03" in result.reason


def test_june_targets_do_not_depend_on_a_later_fallback() -> None:
    """Dot's paired worlds (QF-ADR474-PRICE-QA-01): identical at the June 2015 formation, S24 later
    falls back in one world only. The targets formed at that June must be the same in both."""
    going = _inputs(years=10, alpha=0.30)
    ending = _inputs(years=10, alpha=0.30)
    path = [
        Step("S24", _month(i), _month(i + 1), 1, 0.01, 1.0, 0.0, 0.0, False, ())
        for i in range(2011 * 12 + 5, 2015 * 12 + 5)
    ]
    last = Step("S24", "2015-06", "2015-07", 1, None, 1.0, 0.0, 0.0, True, ("ending unpriced",))
    panel = total_return_panel({"S24": [*path, last]}, ending.calendar.sessions)
    ending.panel.prices["S24"] = panel.prices["S24"]
    ending.panel.events.update(panel.events)
    ending.panel.fallbacks = panel.fallbacks
    formations = runner.formation_dates_for(going.calendar)
    june_2015 = next(f for f in formations if f.year == 2015)
    book_a, bench_a, _, _ = runner._schedules(going, formations)
    book_b, bench_b, _, _ = runner._schedules(ending, formations)
    assert dict(book_a)[june_2015] == dict(book_b)[june_2015]
    assert dict(bench_a)[june_2015] == dict(bench_b)[june_2015]
    assert "S24" in dict(book_b)[june_2015]


def _gap_over(inputs: Adr480Inputs, key: str, after: str, by: str) -> None:
    """Give ``key`` monthly steps with one gap step from ``after`` to ``by`` (FINDING-390)."""
    index = inputs.panel.prices.index
    first = index[0].year * 12 + index[0].month - 1
    last = max(index[-1].year * 12 + index[-1].month - 1, int(by[:4]) * 12 + int(by[5:]) - 1)
    months = [_month(i) for i in range(first, last + 1)]
    span = months.index(by) - months.index(after)
    path = [
        *(
            Step(key, a, b, 1, 0.01, 1.0, 0.0, 0.0, False, ())
            for a, b in pairwise(months)
            if b <= after
        ),
        Step(key, after, by, span, 0.2, 1.0, 0.0, 0.0, False, ("gap",)),
        *(
            Step(key, a, b, 1, 0.01, 1.0, 0.0, 0.0, False, ())
            for a, b in pairwise(months)
            if a >= by
        ),
    ]
    panel = total_return_panel({key: path}, inputs.calendar.sessions)
    inputs.panel.prices[key] = panel.prices[key].reindex(index)
    inputs.panel.carried.update(panel.carried)
    inputs.panel.carried_marks |= panel.carried_marks


@pytest.mark.parametrize("key", ["S24", "S00"], ids=["book", "benchmark_only"])
def test_a_lot_held_into_a_june_it_has_no_mark_for_refuses(
    monkeypatch: pytest.MonkeyPatch, key: str
) -> None:
    """FINDING-390: a May-July gap must not let the old lot be sold at a carried June (§2.5(c))."""
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.0)
    _gap_over(inputs, key, "2015-05", "2015-07")
    result = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict == "NOT_RUN_INPUT"
    assert key in result.reason and "closing mark" in result.reason


def test_a_lot_held_into_the_final_cutoff_without_its_mark_refuses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.0)
    _gap_over(inputs, "S24", "2021-05", "2021-07")
    assert pd.isna(inputs.panel.prices["S24"]).sum() == 0
    result = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict == "NOT_RUN_INPUT"
    assert "S24" in result.reason and "2021-06-30" in result.reason


@pytest.mark.parametrize(
    ("key", "after", "by"),
    [("S24", "2015-04", "2015-06"), ("Z99", "2015-05", "2015-07")],
    ids=["gap_ends_on_an_observed_june", "unheld_class"],
)
def test_a_carried_month_that_is_not_a_held_closing_mark_does_not_refuse(
    monkeypatch: pytest.MonkeyPatch, key: str, after: str, by: str
) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.0)
    _gap_over(inputs, key, after, by)
    result = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict in {"NULL", "LEAD", "TEST_ONLY"}


@pytest.mark.parametrize(
    "valued", ["2015-03", "2015-06"], ids=["earlier_disposition", "june_settlement"]
)
def test_a_lot_ended_by_an_admitted_terminal_value_does_not_refuse(
    monkeypatch: pytest.MonkeyPatch, valued: str
) -> None:
    """Dot's negative controls for FINDING-390: S24 is acquired and leaves the index after 2014."""
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.0)
    first = 2011 * 12 + 5
    stop = int(valued[:4]) * 12 + int(valued[5:]) - 1
    path = [
        Step("S24", _month(i), _month(i + 1), 1, 0.01, 1.0, 0.0, 0.0, False, ())
        for i in range(first, stop - 1)
    ]
    ending = Step("S24", _month(stop - 1), valued, 1, 0.05, 1.0, 0.0, 0.0, True, ())
    panel = total_return_panel({"S24": [*path, ending]}, inputs.calendar.sessions)
    inputs.panel.prices["S24"] = panel.prices["S24"].reindex(inputs.panel.prices.index)
    inputs.panel.events.update(panel.events)
    for formation, members in inputs.members_by_formation.items():
        if formation.year >= 2015:
            inputs.members_by_formation[formation] = [m for m in members if m.symbol != "S24"]
    result = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict in {"NULL", "LEAD", "TEST_ONLY"}, result.reason


def test_monthly_receipt_reports_both_accounts(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.30)
    result = _evaluate(inputs, reference_draws=DRAWS)
    receipt = json.loads(json.dumps(dataclasses.asdict(result), allow_nan=False))
    assert receipt["verdict"] == "LEAD"
    legs = receipt["accounts"]
    assert set(legs) == {"book", "benchmark"}
    assert legs["book"]["net_mean_annual"] - legs["benchmark"]["net_mean_annual"] == pytest.approx(
        result.active_mean_annual
    )
    for name, count in (("book", 5), ("benchmark", 25)):
        leg = legs[name]
        assert leg["target_counts"] == [count] * 10
        turns = list(leg["formation_turnover"].values())
        assert len(turns) == 10
        assert turns[0] == pytest.approx(1)
        assert leg["forced_turnover"] == {}
        assert leg["gross_mean_annual"] - leg["net_mean_annual"] == pytest.approx(
            sum(turns[1:]) * 0.001 / 10
        )
        assert -1 < leg["net_max_drawdown"] < 0


def test_account_receipt_separates_forced_and_total_turnover() -> None:
    dates = pd.to_datetime(["2011-06-30", "2011-07-29", "2012-06-29", "2013-06-28"])
    prices = pd.DataFrame(
        {"A": [10, 8, np.nan, np.nan], "B": [10, 8, 8, 8], "C": [10, 10, 10, np.nan]},
        index=dates,
    )
    schedule = [(dates[0], ["A", "B"]), (dates[2], ["C"])]
    events = {"A": TerminalEvent(dates[1], None), "C": TerminalEvent(dates[2], 0.0)}
    trace: dict[pd.Timestamp, AccountStep] = {}
    net = annual_buy_and_hold_returns(
        prices, schedule, cost_rate=0.001, terminal_events=events, trace=trace
    )
    # Half sold and reinvested into B, then rotate all B to C. Final C sale goes to cash.
    assert net.tolist() == pytest.approx([-0.001, -0.2, -0.003, -0.001])
    summary = runner._summary(net.iloc[1:], schedule, trace)
    assert summary.formation_turnover == {"2011-06-30": 1, "2012-06-29": 3}
    assert summary.forced_turnover == {"2012-06-29": 1, "2013-06-28": 1}
    assert summary.net_max_drawdown == pytest.approx(0.8 * 0.997 * 0.999 - 1)
    assert summary.gross_mean_annual == pytest.approx(-0.8)
    assert summary.net_mean_annual == pytest.approx(-0.816)


@given(st.lists(st.integers(1, 1000), min_size=2, max_size=15))
def test_trace_preserves_net_and_reconciles_costs(levels: list[int]) -> None:
    dates = pd.date_range("2000-06-30", periods=len(levels), freq="ME")
    prices = pd.DataFrame({"A": levels, "B": 100}, index=dates)
    schedule = [(d, ["A", "B"]) for d in dates[::2]]
    trace: dict[pd.Timestamp, AccountStep] = {}
    net = annual_buy_and_hold_returns(prices, schedule, cost_rate=0.001, trace=trace)
    plain = annual_buy_and_hold_returns(prices, schedule, cost_rate=0.001)
    assert net.to_numpy().tobytes() == plain.to_numpy().tobytes()
    summary = runner._summary(net.iloc[1:], schedule, trace)
    turns = sum(trace[d].total_turnover for d in dates[1:])
    assert summary.gross_mean_annual - summary.net_mean_annual == pytest.approx(
        12 * 0.001 * turns / (len(levels) - 1), abs=1e-10
    )


def test_earlier_holding_does_not_inherit_later_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.3)
    dates = runner.formation_dates_for(inputs.calendar)
    for d in dates[1:]:
        inputs.members_by_formation[d] = [
            m for m in inputs.members_by_formation[d] if m.symbol != "S00"
        ]
    # S00 leaves at June 2012. S01 remains in the benchmark when July's fallback occurs.
    for key, last in (("S00", dates[1]), ("S01", dates[1]), ("S24", dates[-1])):
        inputs.panel.events[key] = TerminalEvent(last, None)
        inputs.panel.fallbacks.append(key)
        inputs.panel.fallback_flags[key, last.year + 1] = ["ending unpriced"]
        inputs.panel.carried[key, last.year + 1] = 1
        inputs.panel.prices.loc[inputs.panel.prices.index > last, key] = np.nan
    for d in dates[2:]:
        inputs.members_by_formation[d] = [
            m for m in inputs.members_by_formation[d] if m.symbol != "S01"
        ]
    result = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict == "LEAD"
    assert result.last_close_fallbacks == ["S01"]
    source = result.accounts["benchmark"].sources[str(dates[1].date())]
    assert source.fallbacks == ["S01"]
    assert source.fallback_flags == {"ending unpriced": 1}
    assert source.booked_flags == {}
    assert all(not year.fallbacks for year in result.accounts["book"].sources.values())


def test_step_flags_follow_the_held_leg_without_changing_returns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner, "fixed_b_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.3, gap=True)
    result = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict == "LEAD"
    bench = result.accounts["benchmark"].sources
    assert len(bench) == 10
    assert bench["2011-06-30"].booked_flags == {"gap": 1}
    assert all(not year.booked_flags for year in result.accounts["book"].sources.values())
    dates = runner.formation_dates_for(inputs.calendar)
    schedules = runner._schedules(inputs, dates)[:2]

    def leg_bytes() -> list[bytes]:
        return [
            runner._leg(inputs, schedule, dates[-1], runner.COST_RATE).to_numpy().tobytes()
            for schedule in schedules
        ]

    before = leg_bytes()
    inputs.panel.booked_flags.clear()
    assert leg_bytes() == before
    plain = _evaluate(inputs, reference_draws=DRAWS)
    assert result.verdict == plain.verdict
    assert result.p_value == pytest.approx(plain.p_value, rel=1e-12, abs=0)
    assert result.active_mean_annual == plain.active_mean_annual
    assert result.gate_conditions == plain.gate_conditions
