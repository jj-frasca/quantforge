"""What holders of a class received when it ended, valued at a month-end (ADR-478)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from fractions import Fraction

from app.data.fund_mark_panel import Alias


@dataclass(frozen=True)
class Leg:
    """``ratio`` shares of the class printed as ``issuer`` per target share."""

    issuer: str
    ratio: Fraction
    share_class: str = ""


@dataclass(frozen=True)
class Terminal:
    class_key: str
    effective: date
    cash: Fraction
    legs: tuple[Leg, ...]


@dataclass(frozen=True)
class TerminalValue:
    """``amount`` per target share at ``month``'s end, or None if a leg has no mark."""

    month: str
    amount: float | None
    unpriced: tuple[str, ...]


def receiving_class(
    issuer: str, month: str, aliases: Sequence[Alias], share_class: str = ""
) -> str | None:
    """The class key that had this printed name (and class letter) in ``month``, if only one."""
    named = [a for a in aliases if a.issuer == issuer and a.first <= month <= a.last]
    if share_class:
        exact = [a for a in named if a.share_class == share_class]
        named = exact or [a for a in named if not a.share_class]
    elif any(not a.share_class for a in named):
        named = [a for a in named if not a.share_class]
    keys = {a.class_key for a in named}
    if len(keys) > 1:
        raise ValueError(f"{issuer!r} names two classes in {month}: {sorted(keys)}")
    return next(iter(keys), None)


def terminal_value(
    terminal: Terminal, aliases: Sequence[Alias], marks: Mapping[str, Mapping[str, float]]
) -> TerminalValue:
    """Cash plus each leg at the received class's first mark on or after the effective month.

    Notes:
        Cash earns nothing until that month-end. A leg whose class has no such mark is listed
        in ``unpriced`` and the amount is None: no price is assumed.
    """
    start = f"{terminal.effective:%Y-%m}"
    month, amount, unpriced = start, float(terminal.cash), []
    for leg in terminal.legs:
        key = receiving_class(leg.issuer, start, aliases, leg.share_class)
        later = sorted(m for m in marks.get(key or "", {}) if m >= start)
        if key is None or not later:
            unpriced.append(leg.issuer)
            continue
        month = max(month, later[0])
        amount += float(leg.ratio) * marks[key][later[0]]
    if unpriced:
        return TerminalValue(month, None, tuple(unpriced))
    return TerminalValue(month, amount, ())
