"""A catastrophe bond fund on top of a full share portfolio, judged once on later years (ADR-584)."""

import pandas as pd

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

# The paper's own data ends in October 2013.
START = pd.Period("2013-11", "M")
FUND = "SHRIX"
HELD = 0.5

REASONS = {
    "storms_on_top": "Insurers pay others to bear rare storms, which have little to do with shares.",
}


def look(market: pd.Series, bills: pd.Series, fund: pd.Series) -> OverlayLook:
    """`market` and `bills` are monthly total returns; `fund` holds month-end levels."""
    span = pd.period_range(START - 1, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, fund)):
        raise ValueError("the data does not cover the tested months")
    levels = fund.loc[span]
    if levels.isna().any():
        raise ValueError("the fund does not cover the tested months")
    paid = levels.pct_change().loc[START:]
    held = pd.Series(HELD, index=paid.index)
    gap = held * (paid - bills.loc[START:END] - BORROWING_SPREAD / 12.0)
    return judge({"storms_on_top": gap}, {"storms_on_top": held}, market, bills)
