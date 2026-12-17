"""Stock splits from the share counts in funds' schedules of investments (ADR-475)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import log
from statistics import median
from typing import Literal

MIN_COMMON = 50
MIN_FAMILIES = 2
SUPPORT_PER_DISSENT = 3
FACTOR_TOLERANCE = 0.1
UNCHANGED = 0.06

_WHOLE = (*range(2, 11), 15, 20, 25, 30, 50)
WHOLE_RATIOS = tuple(float(n) for n in _WHOLE) + tuple(1 / n for n in _WHOLE)
# A share issue together with a price fall can imitate these.
SMALL_RATIOS = (3 / 2, 4 / 3, 5 / 4)


@dataclass(frozen=True)
class Split:
    ratio: float
    status: Literal["accepted", "review"]
    families: tuple[str, ...]


def share_factors(
    earlier: Mapping[str, Sequence[float]], later: Mapping[str, Sequence[float]]
) -> dict[str, float]:
    """Each class's change in shares relative to the fund's median change.

    Values are the share counts of one family's rows for a class. Several rows come from several
    funds in one document and are paired by size.
    """
    changes = {
        key: [b / a for a, b in zip(sorted(rows), sorted(later[key]), strict=True)]
        for key, rows in earlier.items()
        if rows and len(later.get(key, ())) == len(rows)
    }
    if len(changes) < MIN_COMMON:
        return {}
    by_rank: dict[tuple[int, int], list[float]] = {}
    for values in changes.values():
        for rank, value in enumerate(values):
            by_rank.setdefault((len(values), rank), []).append(value)
    typical = {rank: median(values) for rank, values in by_rank.items()}
    return {
        key: median(v / typical[len(values), rank] for rank, v in enumerate(values))
        for key, values in changes.items()
    }


def find_split(factors: Mapping[str, float], price_change: float) -> Split | None:
    """The simple ratio that share counts and price agree on, if there is one.

    ``factors`` holds one share factor per fund family over a period that encloses the price change.
    """
    dissent = sum(abs(f - 1) < UNCHANGED for f in factors.values())
    found: list[tuple[float, Split]] = []
    for ratio in (*WHOLE_RATIOS, *SMALL_RATIOS):
        if abs(log(price_change * ratio)) >= 0.5 * abs(log(ratio)):
            continue
        near = {n: f for n, f in factors.items() if abs(log(f / ratio)) < FACTOR_TOLERANCE}
        if len(near) < max(MIN_FAMILIES, SUPPORT_PER_DISSENT * dissent):
            continue
        if 2 * len(near) <= len(factors):
            continue
        status: Literal["accepted", "review"] = "review" if ratio in SMALL_RATIOS else "accepted"
        distance = abs(log(median(near.values()) / ratio))
        found.append((distance, Split(ratio, status, tuple(sorted(near)))))
    return min(found, key=lambda item: item[0])[1] if found else None
