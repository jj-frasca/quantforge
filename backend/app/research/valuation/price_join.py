"""Join market prices onto a FundamentalsHistory at each fiscal-year end (ADR-022).

EDGAR carries no prices, but the multiples-vs-own-history percentiles need the close near each
fiscal period end. The caller supplies an ascending ``(date, close)`` series (built from whatever
price adapter it uses); this stays decoupled from the price layer and fully unit-testable.
"""

import bisect
import math
from collections.abc import Sequence
from datetime import date, timedelta

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory


def asof_close(closes: Sequence[tuple[date, float]], target: date) -> float | None:
    """Close of the last bar on or before ``target``. None when no bar precedes it.

    ``closes`` must be in ascending date order (raises ValueError otherwise).
    """
    dates = [d for d, _ in closes]
    if any(dates[i] > dates[i + 1] for i in range(len(dates) - 1)):
        raise ValueError("closes must be in ascending date order")
    index = bisect.bisect_right(dates, target)
    if index == 0:
        return None
    return closes[index - 1][1]


def attach_fiscal_year_prices(
    history: FundamentalsHistory, closes: Sequence[tuple[date, float]]
) -> FundamentalsHistory:
    """Return a copy of ``history`` with each year's ``price`` set to the close at its
    ``period_end``. Years without a period end, or with no bar on/before it, keep ``price`` None."""
    years = tuple(
        year.model_copy(update={"price": asof_close(closes, year.period_end)})
        if year.period_end is not None
        else year
        for year in history.years
    )
    return history.model_copy(update={"years": years})


SplitEvent = tuple[date, float]

_AMBIGUOUS_AFTER_FILING = timedelta(days=7)


def is_clean_split(ratio: float) -> bool:
    """True when a vendor split ratio (new/old) or its inverse is within 0.5% of p/q with q <= 4
    and differs from 1 by more than 0.1 (ADR-429, FINDING-358). Filters spin-off/merger ratios
    vendors record as splits, and small stock dividends."""
    if not math.isfinite(ratio) or ratio <= 0 or abs(ratio - 1) <= 0.1:
        return False
    for x in (ratio, 1 / ratio):
        for q in range(1, 5):
            p = round(x * q)
            if 1 <= p <= 1000 and abs(x / (p / q) - 1) <= 0.005:
                return True
    return False


def _filed(year: AnnualFundamentals) -> date | None:
    facts = year.flow_facts
    if facts is None:
        return None
    for fact in (facts.eps, facts.revenue):
        if fact is not None and isinstance(fact.row.get("filed"), str):
            return date.fromisoformat(str(fact.row["filed"]))
    return None


def _basis_factor(
    splits: Sequence[SplitEvent], period_end: date | None, filed: date | None
) -> float | None:
    """Product of clean split ratios after ``filed``; None when the basis is unknown."""
    if period_end is not None and not any(ex > period_end for ex, _ in splits):
        return 1.0
    if filed is None:
        return None
    if any(filed < ex <= filed + _AMBIGUOUS_AFTER_FILING for ex, _ in splits):
        return None
    return math.prod(ratio for ex, ratio in splits if ex > filed)


def attach_filing_basis_prices(
    history: FundamentalsHistory,
    closes: Sequence[tuple[date, float]],
    splits: Sequence[SplitEvent],
) -> tuple[FundamentalsHistory, float | None]:
    """Join split-adjusted ``closes`` re-expressed in each year's filing split basis (ADR-429).

    Notes:
        EDGAR per-share figures are restated for splits effective before their filing date
        and not after (FINDING-358), so each price is multiplied by the clean split ratios
        with ex-date after that year's selected EPS (else revenue) ``filed`` date. The current
        price uses the latest year's basis. Unknown or ambiguous basis yields None.
    """
    clean = [(ex, ratio) for ex, ratio in splits if is_clean_split(ratio)]
    years = []
    for year in history.years:
        if year.period_end is None:
            years.append(year)
            continue
        base = asof_close(closes, year.period_end)
        factor = _basis_factor(clean, year.period_end, _filed(year))
        price = base * factor if base is not None and factor is not None else None
        years.append(year.model_copy(update={"price": price}))
    current: float | None = None
    if closes and history.years:
        latest = history.years[-1]
        factor = _basis_factor(clean, latest.period_end, _filed(latest))
        current = closes[-1][1] * factor if factor is not None else None
    elif closes:
        current = closes[-1][1]
    return history.model_copy(update={"years": tuple(years)}), current
