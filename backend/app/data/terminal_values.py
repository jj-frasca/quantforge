"""What holders of a class received when it ended, valued at a month-end (ADR-478)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from fractions import Fraction

from app.data.fund_mark_panel import Alias, Observation
from app.data.fund_schedules import admit_mark

# The effective month and the two after it: fund rows price a leg only this close to the event.
OUTSIDE_MONTHS = 3


@dataclass(frozen=True)
class Leg:
    """``ratio`` shares of the class printed as ``issuer`` (or an alias) per target share."""

    issuer: str
    ratio: Fraction
    share_class: str = ""
    aliases: tuple[str, ...] = ()
    depositary: bool = False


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
    outside: tuple[str, ...] = ()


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


def outside_window(effective: date) -> tuple[str, ...]:
    first = effective.year * 12 + effective.month - 1
    return tuple(f"{m // 12}-{m % 12 + 1:02d}" for m in range(first, first + OUTSIDE_MONTHS))


def outside_price(rows: Sequence[Observation], leg: Leg) -> float | None:
    """The price two fund families admit for ``leg`` in one month's neighbour-bound rows.

    Notes:
        Depositary shares are never priced: schedules print them and the ordinary shares under
        one name. A bare row stands for the leg's letter only if no other letter is printed.
    """
    if leg.depositary:
        return None
    named = [o for o in rows if o.issuer in (leg.issuer, *leg.aliases)]
    if leg.share_class:
        letters = {o.share_class for o in named} - {""}
        bare_ok = letters <= {leg.share_class}
        named = [
            o for o in named if o.share_class == leg.share_class or (bare_ok and not o.share_class)
        ]
    return admit_mark([(o.family, o.implied) for o in named]).price


def terminal_value(
    terminal: Terminal,
    aliases: Sequence[Alias],
    marks: Mapping[str, Mapping[str, float]],
    outside: Mapping[Leg, Mapping[str, float]] | None = None,
) -> TerminalValue:
    """Cash plus every leg at the first month-end on or after the effective month where all have marks.

    Notes:
        Cash earns nothing until that month-end. A leg whose class has no such mark is listed
        in ``unpriced`` and the amount is None: no price is assumed. Legs are never valued in
        different months; with no common month every leg is unpriced. ``outside`` holds fund-row
        prices per leg; they count only in ``outside_window`` months where the panel has no mark.
    """
    start = f"{terminal.effective:%Y-%m}"
    window = outside_window(terminal.effective)
    lower = bool(terminal.contingent)
    keys = [receiving_class(leg.issuer, start, aliases, leg.share_class) for leg in terminal.legs]
    prices: list[dict[str, tuple[float, bool]]] = []
    for leg, k in zip(terminal.legs, keys, strict=True):
        rows = (outside or {}).get(leg, {})
        found = {m: (p, True) for m, p in rows.items() if m in window}
        found |= {m: (p, False) for m, p in marks.get(k or "", {}).items() if m >= start}
        prices.append(found)
    months = [set(found) for found in prices]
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
        float(leg.ratio) * found[month][0] for leg, found in zip(terminal.legs, prices, strict=True)
    )
    used = tuple(
        leg.issuer for leg, found in zip(terminal.legs, prices, strict=True) if found[month][1]
    )
    return TerminalValue(month, amount, (), lower, used)
