"""ADR-454's test on ADR-480's monthly legs, on synthetic data only."""

from collections.abc import Callable
from datetime import date

import numpy as np
import pandas as pd
import pytest

from app.data.total_returns import Step
from app.research.cross_sectional import adr480_runner as runner
from app.research.cross_sectional.adr454_calendar import SessionCalendar
from app.research.cross_sectional.adr480_inputs import total_return_panel
from app.research.cross_sectional.adr480_runner import Adr480Inputs, evaluate_adr480
from app.research.cross_sectional.preregistered_formation import AnnualFiling, Member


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
    def fake(**_: object) -> dict[tuple[float, str], float]:
        return {(0.0, "t5"): value}

    return fake


def test_the_window_is_every_month_after_the_first_formation() -> None:
    result = evaluate_adr480(_inputs(years=3, alpha=0.0), calibration_reps=200, resamples=99)
    assert result.verdict == "NOT_RUN_SHORT"
    assert result.n_months == 36


def test_a_planted_edge_is_a_lead_and_a_null_is_not(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    lead = evaluate_adr480(_inputs(years=10, alpha=0.30), resamples=99)
    assert lead.n_months == 120
    assert lead.branch == "hac"
    assert lead.verdict == "LEAD"
    null = evaluate_adr480(_inputs(years=10, alpha=0.0, seed=3), resamples=99)
    assert null.verdict == "NULL"
    assert null.p_value is not None and null.active_mean_annual is not None
    assert all(v == 0.0 for shares in null.carried_share.values() for v in shares.values())


def test_carried_months_over_two_percent_of_a_leg_refuse(monkeypatch: pytest.MonkeyPatch) -> None:
    """S00, the lowest score, is held only by the benchmark: 3 of 25 x 12 months is 1 %."""
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    ok = evaluate_adr480(_inputs(years=10, alpha=0.0, gap=True), resamples=99)
    assert ok.verdict != "NOT_RUN_INPUT"
    assert ok.carried_share["benchmark"][2012] == pytest.approx(3 / 300)
    refused = evaluate_adr480(_inputs(years=10, alpha=0.0, n=10, gap=True), resamples=99)
    assert refused.verdict == "NOT_RUN_INPUT"
    assert "carried" in refused.reason


def test_a_held_class_whose_prices_stop_without_an_ending_refuses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner, "hac_size_calibration", _sizes(0.05))
    inputs = _inputs(years=10, alpha=0.0)
    inputs.panel.prices.loc[pd.Timestamp("2015-01-01") : pd.Timestamp("2015-05-31"), "S03"] = np.nan
    result = evaluate_adr480(inputs, resamples=99)
    assert result.verdict == "NOT_RUN_INPUT"
    assert "S03" in result.reason


def test_a_class_falling_back_to_a_june_formation_mark_is_sold_there_not_held_on() -> None:
    """FINDING-389: a June last-mark fallback is ranked at that formation but never held after it."""
    inputs = _inputs(years=10, alpha=0.30)
    steps = [
        Step(s, _month(i), _month(i + 1), 1, 0.01, 1.0, 0.0, 0.0, False, ())
        for s in ("S23", "S24")
        for i in range(2011 * 12 + 5, 2021 * 12 + 5)
    ]
    cut = [p for p in steps if p.class_key == "S24" and p.by <= "2015-06"]
    ending = Step("S24", "2015-06", "2015-07", 1, None, 1.0, 0.0, 0.0, True, ("ending unpriced",))
    keep = [p for p in steps if p.class_key == "S23"]
    panel = total_return_panel({"S23": keep, "S24": [*cut, ending]}, inputs.calendar.sessions)
    for key in ("S23", "S24"):
        inputs.panel.prices[key] = panel.prices[key]
        inputs.panel.events.pop(key, None)
    inputs.panel.events.update(panel.events)
    inputs.panel.fallbacks = panel.fallbacks
    formations = runner.formation_dates_for(inputs.calendar)
    june_2015 = next(f for f in formations if f.year == 2015)
    june_2014 = next(f for f in formations if f.year == 2014)
    book, bench, held, _ = runner._schedules(inputs, formations)
    assert "S24" in dict(book)[june_2014] and "S24" in dict(bench)[june_2014]
    assert "S24" not in dict(book)[june_2015] and "S24" not in dict(bench)[june_2015]
    assert held[formations.index(june_2015)] == len(dict(book)[june_2015])
