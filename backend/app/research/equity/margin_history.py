"""A company's own owner-earnings margins, and how long an unusual one lasts (ADR-496)."""

from collections.abc import Mapping
from datetime import date
from itertools import pairwise
from typing import Any, NamedTuple

from app.research.equity import base_rates as br
from app.research.equity.facts import annual_series

_SOFTWARE = (
    "PaymentsToDevelopSoftware",
    "PaymentsForSoftware",
    "PaymentsToAcquireSoftware",
    "PaymentsToAcquireAndDevelopSoftware",
)
# Used only in a year when the company did not report the usual tag.
_FALLBACK = {
    "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations": br.OPERATING_CASH,
    "PaymentsToAcquireOtherPropertyPlantAndEquipment": br.CAPITAL_SPENDING,
    "PaymentsForCapitalImprovements": br.CAPITAL_SPENDING,
    "PaymentsForProceedsFromProductiveAssets": br.CAPITAL_SPENDING,
    "RestrictedStockExpense": br.STOCK_PAY,
}
DOSSIER_TAGS = (*_SOFTWARE, *_FALLBACK)
_TAGS = (
    *br.REVENUE,
    *br.OPERATING_CASH,
    *br.CAPITAL_SPENDING,
    *br.STOCK_PAY,
    *br.INTEREST,
    *DOSSIER_TAGS,
)
WINDOW = 5
AHEAD = 3
MARGINS = (0.02, 0.40)


def _items_by_year(facts: Mapping[str, Any]) -> dict[str, dict[str, float]]:
    filed = facts["facts"]["us-gaap"]
    dollars = {
        tag: {"units": {"USD": filed[tag]["units"]["USD"]}}
        for tag in _TAGS
        if tag in filed and "USD" in filed[tag]["units"]
    }
    years: dict[str, dict[str, float]] = {}
    for tag in dollars:
        for end, figure in annual_series({"facts": {"us-gaap": dollars}}, tag).items():
            years.setdefault(end, {})[tag] = figure.value
    return {end: _with_fallbacks(row) for end, row in sorted(years.items())}


def _with_fallbacks(row: Mapping[str, float]) -> dict[str, float]:
    filled = dict(row)
    for tag, usual in _FALLBACK.items():
        if tag in filled and not any(t in filled for t in usual):
            filled[usual[0]] = filled[tag]
    return filled


def dossier_earnings(row: Mapping[str, float]) -> tuple[float, float] | None:
    """(revenue, owner earnings before interest) for one year, by the dossiers' own rules."""
    found = br.owner_earnings(_with_fallbacks(row))
    if found is None:
        return None
    return found[0], found[1] - max((row[t] for t in _SOFTWARE if t in row), default=0.0)


def owner_margins(
    facts: Mapping[str, Any], one_off: Mapping[str, float] | None = None
) -> dict[str, float]:
    """Owner earnings before interest over revenue, for each full year that has every item.

    `one_off` maps a year end to a receipt in operating cash that will not come again.
    """
    margins = {}
    receipts = one_off or {}
    for end, row in _items_by_year(facts).items():
        found = dossier_earnings(row)
        if found is not None and found[0] > 0:
            margins[end] = (found[1] - receipts.get(end, 0.0)) / found[0]
    if unknown := receipts.keys() - margins.keys():
        raise ValueError(f"no margin for {sorted(unknown)}, so no one-off can be taken out")
    return margins


def latest_full_year(facts: Mapping[str, Any]) -> str:
    """The end of the newest full year with operating cash, or "" if there is none."""
    items = _items_by_year(facts).items()
    return max((end for end, row in items if br.OPERATING_CASH[0] in row), default="")


def five_year_average(margins: Mapping[str, float], latest: str) -> float:
    ends = sorted(margins)[-WINDOW:]
    gaps = [(date.fromisoformat(b) - date.fromisoformat(a)).days for a, b in pairwise(ends)]
    if len(ends) < WINDOW or not all(350 <= gap <= 380 for gap in gaps):
        raise ValueError("the filings do not give five years in a row")
    if ends[-1] != latest:
        raise ValueError(f"the margin history stops at {ends[-1]}, before {latest}")
    return sum(margins[end] for end in ends) / WINDOW


def halfway(now: float, average: float) -> float:
    return now / 2 + average / 2


class Later(NamedTuple):
    cik: int
    year: int
    latest: float
    average: float
    later: float


def _qualifies(by_year: Mapping[int, float], year: int) -> bool:
    return (
        all(year - k in by_year for k in range(WINDOW)) and MARGINS[0] <= by_year[year] < MARGINS[1]
    )


def without_later(margins: Mapping[int, Mapping[int, float]], last: int = 2025) -> int:
    """Company-years that would count, but whose margin three years later is not known.

    Years whose later figure falls after `last` are too recent to count as missing.
    """
    return sum(
        _qualifies(by_year, year) and year + AHEAD <= last and year + AHEAD not in by_year
        for by_year in margins.values()
        for year in by_year
    )


def persistence(margins: Mapping[int, Mapping[int, float]]) -> list[Later]:
    """Every company-year with five years behind it and the margin three years later."""
    return [
        Later(
            cik,
            year,
            by_year[year],
            sum(by_year[year - k] for k in range(WINDOW)) / WINDOW,
            by_year[year + AHEAD],
        )
        for cik, by_year in margins.items()
        for year in sorted(by_year)
        if _qualifies(by_year, year) and year + AHEAD in by_year
    ]
