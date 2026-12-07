"""ADR-436: a latest fiscal year three or more years behind the sweep date is stale."""

from datetime import date

from app.research.fundamentals.record import FundamentalRecord

STALE_FISCAL_YEAR_FLAG = "stale_latest_fiscal_year"


def is_stale_fiscal_year(fiscal_year: int, as_of: date) -> bool:
    """Flags a potentially stale latest year; a timely filer's label is never below `as_of.year - 2`."""
    return fiscal_year <= as_of.year - 3


def withhold_stale_value(
    records: list[FundamentalRecord], as_of: date
) -> tuple[list[FundamentalRecord], int]:
    """Clear value/combined and flag rows that aged past the threshold without a re-sweep."""
    out: list[FundamentalRecord] = []
    changed = 0
    for r in records:
        if (
            r.fiscal_year
            and is_stale_fiscal_year(r.fiscal_year, as_of)
            and (STALE_FISCAL_YEAR_FLAG not in r.flags or r.value_score is not None)
        ):
            flags = (
                r.flags if STALE_FISCAL_YEAR_FLAG in r.flags else (*r.flags, STALE_FISCAL_YEAR_FLAG)
            )
            r = FundamentalRecord.model_validate(
                {**r.model_dump(), "value_score": None, "combined_score": None, "flags": flags}
            )
            changed += 1
        out.append(r)
    return out, changed
