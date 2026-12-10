from collections.abc import Callable
from datetime import date

import numpy as np
import pandas as pd
import pytest

from app.research.cross_sectional import preregistered_runner as runner
from app.research.cross_sectional.preregistered_account import TerminalEvent
from app.research.cross_sectional.preregistered_formation import AnnualFiling, Member
from app.research.cross_sectional.preregistered_runner import (
    Adr454Inputs,
    evaluate_adr454,
    formation_dates,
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
    formations = formation_dates(sessions)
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
        sessions=sessions,
        prices=prices,
        members_by_formation=members,
        filings=filings,
        terminal_events={},
    )


def test_formation_dates_are_last_session_on_or_before_june_30_from_2011() -> None:
    sessions = pd.bdate_range("2010-01-01", "2013-12-31")
    dates = formation_dates(sessions)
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
    inputs.sessions = inputs.sessions[inputs.sessions < pd.Timestamp("2012-01-01")]
    assert evaluate_adr454(inputs).verdict == "NOT_RUN_SHORT"


def test_evaluate_no_scorable_names_is_not_run_input() -> None:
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


def test_evaluate_unexplained_missing_close_is_not_run_input() -> None:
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
