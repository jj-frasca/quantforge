"""In-memory evaluation of ADR-454 (§4 window, §6 test, §7 gate conditions, §9 verdict).

Takes already-assembled point-in-time inputs; the source adapters and the hash-pinned, run-once
script are separate. Defaults are the pre-registered values; overrides exist for tests only.
The calendar preflight, length gate and size calibration all run before any observed
accounting or statistic (implementation choice 18).
"""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import stats

from app.research.backtesting.metrics import sharpe_ratio
from app.research.cross_sectional.adr454_calendar import (
    SessionCalendar,
    check_panel_dates,
    expected_months,
    formation_dates_for,
    validate_calendar,
)
from app.research.cross_sectional.engine import split_panel_holdout
from app.research.cross_sectional.preregistered_account import (
    TerminalEvent,
    annual_buy_and_hold_returns,
)
from app.research.cross_sectional.preregistered_active_test import (
    bootstrap_size_calibration,
    hac_one_sided_t,
    hac_size_calibration,
    monthly_active_returns,
    stationary_bootstrap_t,
)
from app.research.cross_sectional.preregistered_formation import (
    AnnualFiling,
    Member,
    form_gp_portfolio,
)

MIN_MONTHS = 60
ALPHA = 0.05
SIZE_LIMIT = 0.06
COST_RATE = 0.001
SENSITIVITY_COSTS = (0.0025, 0.005)
CALIBRATION_SEED = 454
MEAN_BLOCK = 6.0


@dataclass
class Adr454Inputs:
    calendar: SessionCalendar
    prices: pd.DataFrame
    members_by_formation: dict[pd.Timestamp, list[Member]]
    filings: list[AnnualFiling]
    terminal_events: dict[str, TerminalEvent]

    @property
    def sessions(self) -> pd.DatetimeIndex:
        return self.calendar.sessions


@dataclass
class Adr454Result:
    verdict: str
    reason: str = ""
    n_months: int | None = None
    branch: str | None = None
    hac_calibration: dict[str, float] = field(default_factory=dict)
    bootstrap_calibration: dict[str, float] = field(default_factory=dict)
    p_value: float | None = None
    p_bonferroni_3_passes: bool | None = None
    active_mean_annual: float | None = None
    upper_bound_annual: float | None = None
    tracking_error_annual: float | None = None
    information_ratio: float | None = None
    active_beta: float | None = None
    active_alpha_annual: float | None = None
    gate_conditions: dict[str, bool] = field(default_factory=dict)
    sharpes: dict[str, float] = field(default_factory=dict)
    holdings_per_formation: list[int] = field(default_factory=list)
    unscorable_per_formation: list[int] = field(default_factory=list)
    cost_sensitivity: dict[str, float] | None = None
    last_close_fallbacks: list[str] = field(default_factory=list)


def _legs(
    inputs: Adr454Inputs, formations: list[pd.Timestamp], cost: float
) -> tuple[pd.Series, pd.Series, list[int], list[int], list[str]]:
    book_sched: list[tuple[pd.Timestamp, list[str]]] = []
    bench_sched: list[tuple[pd.Timestamp, list[str]]] = []
    held: list[int] = []
    unscorable: list[int] = []
    for f in formations[:-1]:
        formed = form_gp_portfolio(
            f, inputs.sessions, inputs.members_by_formation[f], inputs.filings
        )
        if not formed.holdings:
            raise ValueError(f"no scorable names at formation {f.date()}")
        book_sched.append((f, formed.holdings))
        bench_sched.append((f, formed.benchmark))
        held.append(len(formed.holdings))
        unscorable.append(formed.n_unscorable)
    end = formations[-1]
    prices = inputs.prices.loc[:end]
    book = annual_buy_and_hold_returns(
        prices, book_sched, cost_rate=cost, terminal_events=inputs.terminal_events
    )
    bench = annual_buy_and_hold_returns(
        prices, bench_sched, cost_rate=cost, terminal_events=inputs.terminal_events
    )
    benchmark_names = {s for _, names in bench_sched for s in names}
    fallbacks = sorted(
        s
        for s, event in inputs.terminal_events.items()
        if s in benchmark_names and event.delisting_return is None and event.last_close < end
    )
    return book, bench, held, unscorable, fallbacks


def _cells(grid: dict[tuple[float, str], float]) -> dict[str, float]:
    return {f"{phi}/{innovation}": size for (phi, innovation), size in grid.items()}


def evaluate_adr454(
    inputs: Adr454Inputs, *, calibration_reps: int = 10_000, resamples: int = 10_000
) -> Adr454Result:
    try:
        validate_calendar(inputs.calendar)
    except ValueError as exc:
        return Adr454Result(verdict="NOT_RUN_INPUT", reason=str(exc))
    formations = formation_dates_for(inputs.calendar)
    if len(formations) < 2:
        return Adr454Result(verdict="NOT_RUN_SHORT", reason="fewer than two formations")
    # ADR-458 rule 6: the terminal label is admitted like any formation, though never traded.
    missing = [f for f in formations if f not in inputs.members_by_formation]
    if missing:
        return Adr454Result(
            verdict="NOT_RUN_INPUT", reason=f"no membership for {missing[0].date()}"
        )
    first, last = formations[0], formations[-1]
    try:
        check_panel_dates(inputs.prices.index, inputs.calendar, first, last)
    except ValueError as exc:
        return Adr454Result(verdict="NOT_RUN_INPUT", reason=str(exc))
    months = expected_months(inputs.calendar, first, last)
    m = len(months)
    if m < MIN_MONTHS:
        return Adr454Result(verdict="NOT_RUN_SHORT", reason=f"{m} months", n_months=m)

    result = Adr454Result(verdict="", n_months=m)
    hac_grid = hac_size_calibration(m=m, reps=calibration_reps, seed=CALIBRATION_SEED)
    result.hac_calibration = _cells(hac_grid)
    if max(hac_grid.values()) <= SIZE_LIMIT:
        result.branch = "hac"
    else:
        boot_grid = bootstrap_size_calibration(
            m=m, reps=calibration_reps, seed=CALIBRATION_SEED, mean_block=MEAN_BLOCK
        )
        result.bootstrap_calibration = _cells(boot_grid)
        if max(boot_grid.values()) > SIZE_LIMIT:
            result.verdict = "NOT_RUN_SIZE"
            result.reason = "neither test holds size <= 0.06 at this length"
            return result
        result.branch = "bootstrap"

    try:
        book, bench, held, unscorable, fallbacks = _legs(inputs, formations, COST_RATE)
    except ValueError as exc:
        return Adr454Result(verdict="NOT_RUN_INPUT", reason=str(exc), n_months=m)
    active = monthly_active_returns(book, bench, inputs.sessions)
    if not active.index.to_period("M").equals(months):
        return Adr454Result(
            verdict="NOT_RUN_INPUT",
            reason="account months differ from the calendar preflight",
            n_months=m,
        )
    result.holdings_per_formation = held
    result.unscorable_per_formation = unscorable
    result.last_close_fallbacks = fallbacks
    values = active.to_numpy()
    observed = hac_one_sided_t(values)
    if result.branch == "hac":
        result.p_value = observed.p
        critical = float(stats.t.isf(ALPHA, m - 1))
    else:
        _, t_star = stationary_bootstrap_t(
            values, mean_block=MEAN_BLOCK, n_resamples=resamples, seed=CALIBRATION_SEED
        )
        result.p_value = (1 + int((t_star >= observed.t).sum())) / (1 + resamples)
        critical = float(np.quantile(t_star, 1.0 - ALPHA))

    result.p_bonferroni_3_passes = result.p_value < ALPHA / 3
    result.active_mean_annual = 12.0 * observed.mean
    result.upper_bound_annual = 12.0 * (observed.mean + critical * observed.se)
    result.tracking_error_annual = float(active.std(ddof=1) * np.sqrt(12.0))
    result.information_ratio = result.active_mean_annual / result.tracking_error_annual
    bench_m = (1.0 + bench).groupby(bench.index.to_period("M")).prod() - 1.0
    bench_m.index = bench_m.index.to_timestamp()
    slope, intercept = np.polyfit(bench_m.loc[active.index].to_numpy(), values, 1)
    result.active_beta = float(slope)
    result.active_alpha_annual = float(12.0 * intercept)

    _, holdout_days = split_panel_holdout(book.to_frame())
    book_tail = book.loc[holdout_days.index]
    bench_tail = bench.loc[holdout_days.index]
    result.sharpes = {
        "book_window": sharpe_ratio(book),
        "book_holdout": sharpe_ratio(book_tail),
        "benchmark_holdout": sharpe_ratio(bench_tail),
    }
    result.gate_conditions = {
        "dsr_ok_at_n1": result.sharpes["book_window"] > 0.0,
        "holdout_ok": result.sharpes["book_holdout"] > 0.0,
        "beats_buy_and_hold_ok": result.sharpes["book_holdout"]
        > result.sharpes["benchmark_holdout"],
    }
    sensitivity: dict[str, float] = {}
    for cost in SENSITIVITY_COSTS:
        b, e, _, _, _ = _legs(inputs, formations, cost)
        sensitivity[str(cost)] = float(monthly_active_returns(b, e, inputs.sessions).mean() * 12.0)
    result.cost_sensitivity = sensitivity

    if result.p_value >= ALPHA:
        result.verdict = "NULL"
    elif all(result.gate_conditions.values()):
        result.verdict = "LEAD"
    else:
        result.verdict = "TEST_ONLY"
    return result
