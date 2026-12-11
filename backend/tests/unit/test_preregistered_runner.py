from collections.abc import Callable
from datetime import date

import numpy as np
import pandas as pd
import pytest

from app.research.cross_sectional import preregistered_runner as runner
from app.research.cross_sectional.adr454_calendar import SessionCalendar, formation_dates_for
from app.research.cross_sectional.preregistered_account import TerminalEvent
from app.research.cross_sectional.preregistered_active_test import monthly_active_returns
from app.research.cross_sectional.preregistered_formation import AnnualFiling, Member
from app.research.cross_sectional.preregistered_runner import (
    Adr454Inputs,
    evaluate_adr454,
)


def _inputs(years: int, alpha: float, seed: int = 0, n: int = 25) -> Adr454Inputs:
    sessions = pd.bdate_range("2011-01-03", f"{2011 + years}-07-15")
    rng = np.random.default_rng(seed)
    symbols = [f"S{i:02d}" for i in range(n)]
    gp = {s: float(i) for i, s in enumerate(symbols)}
    market = rng.normal(0.0003, 0.01, size=len(sessions))
    rets = market[:, None] + rng.normal(0, 0.01, size=(len(sessions), n))
    rets[:, -5:] += alpha / 252  # the five highest-GP names carry the planted edge
    prices = pd.DataFrame(100 * np.cumprod(1 + rets, axis=0), index=sessions, columns=symbols)
    calendar = SessionCalendar(sessions=sessions, start=sessions[0], end=sessions[-1])
    formations = formation_dates_for(calendar)
    members = {
        f: [Member(cik=s, symbol=s, sic=3570, dollar_volume=1.0) for s in symbols]
        for f in formations
    }
    filings = [
        AnnualFiling(
            cik=s,
            form="10-K",
            filed=date(y, 2, 20),
            fiscal_year_end=date(y - 1, 12, 31),
            gross_profit=gp[s],
            revenues=None,
            cost_of_revenue=None,
            total_assets=100.0,
        )
        for s in symbols
        for y in range(2011, 2012 + years)
    ]
    return Adr454Inputs(
        calendar=calendar,
        prices=prices,
        members_by_formation=members,
        filings=filings,
        terminal_events={},
    )


def test_formation_dates_are_last_session_on_or_before_june_30_from_2011() -> None:
    sessions = pd.bdate_range("2010-01-01", "2013-12-31")
    dates = formation_dates_for(
        SessionCalendar(sessions=sessions, start=sessions[0], end=sessions[-1])
    )
    assert dates[0] == pd.Timestamp("2011-06-30")
    assert pd.Timestamp("2012-06-29") in dates
    assert all(d.year >= 2011 for d in dates)


def test_evaluate_short_window_is_not_run() -> None:
    result = evaluate_adr454(_inputs(years=3, alpha=0.0), calibration_reps=500, resamples=200)
    assert result.verdict == "NOT_RUN_SHORT"
    assert result.n_months is not None and result.n_months < 60


def _sizes(value: float) -> Callable[..., dict[tuple[float, str], float]]:
    def fake(**_: object) -> dict[tuple[float, str], float]:
        return {(0.0, "t5"): value}

    return fake


def test_evaluate_seven_years_is_not_run_size() -> None:
    result = evaluate_adr454(_inputs(years=7, alpha=0.30), calibration_reps=2000, resamples=999)
    assert result.n_months == 84
    assert result.verdict == "NOT_RUN_SIZE"
    assert max(result.hac_calibration.values()) > 0.06
    assert max(result.bootstrap_calibration.values()) > 0.06
    assert result.p_value is None


def test_evaluate_planted_edge_is_a_lead_on_hac_branch(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    result = evaluate_adr454(_inputs(years=7, alpha=0.30), calibration_reps=10, resamples=99)
    assert result.branch == "hac"
    assert result.verdict == "LEAD"
    assert result.p_value is not None and result.p_value < 0.05
    assert result.p_bonferroni_3_passes is True
    assert result.active_mean_annual is not None and result.active_mean_annual > 0.0
    assert result.holdings_per_formation == [5] * 7
    assert all(result.gate_conditions.values())


def test_evaluate_bootstrap_branch_when_hac_oversized(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.08))
    monkeypatch.setattr(runner, "bootstrap_size_calibration", _sizes(0.05))
    result = evaluate_adr454(_inputs(years=7, alpha=0.30), calibration_reps=10, resamples=499)
    assert result.branch == "bootstrap"
    assert result.p_value is not None and result.p_value < 0.05


def test_evaluate_no_edge_is_null_with_upper_bound(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    result = evaluate_adr454(
        _inputs(years=7, alpha=-0.10, seed=3), calibration_reps=10, resamples=99
    )
    assert result.verdict == "NULL"
    assert result.upper_bound_annual is not None and result.active_mean_annual is not None
    assert result.upper_bound_annual > result.active_mean_annual
    assert result.cost_sensitivity is not None
    assert set(result.cost_sensitivity) == {"0.0025", "0.005"}


def test_evaluate_missing_members_is_not_run_input() -> None:
    inputs = _inputs(years=7, alpha=0.0)
    first = min(inputs.members_by_formation)
    del inputs.members_by_formation[first]
    result = evaluate_adr454(inputs, calibration_reps=500, resamples=200)
    assert result.verdict == "NOT_RUN_INPUT"


def test_evaluate_needs_two_formations() -> None:
    inputs = _inputs(years=7, alpha=0.0)
    kept = inputs.sessions[inputs.sessions < pd.Timestamp("2012-01-01")]
    inputs.calendar = SessionCalendar(sessions=kept, start=kept[0], end=kept[-1])
    assert evaluate_adr454(inputs).verdict == "NOT_RUN_SHORT"


def test_evaluate_no_scorable_names_is_not_run_input(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    inputs = _inputs(years=7, alpha=0.0)
    inputs.filings = []
    result = evaluate_adr454(inputs)
    assert result.verdict == "NOT_RUN_INPUT"
    assert "no scorable names" in result.reason


def test_evaluate_test_pass_with_failed_gate_condition_is_test_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    monkeypatch.setattr(runner, "sharpe_ratio", lambda _: -1.0)
    result = evaluate_adr454(_inputs(years=7, alpha=0.30), calibration_reps=10, resamples=99)
    assert result.verdict == "TEST_ONLY"


def test_evaluate_unexplained_missing_close_is_not_run_input(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    inputs = _inputs(years=7, alpha=0.0)
    held = inputs.prices.columns[0]
    gap = inputs.sessions[inputs.sessions > pd.Timestamp("2012-01-01")][0]
    inputs.prices.loc[gap, held] = np.nan
    result = evaluate_adr454(inputs, calibration_reps=10, resamples=99)
    assert result.verdict == "NOT_RUN_INPUT"
    assert "unexplained missing close" in result.reason


def test_evaluate_flags_held_names_sold_at_last_close(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    inputs = _inputs(years=7, alpha=0.0)
    gone, priced = "S03", "S04"
    last = pd.Timestamp("2013-03-15")
    inputs.prices.loc[inputs.prices.index > last, [gone, priced]] = np.nan
    for f, roster in inputs.members_by_formation.items():
        if f > last:
            inputs.members_by_formation[f] = [m for m in roster if m.symbol not in {gone, priced}]
    inputs.terminal_events = {
        gone: TerminalEvent(last_close=last, delisting_return=None),
        priced: TerminalEvent(last_close=last, delisting_return=-0.2),
    }
    result = evaluate_adr454(inputs, calibration_reps=10, resamples=99)
    assert result.verdict != "NOT_RUN_INPUT"
    assert result.last_close_fallbacks == [gone]


def _forbid_observed(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*_: object, **__: object) -> None:
        raise AssertionError("observed accounting or statistic ran before preflight passed")

    monkeypatch.setattr(runner, "_legs", boom)
    monkeypatch.setattr(runner, "hac_one_sided_t", boom)


def test_evaluate_short_preflight_runs_no_observed_accounting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _forbid_observed(monkeypatch)
    result = evaluate_adr454(_inputs(years=3, alpha=0.0), calibration_reps=10, resamples=99)
    assert result.verdict == "NOT_RUN_SHORT"
    assert result.n_months == 36


def test_evaluate_dual_size_failure_runs_no_observed_accounting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _forbid_observed(monkeypatch)
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.08))
    monkeypatch.setattr(runner, "bootstrap_size_calibration", _sizes(0.07))
    result = evaluate_adr454(_inputs(years=7, alpha=0.0), calibration_reps=10, resamples=99)
    assert result.verdict == "NOT_RUN_SIZE"
    assert result.n_months == 84


def test_evaluate_malformed_calendar_runs_no_observed_accounting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _forbid_observed(monkeypatch)
    inputs = _inputs(years=7, alpha=0.0)
    s = inputs.sessions
    inputs.calendar = SessionCalendar(sessions=s.append(s[-1:]), start=s[0], end=s[-1])
    result = evaluate_adr454(inputs, calibration_reps=10, resamples=99)
    assert result.verdict == "NOT_RUN_INPUT"


def test_evaluate_absent_price_row_is_refused_not_compounded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # 100 -> 110 -> 121 over Apr 29, Apr 30, May 1: without the Apr 30 row, May 1 would be
    # credited +21% and April silently dropped.
    _forbid_observed(monkeypatch)
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    inputs = _inputs(years=7, alpha=0.0)
    days = [pd.Timestamp(d) for d in ("2013-04-29", "2013-04-30", "2013-05-01")]
    for day, level in zip(days, (100.0, 110.0, 121.0), strict=True):
        inputs.prices.loc[day] = level
    inputs.prices = inputs.prices.drop(days[1])
    result = evaluate_adr454(inputs, calibration_reps=10, resamples=99)
    assert result.verdict == "NOT_RUN_INPUT"
    assert "2013-04-30" in result.reason


def test_evaluate_calibrates_before_observed_accounting(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    real_legs = runner._legs

    def fake_sizes(**_: object) -> dict[tuple[float, str], float]:
        calls.append("calibration")
        return {(0.0, "t5"): 0.05}

    def legs(*args: object, **kwargs: object) -> object:
        calls.append("legs")
        return real_legs(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(runner, "hac_size_calibration", fake_sizes)
    monkeypatch.setattr(runner, "_legs", legs)
    evaluate_adr454(_inputs(years=7, alpha=0.30), calibration_reps=10, resamples=99)
    assert calls[0] == "calibration"
    assert "legs" in calls


def test_evaluate_bootstrap_calibrates_before_observed_accounting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []
    real_legs = runner._legs

    def legs(*args: object, **kwargs: object) -> object:
        calls.append("legs")
        return real_legs(*args, **kwargs)  # type: ignore[arg-type]

    def boot(**_: object) -> dict[tuple[float, str], float]:
        calls.append("bootstrap")
        return {(0.0, "t5"): 0.05}

    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.08))
    monkeypatch.setattr(runner, "bootstrap_size_calibration", boot)
    monkeypatch.setattr(runner, "_legs", legs)
    result = evaluate_adr454(_inputs(years=7, alpha=0.30), calibration_reps=10, resamples=99)
    assert result.branch == "bootstrap"
    assert calls[:2] == ["bootstrap", "legs"]


def test_evaluate_account_months_must_match_preflight(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))

    def drop_one(book: pd.Series, bench: pd.Series, sessions: pd.DatetimeIndex) -> pd.Series:
        return monthly_active_returns(book, bench, sessions).iloc[1:]

    monkeypatch.setattr(runner, "monthly_active_returns", drop_one)
    result = evaluate_adr454(_inputs(years=7, alpha=0.0), calibration_reps=10, resamples=99)
    assert result.verdict == "NOT_RUN_INPUT"
    assert "preflight" in result.reason


def test_evaluate_missing_terminal_roster_is_not_run_input(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # ADR-458 rule 6 / QF-ADR454-TERMINAL-ROSTER-01: the endpoint is a formation for admission.
    _forbid_observed(monkeypatch)
    inputs = _inputs(years=7, alpha=0.0)
    last = max(inputs.members_by_formation)
    del inputs.members_by_formation[last]
    result = evaluate_adr454(inputs, calibration_reps=10, resamples=99)
    assert result.verdict == "NOT_RUN_INPUT"
    assert str(last.date()) in result.reason


def test_legs_terminal_formation_is_marked_not_rebalanced() -> None:
    inputs = _inputs(years=3, alpha=0.0)
    formations = formation_dates_for(inputs.calendar)
    last = formations[-1]
    book, bench, held, _, _ = runner._legs(inputs, formations, 0.01)
    inputs.members_by_formation[last] = []
    book2, bench2, held2, _, _ = runner._legs(inputs, formations, 0.01)
    pd.testing.assert_series_equal(book, book2)
    pd.testing.assert_series_equal(bench, bench2)
    assert held == held2 and len(held) == len(formations) - 1
    assert book.index[-1] == last
    free_book, _, _, _, _ = runner._legs(inputs, formations, 0.0)
    # No cost is charged on the terminal label: only formation days before it differ.
    assert book.loc[last] == pytest.approx(free_book.loc[last])
