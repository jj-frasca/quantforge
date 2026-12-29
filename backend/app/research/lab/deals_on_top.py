"""Merger funds on top of a full share portfolio, judged once on later years (ADR-542)."""

import pandas as pd

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

# The paper's own data ends in 1998.
START = pd.Period("1999-01", "M")
FUNDS = ("MERFX", "GABCX")

REASONS = {
    "deals_on_top": "Holders sell after a takeover is announced, and pay others to bear its risk.",
}


def look(market: pd.Series, bills: pd.Series, table: pd.DataFrame) -> OverlayLook:
    """`market` and `bills` are monthly total returns; `table` holds the funds' month-end levels."""
    span = pd.period_range(START - 1, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, table)):
        raise ValueError("the data does not cover the tested months")
    levels = table.loc[span, list(FUNDS)]
    if levels.isna().any().any():
        raise ValueError("the funds do not cover the tested months")
    funds = levels.pct_change().loc[START:].mean(axis=1)
    gap = funds - bills.loc[START:END] - BORROWING_SPREAD / 12.0
    held = pd.Series(1.0, index=gap.index)
    return judge({"deals_on_top": gap}, {"deals_on_top": held}, market, bills)
