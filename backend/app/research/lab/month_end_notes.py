"""Ten-year notes held for each month's last five trading days, judged once (ADR-543)."""

import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

# The paper's own data ends in 2018.
START = pd.Period("2019-01", "M")
LAST_DAYS = 5
LEAST_DAYS = 18
# The fund trades about one cent apart on a price near $95.
TRADE_COST = 0.0002

REASONS = {
    "month_end_notes": "Index funds and insurers must buy longer bonds at each month's end.",
}


class MonthEndLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    yearly_other_days: float
    yearly_at_dear_trades: float


def look(market: pd.Series, bills: pd.Series, level: pd.Series) -> MonthEndLook:
    """`market` and `bills` are monthly total returns; `level` is the fund's daily close."""
    span = pd.period_range(START, END, freq="M")
    days = pd.DatetimeIndex(level.index)
    month = days.to_period("M")
    counts = month.value_counts().reindex(span).fillna(0)
    if (counts < LEAST_DAYS).any() or not all(span.isin(d.index).all() for d in (market, bills)):
        raise ValueError("the data does not cover the tested months")
    closes = pd.DataFrame({"level": level.to_numpy(), "day": days}, index=month)
    end = closes.groupby(level=0).last()
    before = closes.groupby(level=0).nth(-LAST_DAYS - 1)
    last = (end["level"] / before["level"] - 1.0).loc[START:END]
    whole = end["level"].pct_change().loc[START:END]
    part = ((end["day"] - before["day"]).dt.days / end.index.days_in_month).loc[START:END]
    bill = bills.loc[START:END]
    owed = part * (bill + BORROWING_SPREAD / 12.0)
    gap = last - owed - 2.0 * TRADE_COST
    others = (1.0 + whole) / (1.0 + last) - 1.0 - (1.0 - part) * bill
    return MonthEndLook(
        look=judge({"month_end_notes": gap}, {"month_end_notes": part}, market, bills),
        yearly_other_days=float(others.mean() * 12.0),
        yearly_at_dear_trades=float((gap - 2.0 * (DEFAULT_COST_RATE - TRADE_COST)).mean() * 12.0),
    )
