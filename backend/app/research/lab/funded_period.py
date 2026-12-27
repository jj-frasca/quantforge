"""One funded holding period with dated rebalances and explicit liquidation (ADR-515)."""

from dataclasses import dataclass
from math import isfinite

import numpy as np
import pandas as pd

from app.research.lab.funded_returns import after_costs


@dataclass(frozen=True)
class FundedStep:
    """Amounts per initial dollar, except exposure (fraction of post-trade wealth)."""

    opening: float
    turnover: float
    fee: float
    invested: float
    cash: float
    exposure: float
    close: float


@dataclass(frozen=True)
class FundedPeriod:
    """Turnover and fees include the final sale, which follows the last step."""

    steps: tuple[FundedStep, ...]
    sale: float
    sale_fee: float
    gross_return: float
    net_return: float
    turnover: float
    fees: float
    max_drawdown: float


def funded_period(
    targets: pd.DataFrame, returns: pd.DataFrame, cash_returns: pd.Series, *, cost: float
) -> FundedPeriod:
    """Trade at each opening, earn the following interval and finish in cash.

    Targets are indexed by openings. Asset and cash returns are indexed by closes.
    The caller supplies the expected sessions and point-in-time target decisions.
    Normalize rounding excess up to 1e-14 above full investment. Gross uses the
    same decisions with zero fees.
    """
    starts, ends = targets.index, returns.index
    if (
        targets.empty
        or not isinstance(starts, (pd.DatetimeIndex, pd.PeriodIndex))
        or not isinstance(ends, type(starts))
        or not starts.is_unique
        or not ends.is_unique
        or not starts.is_monotonic_increasing
        or not ends.is_monotonic_increasing
        or not starts[1:].equals(ends[:-1])
        or len(starts) != len(ends)
        or not starts[0] < ends[0]
        or not cash_returns.index.equals(ends)
    ):
        raise ValueError("each opening must precede its close and align with the previous close")
    return scheduled_period(
        targets,
        returns,
        cash_returns,
        calendar=starts[:1].append(ends),
        rebalances=starts,
        cost=cost,
    )


def scheduled_period(
    targets: pd.DataFrame,
    returns: pd.DataFrame,
    cash_returns: pd.Series,
    *,
    calendar: pd.Index,
    rebalances: pd.Index,
    cost: float,
) -> FundedPeriod:
    """Trade on declared openings and mark at every close (ADR-516).

    Calendar includes the initial opening followed by each close. Rebalances
    include that opening but exclude the final sale. An explicit zero target
    sells to cash. Between decisions, units drift without a trade.
    """
    if (
        not isinstance(calendar, (pd.DatetimeIndex, pd.PeriodIndex))
        or len(calendar) < 2
        or not calendar.is_unique
        or not calendar.is_monotonic_increasing
        or not calendar[1:].equals(returns.index)
        or not calendar[1:].equals(cash_returns.index)
    ):
        raise ValueError("calendar must contain the opening and every close in order")
    if (
        not isinstance(rebalances, type(calendar))
        or not rebalances.is_unique
        or not rebalances.is_monotonic_increasing
        or not rebalances[:1].equals(calendar[:1])
        or not rebalances.isin(calendar[:-1]).all()
        or not rebalances.equals(targets.index)
    ):
        raise ValueError("schedule must include the first opening and match all target dates")
    if not targets.columns.is_unique or not targets.columns.equals(returns.columns):
        raise ValueError("asset columns must be unique and aligned")
    if not 0 <= cost < 1:
        raise ValueError("cost must be in [0, 1)")
    weights = targets.to_numpy(dtype=float, copy=True)
    exposure = weights.sum(axis=1)
    if not np.isfinite(weights).all() or (weights < 0).any() or (exposure > 1 + 1e-14).any():
        raise ValueError("targets must be finite, long-only and unlevered")
    # Equal-weight sums can exceed one by machine rounding.
    weights /= np.maximum(1.0, exposure[:, None])
    rates = cash_returns.to_numpy(dtype=float)
    gains = returns.to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(rates).all() or rates.min() < -1:
        raise ValueError("cash returns must be finite and at least -100%")

    steps = []
    held = np.zeros(weights.shape[1])
    nav = gross = 1.0
    marks = [nav]
    cash = gross_cash = 1.0
    gross_held = np.zeros_like(held)
    decisions = rebalances.get_indexer(calendar[:-1])
    for decision, raw, rate in zip(decisions, gains, rates, strict=True):
        if nav == 0:
            raise ValueError("cannot rebalance after total loss")
        if decision == -1:
            allocation = held
            left, turnover = 1.0, 0.0
            risky = float(held.sum()) / nav
        else:
            target = weights[decision]
            left = after_costs(held / nav, target, cost)
            allocation = nav * left * target
            turnover = float(np.abs(allocation - held).sum())
            risky = min(1.0, float(target.sum()))
            cash = nav * left * (1 - risky)
            gross_held = gross * target
            gross_cash = gross * (1 - risky)
        gain = np.where((allocation > 0) | (gross_held > 0), raw, 0.0)
        if not np.isfinite(gain).all() or gain.min() < -1:
            raise ValueError("held asset returns must be finite and at least -100%")
        held = allocation * (1 + gain)
        closing = float(held.sum() + cash * (1 + rate))
        gross_held *= 1 + gain
        gross_cash *= 1 + rate
        gross = float(gross_held.sum() + gross_cash)
        if not isfinite(closing) or not isfinite(gross):
            raise ValueError("account wealth must remain finite")
        steps.append(
            FundedStep(
                nav, turnover, turnover * cost, float(allocation.sum()), cash, risky, closing
            )
        )
        marks.extend((nav * left, closing))
        cash *= 1 + rate
        nav = closing

    sale = float(held.sum())
    final = nav - sale * cost
    marks.append(final)
    turnover = sum(step.turnover for step in steps) + sale
    return FundedPeriod(
        steps=tuple(steps),
        sale=sale,
        sale_fee=sale * cost,
        gross_return=gross - 1,
        net_return=final - 1,
        turnover=turnover,
        fees=turnover * cost,
        max_drawdown=float((np.asarray(marks) / np.maximum.accumulate(marks) - 1).min()),
    )
