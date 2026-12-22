"""ADR-479 steps as the monthly price panel and terminal events ADR-454's account reads (ADR-480 §2)."""

from collections.abc import Callable, Mapping, Sequence, Set
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from app.data.total_returns import Step
from app.research.cross_sectional.preregistered_account import TerminalEvent


def _index(month: str) -> int:
    return int(month[:4]) * 12 + int(month[5:]) - 1


def _month(index: int) -> str:
    return f"{index // 12}-{index % 12 + 1:02d}"


def month_end(month: str) -> pd.Timestamp:
    return pd.Timestamp(f"{month}-01") + pd.offsets.MonthEnd(0)


def _year_end(index: int) -> int:
    """The June-year a month is held in: July 2012 to June 2013 is 2013."""
    return index // 12 + (1 if index % 12 >= 6 else 0)


@dataclass
class Panel:
    """``prices``: a total-return index per class, one row per month-end.

    ``carried`` counts months held flat inside a multi-month step, by (class, June-year);
    ``carried_marks`` holds each (class, month-end) whose price is one of those flat values, not a
    mark; ``fallbacks`` lists classes sold at their last mark (ADR-480 §2.5(b)).
    """

    prices: pd.DataFrame
    events: dict[str, TerminalEvent] = field(default_factory=dict)
    carried: dict[tuple[str, int], int] = field(default_factory=dict)
    carried_marks: set[tuple[str, pd.Timestamp]] = field(default_factory=set)
    fallbacks: list[str] = field(default_factory=list)
    # Sparse source occurrences by class and June-ending year, separate from carry duration.
    booked_flags: dict[tuple[str, int], list[str]] = field(default_factory=dict)
    fallback_flags: dict[tuple[str, int], list[str]] = field(default_factory=dict)


def _closes(sessions: pd.DatetimeIndex | None) -> Callable[[str], pd.Timestamp]:
    if sessions is None:
        return month_end
    last = pd.Series(sessions, index=sessions.strftime("%Y-%m")).groupby(level=0).max()

    def close(month: str) -> pd.Timestamp:
        if month not in last.index:
            raise ValueError(f"no session in {month}")
        return pd.Timestamp(last[month])

    return close


def total_return_panel(
    steps: Mapping[str, Sequence[Step]],
    sessions: pd.DatetimeIndex | None = None,
    pending_acquisitions: Set[str] = frozenset(),
) -> Panel:
    """Compound each class's steps from 1.0 at its first mark.

    Each month is dated at its last session in ``sessions`` (ADR-454's formation close is the last
    session on or before 30 June), or at the calendar month-end when none are given. A class in
    ``pending_acquisitions`` (ADR-478 pending, kind ``acquired``) has no ending step but falls back
    to its last mark, as an unpriced ending does.

    Notes:
        A gap is held flat and booked in its ``by`` month. An ending inside its June-year becomes a
        terminal event whose return is the ending step, booked in the valuation month. An ending
        that is unpriced or valued after that June falls back to the last mark, which is kept: the
        event there has no return, so the next month earns zero (ADR-454's fallback). A class with no ending gets no event, so a held missing price
        refuses in the account. A non-ending step without a return refuses here.
    """
    close = _closes(sessions)
    columns: dict[str, dict[int, float]] = {}
    panel = Panel(pd.DataFrame())
    for key, path in steps.items():
        values = {_index(path[0].after): 1.0}
        level, events = 1.0, list(path)
        ending = events.pop() if events and events[-1].ending else None
        if ending is None and key in pending_acquisitions:
            # The value is not settled, so the fallback applies (ADR-480 §2.5(b)).
            final = path[-1].by
            ending = Step(key, final, final, 0, None, 1.0, 0.0, 0.0, True, ())
        for step in events:
            if step.gross is None:
                raise ValueError(f"{key} {step.by}: a held step has no computed return")
            start, stop = _index(step.after), _index(step.by)
            if step.flags:
                panel.booked_flags.setdefault((key, _year_end(stop)), []).extend(step.flags)
            for i in range(start + 1, stop):
                values[i] = level
                panel.carried[key, _year_end(i)] = panel.carried.get((key, _year_end(i)), 0) + 1
                panel.carried_marks.add((key, close(_month(i))))
            level *= 1 + step.gross
            values[stop] = level
        if ending is not None:
            start, stop = _index(ending.after), _index(ending.by)
            if ending.gross is not None and stop <= _year_end(start + 1) * 12 + 5:
                if ending.flags:
                    panel.booked_flags.setdefault((key, _year_end(stop)), []).extend(ending.flags)
                for i in range(start + 1, stop):
                    values[i] = level
                    panel.carried_marks.add((key, close(_month(i))))
                    year = (key, _year_end(i))
                    panel.carried[year] = panel.carried.get(year, 0) + 1
                panel.events[key] = TerminalEvent(close(_month(stop - 1)), ending.gross)
            else:
                # Held through its last mark; ADR-454's no-return fallback then earns zero in the
                # next month and reinvests at its close, so no decision sees the later ending.
                panel.fallbacks.append(key)
                panel.events[key] = TerminalEvent(close(ending.after), None)
                year = (key, _year_end(start + 1))
                if ending.flags:
                    panel.fallback_flags[year] = list(ending.flags)
                panel.carried[year] = panel.carried.get(year, 0) + 1
        columns[key] = values
    first = min(min(v) for v in columns.values())
    last = max(max(v) for v in columns.values())
    index = pd.DatetimeIndex([close(_month(i)) for i in range(first, last + 1)])
    panel.prices = pd.DataFrame(
        {
            key: [values.get(i, np.nan) for i in range(first, last + 1)]
            for key, values in columns.items()
        },
        index=index,
    )
    return panel


def carried_shares(
    panel: Panel, formations: Sequence[tuple[pd.Timestamp, Sequence[str]]]
) -> dict[int, float]:
    """Carried over held member-months of one leg, per June-year (ADR-480 §2.6).

    Notes:
        A member is held in each month after the formation, through the next formation, in which it
        has a price, and in the month its terminal event falls due.
    """
    index = panel.prices.index
    shares: dict[int, float] = {}
    for n, (formation, names) in enumerate(formations):
        end = formations[n + 1][0] if n + 1 < len(formations) else index[-1]
        months = index[(index > formation) & (index <= end)]
        if months.empty:
            continue
        year = _year_end(months[0].year * 12 + months[0].month - 1)
        held = carried = 0
        for name in names:
            column = panel.prices[name].reindex(months)
            held += int(column.notna().sum())
            event = panel.events.get(name)
            if event is not None and formation <= event.last_close < end:
                held += 1
            carried += panel.carried.get((name, year), 0)
        shares[year] = carried / held if held else 0.0
    return shares
