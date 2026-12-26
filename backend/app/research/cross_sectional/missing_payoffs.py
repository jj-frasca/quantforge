"""Can holdings with an unknown final return change a buy-and-hold result? (ADR-513)

Weights are those at the purchase. Returns cover the whole holding period, dividends included.
"""

from collections.abc import Mapping
from math import isfinite

TOTAL_LOSS = -1.0


def _check_weights(weights: Mapping[str, float]) -> None:
    if not all(isfinite(w) and w >= 0.0 for w in weights.values()):
        raise ValueError("weights must be finite and not negative")
    if abs(sum(weights.values()) - 1.0) > 1e-9:
        raise ValueError("weights must add up to 1, missing holdings included")


def active_return_range(
    book: Mapping[str, float],
    benchmark: Mapping[str, float],
    known: Mapping[str, float],
    *,
    most: float,
) -> tuple[float, float]:
    """Lowest and highest book return less benchmark return.

    A name absent from `known` may return anything from a total loss to `most`. Its return is the
    same on both sides, so only the difference in weight matters.
    """
    _check_weights(book)
    _check_weights(benchmark)
    if not all(isfinite(r) and r >= TOTAL_LOSS for r in known.values()):
        raise ValueError("known returns must be finite and at least -100 %")
    if not isfinite(most) or most < 0.0:
        raise ValueError("the highest possible return must be finite and not negative")
    low = high = 0.0
    for name in sorted(book.keys() | benchmark.keys()):
        extra = book.get(name, 0.0) - benchmark.get(name, 0.0)
        ends = (known[name],) * 2 if name in known else (TOTAL_LOSS, most)
        low += min(extra * end for end in ends)
        high += max(extra * end for end in ends)
    return low, high


def decided_without_missing(
    book: Mapping[str, float],
    benchmark: Mapping[str, float],
    known: Mapping[str, float],
    hurdle: float,
    *,
    most: float,
) -> bool:
    """Whether the book beats the benchmark by more than `hurdle` whatever the missing returns are."""
    if not isfinite(hurdle):
        raise ValueError("the hurdle must be finite")
    return active_return_range(book, benchmark, known, most=most)[0] > hurdle


def tolerable_missing_weight(known_return: float, needed_return: float) -> float:
    """Largest part of the book that may be lost before the whole book falls to `needed_return`.

    `known_return` is the return of the holdings that have one.
    """
    if not all(isfinite(r) and r > TOTAL_LOSS for r in (known_return, needed_return)):
        raise ValueError("returns must be finite and above -100 %")
    return max(0.0, (known_return - needed_return) / (known_return - TOTAL_LOSS))
