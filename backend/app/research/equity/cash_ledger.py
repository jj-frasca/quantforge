"""An itemised, sourced list behind a page's cash, debt, claims and interest (ADR-512).

It proves that the list is consistent, not that a source says what the list claims.
"""

import math
from collections import Counter
from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.research.equity.scenario import DossierInputs

_INTEREST_ROUNDING = 0.5  # inputs state interest in whole millions
_CENT = 1e-6

Outcome = Literal["closes", "fails"]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)


class Source(_Strict):
    url: str = Field(min_length=1)
    as_of: date
    filed: date

    @model_validator(mode="after")
    def _filed_after_event(self) -> "Source":
        if self.filed < self.as_of:
            raise ValueError("a source was filed before its own date")
        return self


class Item(_Strict):
    id: str = Field(min_length=1)
    place: Literal["cash", "debt", "claims", "working capital"]
    amount: float | dict[str, float]  # one figure, or one for each case
    status: Literal["reported", "settled", "pending", "modeled"]
    source: Source | None = None
    note: str = ""
    aliases: list[str] = []
    parts: dict[str, float] = {}
    event: str | None = None
    adjusts: str | None = None
    deal: str | None = None
    side: Literal["proceeds", "stake"] | None = None

    @model_validator(mode="after")
    def _evidence(self) -> "Item":
        if self.status == "modeled":
            if self.place != "claims" or not self.note:
                raise ValueError(f"{self.id}: a modeled item belongs in claims and needs a note")
        elif self.source is None:
            raise ValueError(f"{self.id}: a {self.status} item needs a source")
        if self.status == "settled" and self.event is None:
            raise ValueError(f"{self.id}: a settled item needs its event")
        if (self.deal is None) != (self.side is None):
            raise ValueError(f"{self.id}: a deal needs a side, and a side needs a deal")
        if (self.status == "pending") != (self.side == "proceeds"):
            raise ValueError(f"{self.id}: pending money must be the proceeds of a deal")
        if self.status == "pending" and self.place != "cash":
            raise ValueError(f"{self.id}: pending proceeds may only be cash")
        if self.side == "stake" and (self.status, self.place) != ("modeled", "claims"):
            raise ValueError(f"{self.id}: the stake in a deal is a modeled claim")
        cuts_debt = self.status == "settled" and self.place == "debt"
        if self.adjusts is not None and self.status != "modeled" and not cuts_debt:
            raise ValueError(f"{self.id}: only a modeled item or a repayment may adjust another")
        return self

    @model_validator(mode="after")
    def _amounts(self) -> "Item":
        if isinstance(self.amount, dict):
            if self.place != "claims":
                raise ValueError(f"{self.id}: {self.place} must be the same in every case")
            if self.parts:
                raise ValueError(f"{self.id}: parts need one amount for all cases")
        elif self.parts and not math.isclose(sum(self.parts.values()), self.amount, abs_tol=_CENT):
            raise ValueError(f"{self.id}: parts add up to {sum(self.parts.values()):g}")
        values = self.amount.values() if isinstance(self.amount, dict) else [self.amount]
        if self.side == "stake":
            if max(values, default=0.0) > 0:
                raise ValueError(f"{self.id}: a stake adds value, so enter it below zero")
        elif self.status != "settled" and min(values, default=0.0) < 0:
            raise ValueError(f"{self.id}: only a settled item or a stake may be negative")
        elif self.place == "debt" and min(values, default=0.0) < 0 and self.adjusts is None:
            raise ValueError(f"{self.id}: a repayment must name the debt it cuts")
        return self

    def in_case(self, case: str) -> float:
        if not isinstance(self.amount, dict):
            return self.amount
        if case not in self.amount:
            raise ValueError(f"{self.id} has no amount for {case}")
        return self.amount[case]


class Hedge(_Strict):
    notional: float = Field(gt=0.0)
    fixed_rate: float
    expires: date


class CommitmentFee(_Strict):
    """One drawn facility, with unchanged usage and pricing until termination."""

    facility_id: str = Field(min_length=1, pattern=r"^\S")
    commitment: float = Field(gt=0, strict=True)
    other_usage: float = Field(ge=0, strict=True)
    rate: float = Field(ge=0, strict=True)
    day_basis: Literal[360, 365]
    expires: date
    source: Source
    rate_excludes_fee: bool = Field(strict=True)
    scenario: str = Field(min_length=1, pattern=r"\S")

    def charge(self, principal: float, start: date, end: date) -> float:
        if not self.rate_excludes_fee:
            raise ValueError(f"{self.facility_id}: loan rate must exclude commitment fee")
        if self.source.filed > start:
            raise ValueError(f"{self.facility_id}: fee filed after the price date")
        unused = (
            Decimal(str(self.commitment)) - Decimal(str(principal)) - Decimal(str(self.other_usage))
        )
        if unused < 0:
            raise ValueError(f"{self.facility_id}: usage exceeds commitment")
        days = (min(self.expires, end) - start).days
        return float(unused) * self.rate * days / self.day_basis


class Loan(_Strict):
    id: str
    principal: float = Field(gt=0.0)
    book_difference: float = 0.0  # book value less principal, for example unpaid issue costs
    matures: date
    fixed_rate: float | None = None
    floating_rate: float | None = None
    floating_assumed_through: date | None = None
    margin: float = 0.0
    hedges: list[Hedge] = []
    at_maturity: Literal["repaid", "refinanced"] | None = None
    next_rate: float | None = None
    commitment_fee: CommitmentFee | None = None

    @model_validator(mode="after")
    def _one_kind_of_rate(self) -> "Loan":
        if (self.fixed_rate is None) == (self.floating_rate is None):
            raise ValueError(f"{self.id}: give either a fixed or a floating rate")
        if self.hedges and self.floating_rate is None:
            raise ValueError(f"{self.id}: a hedge here needs a floating-rate loan")
        if sum(h.notional for h in self.hedges) > self.principal:
            raise ValueError(f"{self.id}: hedges cover more than the loan")
        return self

    def yearly(self, start: date, end: date) -> tuple[float, float]:
        """Average yearly interest before hedges, and average yearly hedge income."""
        if self.matures <= start:
            raise ValueError(f"{self.id} matured before the price date; list what replaced it")
        total = (end - start).days
        last = min(self.matures, end)
        alive = max(0, (last - start).days)
        if self.matures < end and (
            self.at_maturity is None
            or (self.at_maturity == "refinanced" and self.next_rate is None)
        ):
            raise ValueError(f"{self.id} matures {self.matures}; state its next step")
        interest, income = 0.0, 0.0
        if self.floating_rate is None:
            interest = self.principal * ((self.fixed_rate or 0.0) + self.margin) * alive
        else:
            known = self.floating_assumed_through
            if known is None or known < last:
                raise ValueError(f"{self.id}: the floating rate assumed runs out before {last}")
            interest = self.principal * (self.floating_rate + self.margin) * alive
            for hedge in self.hedges:
                days = max(0, (min(hedge.expires, last) - start).days)
                income += hedge.notional * (self.floating_rate - hedge.fixed_rate) * days
        if self.at_maturity == "refinanced" and self.next_rate is not None:
            interest += self.principal * self.next_rate * (total - alive)
        return interest / total, income / total


class InterestPlan(_Strict):
    tax_rate: float = Field(ge=0.0, lt=1.0)  # the saving the page assumes on interest
    why: str = Field(min_length=1)
    loans: list[Loan] = Field(min_length=1)


class Ledger(_Strict):
    unit: Literal["USD millions"]
    period_end: date
    items: list[Item] = Field(min_length=1)
    deals: dict[str, dict[str, Outcome]] = {}
    event_costs: dict[str, dict[str, float]] = {}  # premiums and fees; a discount is below zero
    unknowns: list[str] = []
    interest: InterestPlan | None = None

    @model_validator(mode="after")
    def _each_thing_once(self) -> "Ledger":
        names = Counter(
            name.strip().casefold()
            for item in self.items
            for name in [item.id, *item.aliases, *item.parts]
        )
        if twice := [name for name, count in names.items() if count > 1]:
            raise ValueError(f"{', '.join(twice)} appears twice")
        return self

    @model_validator(mode="after")
    def _links(self) -> "Ledger":
        places = {item.id: item.place for item in self.items}
        for item in self.items:
            if item.adjusts is None:
                continue
            if item.adjusts not in places or item.adjusts == item.id:
                raise ValueError(f"{item.id} adjusts an unknown item")
            allowed = ("debt",) if item.place == "debt" else ("cash", "working capital")
            if places[item.adjusts] not in allowed:
                raise ValueError(f"{item.id} may only adjust {' or '.join(allowed)}")
        for debt in self.items:
            if debt.place == "debt" and not debt.adjusts and self.debt_left(debt) < -_CENT:
                raise ValueError(f"repayments take off more than {debt.id}")
        for deal in {item.deal for item in self.items if item.deal} | set(self.deals):
            sides = sorted(item.side or "" for item in self.items if item.deal == deal)
            if deal not in self.deals or sides != ["proceeds", "stake"]:
                raise ValueError(f"{deal} needs outcomes, one proceeds item and one stake item")
        return self

    @model_validator(mode="after")
    def _repayments(self) -> "Ledger":
        """The cash moved must equal the change in debt, less any stated costs."""
        settled = [item for item in self.items if item.status == "settled"]
        events = {item.event for item in settled if item.place == "debt"}
        if stray := set(self.event_costs) - events:
            raise ValueError(f"{', '.join(sorted(stray))}: costs need an event that changes debt")
        for event in events:
            legs = [item for item in settled if item.event == event]
            debt = sum(item.in_case("") for item in legs if item.place == "debt")
            cash = sum(item.in_case("") for item in legs if item.place == "cash")
            due = debt - sum(self.event_costs.get(event or "", {}).values())
            if not math.isclose(cash, due, abs_tol=_CENT):
                raise ValueError(f"{event} changes debt, so cash should move {due:g}, not {cash:g}")
            if len({item.source.as_of for item in legs if item.source}) > 1:
                raise ValueError(f"{event} has sides with different dates")
        return self

    def debt_left(self, debt: Item) -> float:
        cuts = sum(item.in_case("") for item in self.items if item.adjusts == debt.id)
        return debt.in_case("") + (cuts if debt.place == "debt" else 0.0)


def _check_dates(ledger: Ledger, price_date: date) -> None:
    for item in ledger.items:
        if item.source is None:
            continue
        if item.source.filed > price_date:
            raise ValueError(f"{item.id} was filed after the price date")
        if item.status == "reported" and item.source.as_of != ledger.period_end:
            raise ValueError(f"{item.id} is not from the balance sheet date")
        if item.status == "settled" and item.source.as_of <= ledger.period_end:
            raise ValueError(f"{item.id} must have happened after the balance sheet")


def _check_adjustments(ledger: Ledger, case: str) -> None:
    for target in ledger.items:
        rows = [item for item in ledger.items if item.adjusts == target.id]
        if (
            target.place != "debt"
            and rows
            and sum(row.in_case(case) for row in rows) > target.in_case(case) + _CENT
        ):
            found = " and ".join(row.id for row in rows)
            raise ValueError(f"{case}: {found} takes off more than {target.id} holds")


def _check_deals(ledger: Ledger, case: str) -> None:
    for deal, outcomes in ledger.deals.items():
        if case not in outcomes:
            raise ValueError(f"{deal} has no outcome for {case}")
        proceeds, stake = (
            next(item for item in ledger.items if (item.deal, item.side) == (deal, side))
            for side in ("proceeds", "stake")
        )
        paid = proceeds.in_case(case) - sum(
            item.in_case(case) for item in ledger.items if item.adjusts == proceeds.id
        )
        if outcomes[case] == "closes":
            if paid <= _CENT:
                raise ValueError(f"{case}: {deal} closes but its payment is not counted")
            if stake.in_case(case) != 0:
                raise ValueError(f"{case}: {deal} closes but the stake is still counted")
        elif abs(paid) > _CENT:
            raise ValueError(f"{case}: {deal} fails but {paid:g} of its payment is counted")


def _differences(ledger: Ledger, inputs: DossierInputs) -> Iterator[tuple[str, float, float]]:
    for place, stated in (("cash", inputs.cash), ("debt", inputs.debt)):
        yield place, sum(i.in_case("") for i in ledger.items if i.place == place), stated
    for case, row in inputs.cases.items():
        listed = sum(i.in_case(case) for i in ledger.items if i.place == "claims")
        yield f"claims in {case}", listed, row.claims


def _interest(ledger: Ledger, inputs: DossierInputs) -> dict[str, float] | None:
    plan = ledger.interest
    if plan is None:
        return None
    debts = {
        item.id: ledger.debt_left(item)
        for item in ledger.items
        if item.place == "debt" and item.adjusts is None
    }
    listed = Counter(loan.id for loan in plan.loans)
    for loan in plan.loans:
        if loan.id not in debts:
            raise ValueError(f"{loan.id} is not a debt item")
        if listed[loan.id] > 1:
            raise ValueError(f"{loan.id} is listed twice")
        if not math.isclose(loan.principal + loan.book_difference, debts[loan.id], abs_tol=_CENT):
            raise ValueError(
                f"{loan.id}: the principal is {loan.principal:g}, but the debt is {debts[loan.id]:g}"
            )
    if missing := [name for name, left in debts.items() if left > _CENT and name not in listed]:
        raise ValueError(f"no loan is listed for {', '.join(missing)}")
    start = inputs.price_date
    leap_day = (start.month, start.day) == (2, 29)
    end = start.replace(year=start.year + inputs.years, day=28 if leap_day else start.day)
    rows = [loan.yearly(start, end) for loan in plan.loans]
    gross, income = sum(row[0] for row in rows), sum(row[1] for row in rows)
    charges: dict[str, float] = {}
    for loan in plan.loans:
        fee = loan.commitment_fee
        if fee is None:
            continue
        facility = fee.facility_id.strip().casefold()
        if facility in charges:
            raise ValueError(f"{fee.facility_id}: duplicate facility")
        if fee.expires != loan.matures:
            raise ValueError(f"{loan.id}: commitment must expire at maturity")
        if fee.expires < end and loan.at_maturity != "repaid":
            raise ValueError(f"{loan.id}: cannot project a refinanced commitment")
        charges[facility] = fee.charge(loan.principal, start, end)
    annual_fee = sum(charges.values()) / inputs.years
    average = (gross - income + annual_fee) * (1 - plan.tax_rate)
    if abs(average - inputs.after_tax_interest) > _INTEREST_ROUNDING:
        raise ValueError(
            f"interest: the loans average {average:.1f}, the page has {inputs.after_tax_interest:g}"
        )
    return {
        "average_before_hedges": gross,
        "average_hedge_income": income,
        **({"average_commitment_fee": annual_fee} if charges else {}),
        "average_after_tax": average,
        "principal_listed": sum(loan.principal for loan in plan.loans),
    }


def reconcile(ledger: Ledger, inputs: DossierInputs) -> dict[str, Any]:
    """Refuse a list that does not explain the inputs; otherwise summarise it."""
    _check_dates(ledger, inputs.price_date)
    for case in inputs.cases:
        _check_adjustments(ledger, case)
        _check_deals(ledger, case)
    for name, listed, stated in _differences(ledger, inputs):
        if not math.isclose(listed, stated, abs_tol=_CENT):
            raise ValueError(f"{name}: the list has {listed:g}, the page has {stated:g}")
    by_status: dict[str, float] = {}
    for item in ledger.items:
        if item.place == "cash":
            by_status[item.status] = by_status.get(item.status, 0.0) + item.in_case("")
    return {
        "cash_by_status": by_status,
        "booked_cash": inputs.cash - by_status.get("pending", 0.0),
        "net_cash_after_claims": {
            name: inputs.cash - inputs.debt - case.claims for name, case in inputs.cases.items()
        },
        "unknowns": ledger.unknowns,
        "interest": _interest(ledger, inputs),
    }
