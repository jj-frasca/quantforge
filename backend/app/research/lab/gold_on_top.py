"""Three ideas that hold gold on top of a full share portfolio, judged once (ADR-545)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

# Gold swings more than shares, so it gets a quarter of the money.
PART = 0.25

# The fixing in Frankfurt ends in 1998. The fund starts in November 2004, and a trend needs a year.
SPANS = (("1975-01", "1998-12"), ("2005-12", "2026-10"))

# The fund's price already pays its yearly charge. Gold bought at the fixing must be stored too.
STORAGE = 0.004

REASONS = {
    "gold_on_top": "Gold moves on its own, so a little of it steadies shares and still pays.",
    "gold_in_trend": "Buyers of gold follow each other for months.",
    "gold_when_bills_lose": "Savers buy gold when bills pay less than inflation.",
}


def months_tested() -> pd.PeriodIndex:
    first, second = (pd.period_range(*span, freq="M") for span in SPANS)
    return first.append(second)


def gold_returns(gold: pd.DataFrame) -> pd.Series:
    """Monthly change in the price after storage, never from one source to the other."""
    change = gold.groupby("source")["dollars"].pct_change(fill_method=None)
    return change - STORAGE / 12.0 * (gold["source"] == "fixing")


def choices(bills: pd.Series, gold: pd.DataFrame, prices: pd.Series) -> pd.DataFrame:
    """The gold held on top at each month's end, as a part of the money.

    `prices` is the consumer price index. One month's index is published in the next.
    """
    extra = np.log1p(gold_returns(gold)) - np.log1p(bills.reindex(gold.index))
    year = extra.groupby(gold["source"]).transform(lambda part: part.rolling(12).sum())
    every = pd.period_range(prices.index[0], gold.index[-1], freq="M")
    known = prices.reindex(every).ffill().shift(1)
    inflation = (known / known.shift(12) - 1.0).reindex(gold.index)
    bill_yield = (1.0 + bills.reindex(gold.index)) ** 12 - 1.0
    return pd.DataFrame(
        {
            "gold_on_top": PART,
            "gold_in_trend": (PART * (year > 0.0)).where(year.notna()),
            "gold_when_bills_lose": (PART * (inflation > bill_yield)).where(inflation.notna()),
        },
        index=gold.index,
    )


def look(market: pd.Series, bills: pd.Series, gold: pd.DataFrame, prices: pd.Series) -> OverlayLook:
    """`market` and `bills` are monthly total returns; `gold` has month-end dollars and source."""
    months = months_tested()
    before = months.union(months - 1)
    if not (before.isin(gold.index).all() and months.isin(market.index).all()):
        raise ValueError("the data does not cover the tested months")
    held = choices(bills, gold, prices)
    held.index = held.index + 1
    held = held.loc[months]
    if held.isna().any().any():
        raise ValueError("a month has no choice")
    extra = (gold_returns(gold) - bills.reindex(gold.index)).loc[months]
    gaps = {
        idea: part * (extra - BORROWING_SPREAD / 12.0)
        - DEFAULT_COST_RATE * part.diff().abs().fillna(part)
        for idea, part in held.items()
    }
    return judge(gaps, dict(held.items()), market.loc[months], bills.loc[months])
