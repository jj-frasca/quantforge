"""ADR-449 §2: pick one price source per name for a cohort window, by coverage, never by values.

Notes:
    Sources are never joined. A source is one adjusted-close basis; ``net_value`` uses only its
    entry and last available close, so a later uniform restatement does not change the ratio.
"""

from collections.abc import Mapping, Sequence
from typing import Any

IDENTITY_TOLERANCE = 1.02
MAX_CASH_SELECTED = 2
MAX_CASH_ELIGIBLE = 5

Aligned = list[float | None]
Series = Sequence[float | None]


class UnevaluableError(RuntimeError):
    """The window source failed and custody does not show the name had stopped trading."""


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


def identity_ok(reference: Series, other: Series) -> bool:
    ratios = [
        o / r for r, o in zip(reference, other, strict=True) if r is not None and o is not None
    ]
    return bool(ratios) and max(ratios) / min(ratios) <= IDENTITY_TOLERANCE


def choose(
    window: Series | None,
    custody: Sequence[Series | None],
    *,
    window_failed: bool = False,
    custody_last_label: int | None = None,
) -> Series | None:
    """Return the chosen source, or None for cash from entry.

    ``custody`` is in fetch order; ``custody_last_label`` is the last label index covered by the
    latest custody file, used only when the window fetch failed for this name.
    """
    held = [c for c in custody if c is not None]
    reference = held[0] if held else None
    if window_failed:
        if reference is None or custody_last_label is None:
            raise UnevaluableError("window failed and no custody rows")
        if max(_last(c) for c in held) >= custody_last_label:
            raise UnevaluableError("window failed for a name custody shows still trading")
        window = None
    candidates: list[Series] = []
    if window is not None and (reference is None or identity_ok(reference, window)):
        candidates.append(window)
    candidates.extend(c for c in reversed(held) if identity_ok(reference or c, c))
    if not candidates:
        return None
    best = max(_last(c) for c in candidates)
    return next(c for c in candidates if _last(c) == best)


def cohort_unevaluable(*, cash_selected: int, cash_eligible: int) -> bool:
    return cash_selected > MAX_CASH_SELECTED or cash_eligible > MAX_CASH_ELIGIBLE
