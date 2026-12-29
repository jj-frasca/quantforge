"""Three ideas from the prices of options on the S&P 500, judged once (ADR-541)."""

import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

FIRST = pd.Period("1990-01", "M")
START = pd.Period("1996-09", "M")
WINDOW = 60

REASONS = {
    "dear_insurance": "When insurance against falls is dear, investors are afraid and shares pay more.",
    "puts_on_top": "Investors pay too much for insurance against falls, so its sellers earn more.",
    "puts_when_dear": "The seller earns most when that insurance is dear.",
}


def dear(table: pd.DataFrame) -> pd.Series:
    """1 when expected less past variance is above its median of 60 months, and 0 otherwise."""
    gap = table["vix"] ** 2 - table["realised"]
    middle = gap.rolling(WINDOW).median()
    return (gap > middle).astype(float).where(middle.notna())


def look(market: pd.Series, bills: pd.Series, table: pd.DataFrame) -> OverlayLook:
    """`market` and `bills` are monthly total returns. `table` holds month-end option figures."""
    span = pd.period_range(FIRST, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, table)):
        raise ValueError("the data does not cover the tested months")
    table = table.loc[span]
    if (
        table[["vix", "realised"]].isna().any().any()
        or table["put_level"].loc[START - 1 :].isna().any()
    ):
        raise ValueError("the option figures do not cover the tested months")
    known = dear(table).shift(1).loc[START:]
    always = pd.Series(1.0, index=known.index)
    borrowed = BORROWING_SPREAD / 12.0
    puts = (table["put_level"].pct_change(fill_method=None) - bills).loc[START:] - borrowed
    excess = (market - bills).loc[START:END]
    gaps, held = {}, {}
    for idea, part, source in (
        ("dear_insurance", 0.5 + known, excess),
        ("puts_on_top", always, puts),
        ("puts_when_dear", known, puts),
    ):
        base = 1.0 if idea == "dear_insurance" else 0.0
        traded = part.diff().abs().fillna((part - base).abs())
        extra = part - base
        gaps[idea] = extra * source - DEFAULT_COST_RATE * traded
        if base:
            gaps[idea] -= extra.clip(lower=0.0) * borrowed
        held[idea] = part
    return judge(gaps, held, market, bills)
