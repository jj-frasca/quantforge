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
    contingent: str = ""


@dataclass(frozen=True)
class TerminalValue:
    """``amount`` per target share at ``month``'s end, or None if a leg has no mark.

    Notes:
        ``lower_bound`` means a contingent right was valued at zero, so holders got at least this.
    """

    month: str
    amount: float | None
    unpriced: tuple[str, ...]
    lower_bound: bool = False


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
    """Cash plus every leg at the first month-end on or after the effective month where all have marks.

    Notes:
        Cash earns nothing until that month-end. A leg whose class has no such mark is listed
        in ``unpriced`` and the amount is None: no price is assumed. Legs are never valued in
        different months; with no common month every leg is unpriced.
    """
    start = f"{terminal.effective:%Y-%m}"
    lower = bool(terminal.contingent)
    keys = [receiving_class(leg.issuer, start, aliases, leg.share_class) for leg in terminal.legs]
    months = [{m for m in marks.get(k or "", {}) if m >= start} for k in keys]
    missing = tuple(
        leg.issuer for leg, found in zip(terminal.legs, months, strict=True) if not found
    )
    if missing:
        return TerminalValue(start, None, missing, lower)
    common = sorted(set.intersection(*months)) if months else [start]
    if not common:
        return TerminalValue(start, None, tuple(leg.issuer for leg in terminal.legs), lower)
    month = common[0]
    amount = float(terminal.cash) + sum(
        float(leg.ratio) * marks[k or ""][month] for leg, k in zip(terminal.legs, keys, strict=True)
    )
    return TerminalValue(month, amount, (), lower)
