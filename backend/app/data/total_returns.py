"""Gross return per class between consecutive month-end marks, with every input's gaps flagged (ADR-479)."""

from collections.abc import Mapping, Set
from dataclasses import dataclass


@dataclass(frozen=True)
class Ending:
    """ADR-478's value per share at ``month``; None when a leg is unpriced."""

    month: str
    value: float | None
    lower_bound: bool
    months_after_effective: int


@dataclass(frozen=True)
class Step:
    class_key: str
    after: str
    by: str
    months: int
    gross: float | None
    split: float
    separation: float | None
    dividends: float
    ending: bool
    flags: tuple[str, ...]


def _index(month: str) -> int:
    return int(month[:4]) * 12 + int(month[5:]) - 1


def _month(index: int) -> str:
    return f"{index // 12}-{index % 12 + 1:02d}"


def monthly_dividends(quarters: Mapping[str, float]) -> dict[str, float]:
    """Each quarter's dividend spread evenly over its three months (ADR-477 rule 6)."""
    spread: dict[str, float] = {}
    for quarter_end, amount in quarters.items():
        end = _index(quarter_end)
        for i in range(end - 2, end + 1):
            spread[_month(i)] = spread.get(_month(i), 0.0) + amount / 3
    return spread


def class_steps(
    class_key: str,
    marks: Mapping[str, float],
    splits: Mapping[str, float],
    unconfirmed: Set[str],
    separations: Mapping[str, float | None],
    quarters: Mapping[str, float],
    review_quarters: Set[str],
    large_moves: Set[str],
    ending: Ending | None = None,
) -> list[Step]:
    """Every step of one class; the mappings are keyed by a step's ``by`` month or a quarter end.

    Notes:
        ``quarters`` are on the class's final share basis, so a step's dividends are multiplied by
        every split ratio after its ``after`` month. Flags are reported, never resolved.
    """
    paid = monthly_dividends({q: d for q, d in quarters.items() if q not in review_quarters})
    held_back = set(monthly_dividends(dict.fromkeys(review_quarters, 0.0)))
    path = sorted(marks)
    ends = [*path[1:], ending.month] if ending else path[1:]
    steps = []
    for after, by in zip(path, ends, strict=False):
        last = ending is not None and by == ending.month and after == path[-1]
        span = range(_index(after) + 1, _index(by) + 1)
        basis = 1.0
        for month, ratio in splits.items():
            if month > after:
                basis *= ratio
        dividends = sum(paid.get(_month(i), 0.0) for i in span) * basis
        flags = []
        if len(span) > 1 and not last:
            flags.append("gap")
        split = 1.0 if last else splits.get(by, 1.0)
        separation = None if last else separations.get(by, 0.0)
        if not last and by in unconfirmed:
            flags.append("split unconfirmed")
        if not last and by in large_moves and by not in splits and by not in separations:
            flags.append("large move")
        if any(_month(i) in held_back for i in span):
            flags.append("dividend under review")
        if last:
            assert ending is not None
            end_value = ending.value
            if ending.lower_bound:
                flags.append("ending lower bound")
            if ending.months_after_effective:
                flags.append("ending after effective month")
            if end_value is None:
                flags.append("ending unpriced")
            gross = None if end_value is None else (end_value + dividends) / marks[after] - 1
        elif separation is None:
            flags.append("separation unpriced")
            gross = None
        else:
            gross = (marks[by] * split + dividends + separation) / marks[after] - 1
        steps.append(
            Step(
                class_key,
                after,
                by,
                len(span),
                gross,
                split,
                0.0 if last else separation,
                dividends,
                last,
                tuple(flags),
            )
        )
    return steps
