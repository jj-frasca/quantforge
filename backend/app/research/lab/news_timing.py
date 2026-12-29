"""Two ideas from counts of newspaper articles, on a century of US shares, judged once (ADR-553)."""

import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

START = pd.Period("1926-08", "M")
WINDOW = 60
# A month's articles are counted early in the next month, so a choice at a month's end uses the
# month before it.
LAG = 2

REASONS = {
    "danger": "Investors who read about war want more pay for holding shares.",
    "doubt": "Investors who doubt what the government will do want more pay for holding shares.",
}


def positions(news: pd.DataFrame) -> pd.DataFrame:
    """The part of the money in shares in each month: 1.5 after much such news, 0.5 after little."""
    usual = news.rolling(WINDOW).median()
    much = (news > usual).astype(float).where(usual.notna())
    return (0.5 + much).shift(LAG)


def look(market: pd.Series, bills: pd.Series, news: pd.DataFrame) -> OverlayLook:
    """`market` and `bills` are monthly total returns; `news` has one column for each idea."""
    span = pd.period_range(START, END, freq="M")
    whole = pd.period_range(news.index[0], news.index[-1], freq="M")
    if not whole.equals(news.index) or not all(
        span.isin(data.index).all() for data in (market, bills)
    ):
        raise ValueError("the data does not cover the tested months")
    chosen = positions(news.reindex(whole.union(span)))[list(REASONS)].loc[span]
    if chosen.isna().any().any():
        raise ValueError("a month has no count of news")
    excess = (market - bills).loc[span]
    gaps, held = {}, {}
    for idea, part in chosen.items():
        traded = part.diff().abs().fillna((part - 1.0).abs())
        borrowed = (part - 1.0).clip(lower=0.0) * BORROWING_SPREAD / 12.0
        gaps[str(idea)] = (part - 1.0) * excess - borrowed - DEFAULT_COST_RATE * traded
        held[str(idea)] = part
    return judge(gaps, held, market, bills)
