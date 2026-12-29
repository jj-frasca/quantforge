"""Profit earned on the money a company added over several years (FINDING-420)."""

from collections.abc import Iterable, Mapping
from datetime import date, timedelta
from itertools import pairwise
from typing import Any, NamedTuple

from pydantic import BaseModel, ConfigDict

from app.research.equity.facts import annual_series

_MILLION = 1e6
_AFTER_TAX = 0.75
# Below this share of the starting capital, the ratio says more about rounding than returns.
_ENOUGH = 0.05
_LONGEST_YEAR = timedelta(days=380)

_PROFIT = "OperatingIncomeLoss"
_BEFORE_TAX = "IncomeLossFromContinuingOperationsBeforeIncomeTaxes"
_PRETAX = (
    f"{_BEFORE_TAX}ExtraordinaryItemsNoncontrollingInterest",
    f"{_BEFORE_TAX}MinorityInterestAndIncomeLossFromEquityMethodInvestments",
)
_INTEREST = ("InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt")
_AMORTIZATION = ("AmortizationOfIntangibleAssets", "AdjustmentForAmortization")
# Totals and parts are filed side by side, so the largest is used and never the sum.
_WRITE_DOWNS = (
    "GoodwillImpairmentLoss",
    "GoodwillAndIntangibleAssetImpairment",
    "AssetImpairmentCharges",
)
_EQUITY = (
    "StockholdersEquity",
    "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
)
_LONG_DEBT = (
    "LongTermDebtNoncurrent",
    "LongTermDebtAndCapitalLeaseObligations",
    "LongTermLineOfCredit",
    "LongTermDebt",
)
_SHORT_DEBT = ("DebtCurrent", "LongTermDebtCurrent", "ShortTermBorrowings")
_CASH = (
    "CashAndCashEquivalentsAtCarryingValue",
    "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
)
_SHORT_INVESTMENTS = (
    "ShortTermInvestments",
    "MarketableSecuritiesCurrent",
    "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
)
_LONG_INVESTMENTS = (
    "LongTermInvestments",
    "MarketableSecuritiesNoncurrent",
    "AvailableForSaleSecuritiesDebtSecuritiesNoncurrent",
)


class CapitalYear(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    operating_profit: float
    equity: float
    amortization: float = 0.0
    write_downs: float = 0.0
    debt: float = 0.0
    spare_cash: float = 0.0  # with investments and loans to others, as profit excludes their income

    @property
    def capital(self) -> float:
        return self.equity + self.debt - self.spare_cash

    @property
    def profit(self) -> float:
        """Before amortization and write-downs, since those are the cost of earlier money."""
        return self.operating_profit + self.amortization + self.write_downs


class NewMoney(NamedTuple):
    added: float
    profit_change: float
    return_on_added: float | None


def new_money(years: Mapping[str, CapitalYear], first: str, last: str) -> NewMoney:
    """Money added after one year end, and the change in yearly profit it came with."""
    start, end = years[first], years[last]
    lost = sum(y.amortization + y.write_downs for e, y in years.items() if first < e <= last)
    added = end.capital - start.capital + lost
    change = end.profit - start.profit
    enough = added > _ENOUGH * abs(start.capital)
    return NewMoney(added, change, _AFTER_TAX * change / added if enough else None)


def gaps(ends: Iterable[str]) -> list[tuple[str, str]]:
    """Neighbouring year ends with time between them that no full year covers.

    Amortization in that time is missing from the money added.
    """
    return [
        (a, b)
        for a, b in pairwise(sorted(ends))
        if date.fromisoformat(b) - date.fromisoformat(a) > _LONGEST_YEAR
    ]


def _dollars(facts: Mapping[str, Any], tag: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = (
        facts["facts"]["us-gaap"].get(tag, {}).get("units", {}).get("USD", [])
    )
    return rows


def _over_years(facts: Mapping[str, Any], tag: str) -> dict[str, float]:
    if not (rows := _dollars(facts, tag)):
        return {}
    alone = {"facts": {"us-gaap": {tag: {"units": {"USD": rows}}}}}
    return {end: figure.value / _MILLION for end, figure in annual_series(alone, tag).items()}


def _at_dates(facts: Mapping[str, Any], tag: str) -> dict[str, float]:
    rows = sorted(_dollars(facts, tag), key=lambda r: r["filed"])
    return {r["end"]: r["val"] / _MILLION for r in rows}


def _first(found: Iterable[Mapping[str, float]], end: str) -> float:
    return next((series[end] for series in found if end in series), 0.0)


def current_debt_notes(facts: Mapping[str, Any], ends: Iterable[str]) -> dict[str, list[str]]:
    """Flag unused short borrowing lines without assuming the amounts are additive."""
    balances = {tag: _at_dates(facts, tag) for tag in (*_SHORT_DEBT, "CommercialPaper")}
    notes: dict[str, list[str]] = {}
    for end in ends:
        selected = next((tag for tag in _SHORT_DEBT if end in balances[tag]), None)
        for tag in ("CommercialPaper", "ShortTermBorrowings"):
            if tag == selected or not balances[tag].get(end):
                continue
            message = (
                f"reconcile {tag} with {selected} (possible overlap)"
                if selected
                else f"{tag} reported without a selected current debt line"
            )
            notes.setdefault(end, []).append(message)
    return notes


def capital_years(facts: Mapping[str, Any]) -> dict[str, CapitalYear]:
    """Every full year with a profit and equity, in millions. Absent items count as zero."""
    return capital_inputs(facts).years


class CapitalInputs(NamedTuple):
    years: dict[str, CapitalYear]
    missing_debt: set[str]
    missing_amortization: set[str]


def capital_inputs(facts: Mapping[str, Any]) -> CapitalInputs:
    """Keep fact presence alongside values for the two documented omissions (F469 and F470)."""

    def years(tags: Iterable[str]) -> list[dict[str, float]]:
        return [_over_years(facts, tag) for tag in tags]

    def dates(tags: Iterable[str]) -> list[dict[str, float]]:
        return [_at_dates(facts, tag) for tag in tags]

    [profit] = years([_PROFIT])
    pretax, interest = years(_PRETAX), years(_INTEREST)
    amortization, write_downs = years(_AMORTIZATION), years(_WRITE_DOWNS)
    equity, cash = dates(_EQUITY), dates(_CASH)
    debts = [dates(_LONG_DEBT), dates(_SHORT_DEBT)]
    investments = [dates(_SHORT_INVESTMENTS), dates(_LONG_INVESTMENTS)]
    ends = set(profit).union(*pretax) & set().union(*equity)
    selected = {
        end: CapitalYear(
            operating_profit=profit.get(end, _first(pretax, end) + _first(interest, end)),
            equity=_first(equity, end),
            amortization=_first(amortization, end),
            write_downs=max(0.0, *(series.get(end, 0.0) for series in write_downs)),
            debt=sum(_first(found, end) for found in debts),
            spare_cash=_first(cash, end) + sum(_first(found, end) for found in investments),
        )
        for end in sorted(ends)
    }
    return CapitalInputs(
        selected,
        ends.difference(*(series for group in debts for series in group)),
        ends.difference(*amortization),
    )
