"""Annual buy-and-hold equal-weight account pre-registered by ADR-454 §1 and §5.

Equal weight at each formation close, drift (no rebalancing) until the next one. Used for both the
GP top-quintile book and the equal-weight universe benchmark, so the two legs share one account.
"""

import itertools
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class TerminalEvent:
    """A dated, issuer-verified end of trading: the security's last close, plus the vendor
    delisting return if one exists (``None`` = sold at the last close, flagged)."""

    last_close: pd.Timestamp
    delisting_return: float | None


def _validate(
    prices: pd.DataFrame,
    formations: Sequence[tuple[pd.Timestamp, Sequence[str]]],
    cost_rate: float,
    terminal_events: Mapping[str, TerminalEvent],
) -> None:
    if not cost_rate >= 0.0 or not np.isfinite(cost_rate):
        raise ValueError("cost_rate must be finite and >= 0")
    if not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("price index must be unique and ascending")
    if not formations:
        raise ValueError("at least one formation is required")
    dates = [date for date, _ in formations]
    if any(later <= earlier for earlier, later in itertools.pairwise(dates)):
        raise ValueError("formation dates must be strictly ascending")
    for date, symbols in formations:
        if date not in prices.index:
            raise ValueError(f"formation date {date} is not a price date")
        if not symbols or len(set(symbols)) != len(symbols):
            raise ValueError("a formation needs at least one name and no duplicates")
        missing = [s for s in symbols if s not in prices.columns]
        if missing:
            raise ValueError(f"formation names without price columns: {missing}")
        at_date = prices.loc[date, list(symbols)]
        if at_date.isna().any() or (at_date <= 0).any():
            raise ValueError(f"formation names need a positive price on {date}")
    for symbol, event in terminal_events.items():
        if (
            symbol in prices.columns
            and prices.loc[prices.index > event.last_close, symbol].notna().any()
        ):
            raise ValueError(f"{symbol} has a price after its terminal event")


@dataclass(frozen=True)
class AccountStep:
    """One close. Total turnover includes forced transactions before any rebalance."""

    gross: float
    forced_turnover: float
    total_turnover: float


def annual_buy_and_hold_returns(
    prices: pd.DataFrame,
    formations: Sequence[tuple[pd.Timestamp, Sequence[str]]],
    *,
    cost_rate: float,
    terminal_events: Mapping[str, TerminalEvent] | None = None,
    trace: dict[pd.Timestamp, AccountStep] | None = None,
) -> pd.Series:
    """Daily net returns from the first formation close to the last price date.

    Costs are ``cost_rate`` per unit of one-way turnover, deducted on the day incurred. A held
    name whose price disappears must have a ``TerminalEvent`` dated at its last close; any
    other missing close refuses. It earns its delisting return that day (0 if none, i.e. sold
    at its last close), then its value is reinvested pro rata in the remaining holdings at that
    close, charged as a forced sale. With nothing left to hold, the account is cash.
    """
    events = dict(terminal_events or {})
    _validate(prices, formations, cost_rate, events)
    schedule = {date: list(symbols) for date, symbols in formations}
    start = formations[0][0]
    days = prices.index[prices.index >= start]
    weights: dict[str, float] = {}
    previous: pd.Series | None = None
    last_day: pd.Timestamp | None = None
    out = np.empty(len(days))
    for n, day in enumerate(days):
        today = prices.loc[day]
        gross = 0.0
        delisted: list[str] = []
        if previous is not None and weights:
            asset_returns: dict[str, float] = {}
            for symbol in weights:
                if np.isnan(today[symbol]):
                    event = events.get(symbol)
                    if event is None or event.last_close != last_day:
                        raise ValueError(f"unexplained missing close for {symbol} on {day}")
                    asset_returns[symbol] = event.delisting_return or 0.0
                    delisted.append(symbol)
                else:
                    asset_returns[symbol] = float(today[symbol] / previous[symbol] - 1.0)
            gross = sum(weights[s] * asset_returns[s] for s in weights)
            growth = 1.0 + gross
            if not growth > 0.0:
                raise ValueError("account wealth must stay positive")
            weights = {s: weights[s] * (1.0 + asset_returns[s]) / growth for s in weights}
        turnover = 0.0
        if delisted:
            freed = sum(weights.pop(s) for s in delisted)
            remaining = sum(weights.values())
            turnover += freed
            if remaining > 0.0:
                weights = {s: w * (1.0 + freed / remaining) for s, w in weights.items()}
                turnover += freed
        forced = turnover
        if day in schedule:
            target = {s: 1.0 / len(schedule[day]) for s in schedule[day]}
            names = set(target) | set(weights)
            turnover += sum(abs(target.get(s, 0.0) - weights.get(s, 0.0)) for s in names)
            weights = target
        out[n] = gross - turnover * cost_rate
        if trace is not None:
            trace[day] = AccountStep(float(gross), float(forced), float(turnover))
        previous = today
        last_day = day
    return pd.Series(out, index=days, name="net_return")
