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
    path = FundingPath(share_class, prices, positions, settlements, tuple(events))
    result = []
    for mark in audit_portfolio_funding(calendar, [path], initial_cash, fee_rate):
        row = mark.holdings[0]
        result.append(
            FundingMark(
                row.dividend,
                row.units,
                row.settled_units,
                mark.cash,
                row.sale_claim,
                mark.fee,
                mark.equity,
            )
        )
    return tuple(result)


@dataclass(frozen=True)
class ForwardSplit:
    """Confirmed first session trading in new units, delivered before trading."""

    event_id: str
    share_class: str
    effective: date
    new_per_old: int


@dataclass(frozen=True)
class FundingPath:
    """Raw closes and actual closing units, including confirmed splits (ADR-526)."""

    share_class: str
    prices: Mapping[date, Decimal]
    positions: Mapping[date, Decimal]
    settlements: Mapping[date, date | None]
    events: tuple[CashDividend, ...] = ()
    splits: tuple[ForwardSplit, ...] = ()


@dataclass(frozen=True)
class HoldingMark:
    """One class's claims and flows, without an allocation of shared cash."""

    share_class: str
    dividend: DividendMark
    units: Decimal
    settled_units: Decimal
    value: Decimal
    sale_claim: Decimal
    purchase_cost: Decimal
    sale_credit: Decimal
    fee: Decimal


@dataclass(frozen=True)
class PortfolioFundingMark:
    session: date
    holdings: tuple[HoldingMark, ...]
    cash: Decimal
    fee: Decimal
    equity: Decimal


def _split_ratios(path: FundingPath, dates: tuple[date, ...]) -> dict[date, int]:
    """Keep each ordinary dividend on a constant basis across its ex-date."""
    if not path.splits:
        return {}
    if any(type(day) is not date for day in dates):
        raise ValueError("split funding requires date-only sessions")
    seen = {event.event_id for event in path.events}
    eligible = set(dates[1:]).difference(event.ex for event in path.events)
    ratios: dict[date, int] = {}
    for split in path.splits:
        if split.share_class != path.share_class:
            raise ValueError("split must match the share class")
        if split.event_id in seen:
            raise ValueError("split identity must be unique")
        if type(split.effective) is not date or split.effective not in eligible:
            raise ValueError("expected a unique nonopening split session without an ex-dividend")
        if type(split.new_per_old) is not int or split.new_per_old <= 1:
            raise ValueError("expected a whole forward split ratio above one")
        seen.add(split.event_id)
        eligible.remove(split.effective)
        ratios[split.effective] = split.new_per_old
    if any(not isinstance(key, str) or not key or key != key.strip() for key in seen):
        raise ValueError("split paths require nonempty unpadded event identities")
    return ratios


def _holding_marks(
    path: FundingPath, dates: tuple[date, ...], fee_rate: Decimal
) -> tuple[HoldingMark, ...]:
    share_class, prices, positions = path.share_class, path.prices, path.positions
    if tuple(prices) != dates or any(not p.is_finite() or p <= 0 for p in prices.values()):
        raise ValueError("positive raw prices must cover the ordered calendar")
    ratios = _split_ratios(path, dates)
    # Each ex-date uses prior raw units. Once earned, the claim is in dollars.
    dividends = dividend_ledger(share_class, dates, positions, path.events)
    sessions = set(dates)
    pending = dict(path.settlements)
    deliveries: dict[date, Decimal] = {}
    credits: dict[date, Decimal] = {}
    settled = claim = previous = ZERO
    marks = []
    with localcontext() as ctx:
        ctx.traps[Inexact] = True
        for dividend in dividends:
            day = dividend.session
            units = positions[day]
            if day in ratios:
                if settled != previous:
                    raise ValueError(f"unsettled purchase at split on {day}")
                previous *= ratios[day]
                if previous != previous.to_integral_value():
                    raise ValueError("fractional split delivery requires separate terms")
                settled = previous
            change = units - previous
            amount = abs(change) * prices[day]
            fee = amount * fee_rate
            purchase = ZERO
            if change:
                if day not in pending:
                    raise ValueError(f"missing settlement instruction on {day}")
                due = pending.pop(day)
                if due is not None and (due <= day or (due <= dates[-1] and due not in sessions)):
                    raise ValueError("expected a later settlement session")
                if change > 0:
                    purchase = amount + fee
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
            marks.append(
                HoldingMark(
                    share_class,
                    dividend,
                    units,
                    settled,
                    units * prices[day],
                    claim,
                    purchase,
                    received,
                    fee,
                )
            )
            previous = units
    if pending:
        raise ValueError("settlement without a trade")
    return tuple(marks)


def _sessions(
    calendar: Sequence[date], paths: Iterable[FundingPath], fee_rate: Decimal
) -> tuple[tuple[HoldingMark, ...], ...]:
    if not fee_rate.is_finite() or not ZERO <= fee_rate < 1:
        raise ValueError("fee rate must be in [0, 1)")
    dates = tuple(calendar)
    ordered = sorted(paths, key=lambda path: path.share_class)
    if not ordered or len({p.share_class.strip() for p in ordered}) != len(ordered):
        raise ValueError("expected one or more unique share classes")
    rows = [_holding_marks(path, dates, fee_rate) for path in ordered]
    return tuple(zip(*rows, strict=True))


def _purchases(rows: tuple[HoldingMark, ...]) -> Decimal:
    return sum((row.purchase_cost for row in rows), ZERO)


def _released(rows: tuple[HoldingMark, ...]) -> Decimal:
    return sum((row.sale_credit + row.dividend.received for row in rows), ZERO)


def minimum_opening_cash(
    calendar: Sequence[date], paths: Iterable[FundingPath], fee_rate: Decimal
) -> Decimal:
    """Retrospective requirement for fixed trades, never a sizing signal (ADR-525).

    A flat path needs zero, though the account audit requires positive capital.
    """
    used = peak = ZERO
    with localcontext() as ctx:
        ctx.traps[Inexact] = True
        for rows in _sessions(calendar, paths, fee_rate):
            used += _purchases(rows)
            peak = max(peak, used)
            used -= _released(rows)
    return peak


def audit_portfolio_funding(
    calendar: Sequence[date], paths: Iterable[FundingPath], initial_cash: Decimal, fee_rate: Decimal
) -> tuple[PortfolioFundingMark, ...]:
    """Reserve simultaneous buys against prior cash, then release confirmed credits."""
    if not initial_cash.is_finite() or initial_cash <= 0:
        raise ValueError("positive opening cash required")
    cash = initial_cash
    marks = []
    with localcontext() as ctx:
        ctx.traps[Inexact] = True
        for rows in _sessions(calendar, paths, fee_rate):
            day = rows[0].dividend.session
            cash -= _purchases(rows)
            if cash < ZERO:
                raise ValueError(f"insufficient cash on {day}")
            cash += _released(rows)
            equity = sum((r.value + r.sale_claim + r.dividend.receivable for r in rows), cash)
            fee = sum((r.fee for r in rows), ZERO)
            marks.append(PortfolioFundingMark(day, rows, cash, fee, equity))
    return tuple(marks)
