"""ADR-454's test on ADR-480's monthly legs (ADR-480 §2 and §3), in memory.

ADR-454's own runner is left as it is. This one reads the monthly total-return panel from
``adr480_inputs`` and keeps ADR-454's calibration grid, gate conditions and verdicts. The test is the
fixed-b one of §2.12. Defaults are the pre-registered values; overrides exist for tests only.
"""

from collections import Counter
from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd
from scipy import stats

from app.research.backtesting.metrics import TRADING_DAYS, max_drawdown, sharpe_ratio
from app.research.cross_sectional.adr454_calendar import (
    SessionCalendar,
    expected_months,
    formation_dates_for,
    validate_calendar,
)
from app.research.cross_sectional.adr480_inputs import Panel, carried_shares
from app.research.cross_sectional.engine import split_panel_holdout
from app.research.cross_sectional.fixed_b_test import (
    CALIBRATION_REPS,
    REFERENCE_DRAWS,
    FixedBReference,
    UndefinedTestError,
    fixed_b_reference,
    fixed_b_size_calibration,
    fixed_b_test,
)
from app.research.cross_sectional.preregistered_account import (
    AccountStep,
    annual_buy_and_hold_returns,
)
from app.research.cross_sectional.preregistered_formation import (
    AnnualFiling,
    Member,
    form_gp_portfolio,
)
from app.research.cross_sectional.preregistered_runner import (
    ALPHA,
    CALIBRATION_SEED,
    COST_RATE,
    MIN_MONTHS,
    SENSITIVITY_COSTS,
    SIZE_LIMIT,
    Adr454Result,
)

__all__ = [
    "Adr480Inputs",
    "Adr480Result",
    "SizeDecision",
    "decide_size",
    "evaluate_adr480",
    "formation_dates_for",
]

CARRIED_LIMIT = 0.02
# metrics.sharpe_ratio annualises by sqrt(252); monthly series are reported by sqrt(12).
_MONTHLY_SHARPE = float(np.sqrt(12 / TRADING_DAYS))

Schedule = list[tuple[pd.Timestamp, list[str]]]


@dataclass
class Adr480Inputs:
    calendar: SessionCalendar
    panel: Panel
    members_by_formation: dict[pd.Timestamp, list[Member]]
    filings: list[AnnualFiling]


@dataclass
class FormationSources:
    booked_flags: dict[str, int]
    fallback_flags: dict[str, int]
    fallbacks: list[str]


def _sources(panel: Panel, schedule: Schedule, last: pd.Timestamp) -> dict[str, FormationSources]:
    """Count held step occurrences. Fallback flags describe excluded proceeds only."""
    result = {}
    candidates = set(panel.fallbacks)
    for i, (start, names) in enumerate(schedule):
        end = schedule[i + 1][0] if i + 1 < len(schedule) else last
        fallbacks = sorted(
            key
            for key in candidates.intersection(names)
            if start <= panel.events[key].last_close < end
        )
        booked = Counter(
            flag for key in names for flag in panel.booked_flags.get((key, end.year), [])
        )
        excluded = Counter(
            flag for key in fallbacks for flag in panel.fallback_flags.get((key, end.year), [])
        )
        result[str(start.date())] = FormationSources(dict(booked), dict(excluded), fallbacks)
    return result


@dataclass
class AccountSummary:
    gross_mean_annual: float
    net_mean_annual: float
    net_max_drawdown: float
    target_counts: list[int]
    formation_turnover: dict[str, float]
    forced_turnover: dict[str, float]
    sources: dict[str, FormationSources] = field(default_factory=dict)


def _summary(
    net: pd.Series, schedule: Schedule, trace: dict[pd.Timestamp, AccountStep]
) -> AccountSummary:
    # The June entry is disclosed but excluded from the July-onward return window.
    equity = pd.Series(np.r_[1.0, (1.0 + net).cumprod().to_numpy()])
    return AccountSummary(
        gross_mean_annual=float(12 * np.mean([trace[d].gross for d in net.index])),
        net_mean_annual=float(12 * net.mean()),
        net_max_drawdown=max_drawdown(equity),
        target_counts=[len(names) for _, names in schedule],
        formation_turnover={str(d.date()): trace[d].total_turnover for d, _ in schedule},
        forced_turnover={
            str(d.date()): step.forced_turnover for d, step in trace.items() if step.forced_turnover
        },
    )


@dataclass
class Adr480Result(Adr454Result):
    accounts: dict[str, AccountSummary] = field(default_factory=dict)
    carried_share: dict[str, dict[int, float]] = field(default_factory=dict)
    size_calibration: dict[str, float] = field(default_factory=dict)
    test_lag: int | None = None
    critical_value: float | None = None
    t_statistic: float | None = None
    active_skewness: float | None = None


def _schedules(
    inputs: Adr480Inputs, formations: list[pd.Timestamp]
) -> tuple[Schedule, Schedule, list[int], list[int]]:
    book: Schedule = []
    bench: Schedule = []
    held: list[int] = []
    unscorable: list[int] = []
    for f in formations[:-1]:
        formed = form_gp_portfolio(
            f, inputs.calendar.sessions, inputs.members_by_formation[f], inputs.filings
        )
        if not formed.holdings:
            raise ValueError(f"no scorable names at formation {f.date()}")
        book.append((f, list(formed.holdings)))
        bench.append((f, list(formed.benchmark)))
        held.append(len(formed.holdings))
        unscorable.append(formed.n_unscorable)
    return book, bench, held, unscorable


def _require_closing_marks(panel: Panel, schedule: Schedule, last: pd.Timestamp) -> None:
    """Refuse a lot still held at its year's closing June whose price there is carried (§2.5(c)).

    The account would value and sell the old lot at that flat price (FINDING-390). A lot disposed of
    by a terminal event before the close is not held there.
    """
    for n, (_, names) in enumerate(schedule):
        end = schedule[n + 1][0] if n + 1 < len(schedule) else last
        for name in names:
            event = panel.events.get(name)
            if event is not None and event.last_close < end:
                continue
            if (name, end) in panel.carried_marks:
                raise ValueError(
                    f"{name} is held at {end.date()} without an observed closing mark "
                    "(ADR-480 §2.5(c))"
                )


def _leg(
    inputs: Adr480Inputs,
    schedule: Schedule,
    end: pd.Timestamp,
    cost: float,
    trace: dict[pd.Timestamp, AccountStep] | None = None,
) -> pd.Series:
    prices = inputs.panel.prices.loc[:end]
    net = annual_buy_and_hold_returns(
        prices, schedule, cost_rate=cost, terminal_events=inputs.panel.events, trace=trace
    )
    # The first formation's own month carries only its cost, outside the window (ADR-480 §2.8).
    return net.loc[net.index > schedule[0][0]]


def _cells(grid: dict[tuple[float, str], float]) -> dict[str, float]:
    return {f"{phi}/{innovation}": size for (phi, innovation), size in grid.items()}


@dataclass(frozen=True)
class SizeDecision:
    """Whether the test may run (§2.12), from the calendar and synthetic draws alone.

    ``reference`` is None exactly when ``outcome`` is already a terminal verdict.
    """

    calendar: SessionCalendar
    outcome: Adr480Result
    reference: FixedBReference | None


def decide_size(
    calendar: SessionCalendar,
    *,
    calibration_reps: int = CALIBRATION_REPS,
    reference_draws: int = REFERENCE_DRAWS,
) -> SizeDecision:
    """Made before any financial input is read, so a refusal cannot depend on one (FINDING-404)."""

    def refused(outcome: Adr480Result) -> SizeDecision:
        return SizeDecision(calendar, outcome, None)

    try:
        validate_calendar(calendar)
    except ValueError as exc:
        return refused(Adr480Result(verdict="NOT_RUN_INPUT", reason=str(exc)))
    formations = formation_dates_for(calendar)
    if len(formations) < 2:
        return refused(Adr480Result(verdict="NOT_RUN_SHORT", reason="fewer than two formations"))
    m = len(expected_months(calendar, formations[0], formations[-1]))
    if m < MIN_MONTHS:
        return refused(Adr480Result(verdict="NOT_RUN_SHORT", reason=f"{m} months", n_months=m))

    reference = fixed_b_reference(m, draws=reference_draws, seed=CALIBRATION_SEED)
    sizes = fixed_b_size_calibration(reference, reps=calibration_reps, seed=CALIBRATION_SEED)
    outcome = Adr480Result(
        verdict="",
        n_months=m,
        branch="fixed_b",
        test_lag=reference.lag,
        critical_value=reference.critical(ALPHA),
        size_calibration=_cells(sizes),
    )
    if max(sizes.values()) > SIZE_LIMIT:
        reason = "the test does not hold size <= 0.06 at this length"
        return refused(replace(outcome, verdict="NOT_RUN_SIZE", reason=reason))
    return SizeDecision(calendar, outcome, reference)


def evaluate_adr480(inputs: Adr480Inputs, decision: SizeDecision) -> Adr480Result:
    if decision.calendar is not inputs.calendar:
        raise ValueError("the size decision was made for another calendar")
    reference = decision.reference
    if reference is None:
        return decision.outcome
    formations = formation_dates_for(inputs.calendar)
    missing = [f for f in formations if f not in inputs.members_by_formation]
    if missing:
        reason = f"no membership for {missing[0].date()}"
        return replace(decision.outcome, verdict="NOT_RUN_INPUT", reason=reason)
    last = formations[-1]
    months = expected_months(inputs.calendar, formations[0], last)
    critical = reference.critical(ALPHA)
    result = replace(decision.outcome)

    try:
        book_s, bench_s, held, unscorable = _schedules(inputs, formations)
        for schedule in (book_s, bench_s):
            _require_closing_marks(inputs.panel, schedule, last)
        book_trace: dict[pd.Timestamp, AccountStep] = {}
        bench_trace: dict[pd.Timestamp, AccountStep] = {}
        book = _leg(inputs, book_s, last, COST_RATE, book_trace)
        bench = _leg(inputs, bench_s, last, COST_RATE, bench_trace)
    except ValueError as exc:
        return replace(result, verdict="NOT_RUN_INPUT", reason=str(exc))
    result.carried_share = {
        "book": carried_shares(inputs.panel, book_s),
        "benchmark": carried_shares(inputs.panel, bench_s),
    }
    over = [
        (leg, year)
        for leg, shares in result.carried_share.items()
        for year, share in shares.items()
        if share > CARRIED_LIMIT
    ]
    if over:
        result.verdict = "NOT_RUN_INPUT"
        result.reason = f"carried months above 2 % in {over[0][0]} {over[0][1]}"
        return result
    active = book - bench
    if not active.index.to_period("M").equals(months):
        result.verdict = "NOT_RUN_INPUT"
        result.reason = "account months differ from the calendar preflight"
        return result
    result.accounts = {
        "book": _summary(book, book_s, book_trace),
        "benchmark": _summary(bench, bench_s, bench_trace),
    }
    result.holdings_per_formation = held
    result.unscorable_per_formation = unscorable
    result.accounts["book"].sources = _sources(inputs.panel, book_s, last)
    result.accounts["benchmark"].sources = _sources(inputs.panel, bench_s, last)
    result.last_close_fallbacks = sorted(
        {
            key
            for leg in result.accounts.values()
            for year in leg.sources.values()
            for key in year.fallbacks
        }
    )

    values = active.to_numpy()
    try:
        observed = fixed_b_test(values, reference)
    except UndefinedTestError as exc:
        result.verdict = "UNDEFINED_TEST"
        result.reason = str(exc)
        return result
    result.p_value = observed.p
    result.t_statistic = observed.t
    result.active_skewness = float(stats.skew(values))
    result.p_bonferroni_3_passes = result.p_value < ALPHA / 3
    result.active_mean_annual = 12.0 * observed.mean
    result.upper_bound_annual = 12.0 * (observed.mean + critical * observed.se)
    result.tracking_error_annual = float(active.std(ddof=1) * np.sqrt(12.0))
    result.information_ratio = result.active_mean_annual / result.tracking_error_annual
    slope, intercept = np.polyfit(bench.to_numpy(), values, 1)
    result.active_beta = float(slope)
    result.active_alpha_annual = float(12.0 * intercept)

    _, tail = split_panel_holdout(
        book.to_frame(), holdout_fraction=0.2, min_holdout_bars=12, min_search_bars=12
    )
    result.sharpes = {
        "book_window": sharpe_ratio(book) * _MONTHLY_SHARPE,
        "book_holdout": sharpe_ratio(book.loc[tail.index]) * _MONTHLY_SHARPE,
        "benchmark_holdout": sharpe_ratio(bench.loc[tail.index]) * _MONTHLY_SHARPE,
    }
    result.gate_conditions = {
        "dsr_ok_at_n1": result.sharpes["book_window"] > 0.0,
        "holdout_ok": result.sharpes["book_holdout"] > 0.0,
        "beats_buy_and_hold_ok": result.sharpes["book_holdout"]
        > result.sharpes["benchmark_holdout"],
    }
    result.cost_sensitivity = {
        str(cost): float(
            (_leg(inputs, book_s, last, cost) - _leg(inputs, bench_s, last, cost)).mean() * 12.0
        )
        for cost in SENSITIVITY_COSTS
    }
    if result.p_value >= ALPHA:
        result.verdict = "NULL"
    elif all(result.gate_conditions.values()):
        result.verdict = "LEAD"
    else:
        result.verdict = "TEST_ONLY"
    return result
