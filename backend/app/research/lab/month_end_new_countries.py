"""ADR-544's month-end rule in three countries it did not use, judged once (ADR-547)."""

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.month_end_abroad import AbroadLook, country_months, summary

# The first and last month of each country's gains.
SPANS = {
    "Sweden": ("1990-04", str(END)),
    "Switzerland": ("1998-04", "2025-07"),
    "Australia": ("1992-08", str(END)),
}
LEAST_COUNTRIES = 2


def look(market: pd.Series, bills: pd.Series, yields: dict[str, pd.DataFrame]) -> AbroadLook:
    """`market` and `bills` are monthly total returns of the US."""
    if set(yields) != set(SPANS):
        raise ValueError("the countries differ from the plan")
    found = {}
    for name, span in SPANS.items():
        months = country_months(yields[name]).loc[slice(*span)].dropna()
        if not months.index.equals(pd.period_range(*span, freq="M")):
            raise ValueError(f"{name}: the data does not cover the tested months")
        found[name] = months
    return summary("month_end_abroad", found, market, bills, LEAST_COUNTRIES)
