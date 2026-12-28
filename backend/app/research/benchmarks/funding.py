"""Audit a declared raw-price position path against settled resources (ADR-521)."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, Inexact, localcontext

from app.research.benchmarks.dividends import ZERO, CashDividend, DividendMark, dividend_ledger


@dataclass(frozen=True)
class FundingMark:
    """Closing cash and settled units become usable at the next session."""

    dividend: DividendMark
    units: Decimal
    settled_units: Decimal
    cash: Decimal
    sale_claim: Decimal
    fee: Decimal
    equity: Decimal


def audit_funding(
    share_class: str,
    calendar: Sequence[date],
    prices: Mapping[date, Decimal],
    positions: Mapping[date, Decimal],
    settlements: Mapping[date, date | None],
    events: Iterable[CashDividend],
    initial_cash: Decimal,
    fee_rate: Decimal,
) -> tuple[FundingMark, ...]:
    """Start flat and audit one net closing trade per change in closing units.

    Supply raw USD closes, fractional fees per dollar, and a confirmed later
    session or None for every trade. A purchase reserves cash net of its
    matching payable immediately. No terminal sale or credit is inferred.
    """
    dates = tuple(calendar)
    if tuple(prices) != dates or any(not p.is_finite() or p <= 0 for p in prices.values()):
        raise ValueError("positive raw prices must cover the ordered calendar")
    if not initial_cash.is_finite() or initial_cash <= 0:
        raise ValueError("positive opening cash required")
    if not fee_rate.is_finite() or not ZERO <= fee_rate < 1:
        raise ValueError("fee rate must be in [0, 1)")
    dividends = dividend_ledger(share_class, dates, positions, events)
    sessions = set(dates)
    pending = dict(settlements)
    deliveries: dict[date, Decimal] = {}
    credits: dict[date, Decimal] = {}
    cash = initial_cash
    settled = claim = previous = ZERO
    marks = []
    with localcontext() as ctx:
        ctx.traps[Inexact] = True
        for dividend in dividends:
            day = dividend.session
            units = positions[day]
            change = units - previous
            amount = abs(change) * prices[day]
            fee = amount * fee_rate
            if change:
                if day not in pending:
                    raise ValueError(f"missing settlement instruction on {day}")
                due = pending.pop(day)
                if due is not None and (due <= day or (due <= dates[-1] and due not in sessions)):
                    raise ValueError("expected a later settlement session")
                if change > 0:
                    if amount + fee > cash:
                        raise ValueError(f"insufficient cash on {day}")
                    cash -= amount + fee
                    if due is not None:
                        deliveries[due] = deliveries.get(due, ZERO) + change
                else:
                    if -change > settled:
                        raise ValueError(f"insufficient settled units on {day}")
                    settled += change
                    proceeds = amount - fee
                    claim += proceeds
                    if due is not None:
                        credits[due] = credits.get(due, ZERO) + proceeds

            settled += deliveries.pop(day, ZERO)
            received = credits.pop(day, ZERO)
            claim -= received
            cash += received + dividend.received
            equity = cash + claim + dividend.receivable + units * prices[day]
            marks.append(FundingMark(dividend, units, settled, cash, claim, fee, equity))
            previous = units
    if pending:
        raise ValueError("settlement without a trade")
    return tuple(marks)
