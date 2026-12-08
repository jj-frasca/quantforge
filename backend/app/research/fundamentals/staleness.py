"""ADR-436: a latest fiscal year three or more years behind the sweep date is stale."""

from datetime import date

from app.research.fundamentals.pool_guards import withhold_value
from app.research.fundamentals.record import FundamentalRecord

STALE_FISCAL_YEAR_FLAG = "stale_latest_fiscal_year"


def is_stale_fiscal_year(fiscal_year: int, as_of: date) -> bool:
    """Flags a potentially stale latest year; a timely filer's label is never below `as_of.year - 2`."""
    return fiscal_year <= as_of.year - 3


def withhold_stale_value(
    records: list[FundamentalRecord], as_of: date
) -> tuple[list[FundamentalRecord], int]:
    """Clear value/combined and flag rows that aged past the threshold without a re-sweep."""
    return withhold_value(
        records,
        lambda r: bool(r.fiscal_year) and is_stale_fiscal_year(r.fiscal_year, as_of),
        STALE_FISCAL_YEAR_FLAG,
    )
