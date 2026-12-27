"""Single-class gross cash distributions on an unadjusted share basis (ADR-520)."""

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, Inexact, localcontext
from itertools import pairwise

ZERO = Decimal(0)


@dataclass(frozen=True)
class CashDividend:
    """Use the exchange ex-date and actual credit date, independently verified."""

    event_id: str
    share_class: str
    kind: str
    ex: date
    record: date
    payable: date
    credited: date | None
    per_share: Decimal


@dataclass(frozen=True)
class DividendMark:
    """Earned and received are flows. Overdue is part of the closing receivable."""

    session: date
    earned: Decimal
    received: Decimal
    receivable: Decimal
    overdue: Decimal


def dividend_ledger(
    share_class: str,
    calendar: Sequence[date],
    positions: Mapping[date, Decimal],
    events: Iterable[CashDividend],
    *,
    opening_claim: Decimal = ZERO,
) -> tuple[DividendMark, ...]:
    """Attribute income to prior closing units and transfer claims only on credit.

    Input sessions must be independently verified. The caller supplies all
    events on the same share basis, with no splits or due bills. The first
    session anchors holdings, so earlier claims are outside this account.
    This cannot be added to adjusted returns or used to infer opening cash.
    """
    dates = tuple(calendar)
    if not opening_claim.is_zero():
        raise ValueError("opening claims are unsupported")
    if not dates or any(a >= b for a, b in pairwise(dates)) or tuple(positions) != dates:
        raise ValueError("positions must match the ordered session calendar")
    if not share_class.strip() or any(not n.is_finite() or n < 0 for n in positions.values()):
        raise ValueError("a share class and finite nonnegative units are required")

    previous = {b: positions[a] for a, b in pairwise(dates)}
    by_date: dict[date, list[CashDividend]] = defaultdict(list)
    seen = set()
    for event in events:
        if not event.event_id.strip() or event.event_id in seen:
            raise ValueError("event identity must be present and unique")
        if event.kind != "ordinary_usd" or event.share_class != share_class:
            raise ValueError("only same-class ordinary USD dividends are supported")
        if not event.per_share.is_finite() or event.per_share <= 0:
            raise ValueError("expected a positive finite gross amount per share")
        if (
            event.ex not in previous
            or not event.ex <= event.record <= event.payable
            or (event.credited is not None and event.credited < event.payable)
        ):
            raise ValueError("invalid dividend dates or missing prior close")
        seen.add(event.event_id)
        by_date[event.ex].append(event)

    outstanding: dict[CashDividend, Decimal] = {}
    marks = []
    with localcontext() as ctx:
        ctx.traps[Inexact] = True
        for day in dates:
            earned = received = overdue = ZERO
            for event in by_date[day]:
                amount = previous[day] * event.per_share
                earned += amount
                outstanding[event] = amount
            for event, amount in list(outstanding.items()):
                if event.credited is not None and event.credited <= day:
                    received += outstanding.pop(event)
                elif event.payable < day:
                    overdue += amount
            marks.append(
                DividendMark(day, earned, received, sum(outstanding.values(), ZERO), overdue)
            )
    return tuple(marks)
