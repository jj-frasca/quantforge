"""ADR-449 §2: pick one price source per name for a cohort window, by coverage, never by values.

Notes:
    Sources are never joined. A source is one adjusted-close basis; ``net_value`` uses only its
    entry and last available close, so a later uniform restatement does not change the ratio.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

IDENTITY_TOLERANCE = 1.02
MAX_CASH_SELECTED = 2
MAX_CASH_ELIGIBLE = 5

Aligned = list[float | None]
Series = Sequence[float | None]


@dataclass(frozen=True)
class Choice:
    """The source used for one name: ``kind`` is window, custody, stale-custody or cash-from-entry."""

    series: Series | None
    kind: str
    last_label: int | None


def _price(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    out = float(value)
    return None if out != out else out


def align(rows: Sequence[Mapping[str, Any]], labels: Sequence[str]) -> Aligned | None:
    """Adjusted closes in label order, padded with None; None when the source is unusable."""
    position = {label: i for i, label in enumerate(labels)}
    out: Aligned = [None] * len(labels)
    for row in rows:
        index = position.get(str(row["date"]))
        if index is None:
            return None
        price = _price(row.get("adj_close"))
        if price is not None and price <= 0:
            return None
        out[index] = price
    if not out or out[0] is None:
        return None
    return out


def _last(series: Series) -> int:
    return max(i for i, v in enumerate(series) if v is not None)


def identity_spread(reference: Series, other: Series) -> float | None:
    """max/min of other/reference over shared labels; None when no label is shared."""
    ratios = [
        o / r for r, o in zip(reference, other, strict=True) if r is not None and o is not None
    ]
    return max(ratios) / min(ratios) if ratios else None


def identity_ok(reference: Series, other: Series) -> bool:
    spread = identity_spread(reference, other)
    return spread is not None and spread <= IDENTITY_TOLERANCE


def _best(candidates: list[Series]) -> Series:
    top = max(_last(c) for c in candidates)
    return next(c for c in candidates if _last(c) == top)


def choose(
    window: Series | None,
    custody: Sequence[Series | None],
    *,
    window_failed: bool = False,
    custody_last_label: int | None = None,
) -> Choice:
    """Pick one source by coverage (ADR-449 §2, ADR-450 §4); never by price values.

    ``custody`` is in week order. ``custody_last_label`` is the last label present in any name's
    rows in the latest usable custody file; a failed-window name reaching it is stale custody.
    """
    held = [c for c in custody if c is not None]
    valid = [c for c in reversed(held) if identity_ok(held[0], c)] if held else []
    if window_failed:
        if not valid:
            return Choice(None, "cash-from-entry", None)
        series = _best(valid)
        live = custody_last_label is None or _last(series) >= custody_last_label
        return Choice(series, "stale-custody" if live else "custody", _last(series))
    candidates: list[Series] = []
    if window is not None and (not held or identity_ok(held[0], window)):
        candidates.append(window)
    candidates.extend(valid)
    if not candidates:
        return Choice(None, "cash-from-entry", None)
    series = _best(candidates)
    if series is window:
        return Choice(series, "window", _last(series))
    live = custody_last_label is not None and _last(series) >= custody_last_label
    return Choice(series, "stale-custody" if live else "custody", _last(series))


def cohort_unevaluable(*, cash_selected: int, cash_eligible: int) -> bool:
    return cash_selected > MAX_CASH_SELECTED or cash_eligible > MAX_CASH_ELIGIBLE
