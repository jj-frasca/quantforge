"""How often listed companies did as well as a dossier's case assumes (ADR-492)."""

from collections.abc import Iterable, Mapping
from typing import NamedTuple

import numpy as np

from app.research.equity.scenario import DossierInputs

REVENUE = (
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueNet",
)
OPERATING_CASH = ("NetCashProvidedByUsedInOperatingActivities",)
CAPITAL_SPENDING = (
    "PaymentsToAcquirePropertyPlantAndEquipment",
    "PaymentsToAcquireProductiveAssets",
)
STOCK_PAY = ("ShareBasedCompensation", "AllocatedShareBasedCompensationExpense")
INTEREST = ("InterestPaidNet", "InterestPaid")
EXCLUDED_IF_REPORTED = (
    "InterestAndDividendIncomeOperating",
    "PremiumsEarnedNet",
    "RealEstateInvestmentPropertyNet",
)

BANDS = ((0.02, 0.06), (0.06, 0.12), (0.12, 0.20), (0.20, 0.40))
REVENUE_RANGE = (100e6, 20_000e6)
AFTER_TAX = 0.75


class Window(NamedTuple):
    cik: int
    year: int
    start_margin: float
    ratio: float | None  # None: the company has no figures for the end of the window


class Share(NamedTuple):
    share: float
    low: float  # every company that stopped filing counted as missing the case
    high: float  # every company that stopped filing counted as meeting it
    known: int
    missing: int


def owner_earnings(row: Mapping[str, float]) -> tuple[float, float] | None:
    """(revenue, owner earnings) for one company-year, or None if an item is missing."""

    def largest(tags: tuple[str, ...]) -> float | None:
        return max((row[t] for t in tags if t in row), default=None)

    revenue, cash = largest(REVENUE), largest(OPERATING_CASH)
    spending, pay = largest(CAPITAL_SPENDING), largest(STOCK_PAY)
    if revenue is None or cash is None or spending is None or pay is None:
        return None
    interest = next((row[t] for t in INTEREST if t in row), 0.0)
    return revenue, cash - spending - pay + AFTER_TAX * interest


def _band(margin: float) -> int | None:
    return next((i for i, (low, high) in enumerate(BANDS) if low <= margin < high), None)


def company_windows(
    cik: int,
    rows: Mapping[int, tuple[float, float]],
    excluded_years: set[int],
    start_years: Iterable[int],
) -> list[Window]:
    """One window per eligible start year; `rows` maps a year to (revenue, owner earnings)."""

    def mean_margin(*years: int) -> float | None:
        if any(y not in rows or rows[y][0] <= 0 for y in years):
            return None
        return sum(rows[y][1] / rows[y][0] for y in years) / len(years)

    windows = []
    for year in start_years:
        start = mean_margin(year - 1, year)
        if start is None or _band(start) is None or year in excluded_years:
            continue
        revenue = rows[year][0]
        if not REVENUE_RANGE[0] <= revenue <= REVENUE_RANGE[1]:
            continue
        end = mean_margin(year + 2, year + 3)
        ratio = None if end is None else rows[year + 3][0] * end / (revenue * start)
        windows.append(Window(cik, year, start, ratio))
    return windows


def _matching(windows: Iterable[Window], start_margin: float) -> list[Window]:
    band = _band(start_margin)
    if band is None:
        raise ValueError(f"start margin {start_margin} is outside every band")
    return [w for w in windows if _band(w.start_margin) == band]


def share_at_least(windows: Iterable[Window], start_margin: float, ratio: float) -> Share:
    """Share of same-band windows whose growth ratio is at least `ratio`."""
    matching = _matching(windows, start_margin)
    ratios = [w.ratio for w in matching if w.ratio is not None]
    if not ratios:
        raise ValueError("no window in this band has an end figure")
    met, missing = sum(r >= ratio for r in ratios), len(matching) - len(ratios)
    return Share(
        share=met / len(ratios),
        low=met / len(matching),
        high=(met + missing) / len(matching),
        known=len(ratios),
        missing=missing,
    )


def share_interval(
    windows: Iterable[Window], start_margin: float, ratio: float, draws: int, seed: int
) -> tuple[float, float]:
    """95 % bootstrap interval that resamples companies, whose windows overlap."""
    counts: dict[int, list[int]] = {}
    for w in _matching(windows, start_margin):
        if w.ratio is not None:
            met_known = counts.setdefault(w.cik, [0, 0])
            met_known[0] += w.ratio >= ratio
            met_known[1] += 1
    table = np.array(list(counts.values()), dtype=float)
    picks = np.random.default_rng(seed).integers(0, len(table), size=(draws, len(table)))
    sums = table[picks].sum(axis=1)
    low, high = np.quantile(sums[:, 0] / sums[:, 1], [0.025, 0.975])
    return float(low), float(high)


def case_ratio(inputs: DossierInputs, name: str) -> float:
    """Final owner earnings of a case over today's normalised owner earnings."""
    case = inputs.cases[name]
    growth = (1 + case.revenue_growth) ** inputs.years
    return growth * case.final_margin / inputs.current_margin


def ratio_needed(inputs: DossierInputs, name: str, annual_return: float) -> float:
    """Growth ratio that earns `annual_return` at a case's own exit multiple and claims.

    Owner earnings move in a straight line from today's level to the final year's.
    """
    case, years = inputs.cases[name], inputs.years
    today = inputs.revenue * inputs.current_margin
    target = inputs.price * inputs.shares * (1 + annual_return) ** years
    fixed = inputs.cash - inputs.debt - case.claims - years * inputs.after_tax_interest
    # Each year j adds today * (1 + (ratio - 1) * j / years); the exit adds today * ratio * multiple.
    gap = target - fixed - today * (years - 1) / 2
    yearly = today * (years + 1) / 2
    # A business ending in loss has no sale value (scenario.evaluate), so only the yearly cash counts.
    return gap / (yearly + today * case.exit_multiple if gap > 0 else yearly)
