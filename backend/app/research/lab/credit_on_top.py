"""Three ideas that hold credit funds on top of a full share portfolio, judged once (ADR-540)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

FIRST = pd.Period("1986-02", "M")
START = pd.Period("1987-02", "M")
# In later years the high-yield fund charged 1 % on early sales; half is taken at each change.
COSTS = pd.Series({"junk": 0.005, "mortgages": DEFAULT_COST_RATE})
# Dollars a share that the price vendor leaves out of the high-yield fund: one payment of realized
# gains, from the fund's filing, and four monthly dividends, taken from the months beside them.
MISSING_PAYMENTS = {
    "1986-12": 0.118,
    "2002-11": 0.0415,
    "2003-01": 0.0415,
    "2003-02": 0.0415,
    "2010-04": 0.0375,
}

REASONS = {
    "junk_in_trend": "News about weak borrowers reaches bond prices over many months.",
    "mortgages_on_top": "Owners are paid for the risk that borrowers repay early.",
    "better_credit": "Money follows the stronger kind of credit slowly.",
}


def fund_returns(table: pd.DataFrame) -> pd.DataFrame:
    returns = table[["VWEHX", "VFIIX"]].pct_change().set_axis(["junk", "mortgages"], axis=1)
    before = table["VWEHX_price"].shift(1)
    for month, paid in MISSING_PAYMENTS.items():
        returns.loc[month, "junk"] += paid / before.loc[month]
    return returns


def weights(returns: pd.DataFrame, bills: pd.Series) -> dict[str, pd.DataFrame]:
    """The part of the money held in each fund on top, chosen at each month's end."""
    year = np.log1p(returns.sub(bills, axis=0)).rolling(12).sum()
    rising, known = year > 0.0, year.notna().all(axis=1)
    junk_ahead = year["junk"] > year["mortgages"]
    held = {
        "junk_in_trend": {"junk": rising["junk"], "mortgages": False},
        "mortgages_on_top": {"junk": False, "mortgages": True},
        "better_credit": {
            "junk": rising["junk"] & junk_ahead,
            "mortgages": rising["mortgages"] & ~junk_ahead,
        },
    }
    return {
        idea: pd.DataFrame(parts, index=returns.index).astype(float).where(known)
        for idea, parts in held.items()
    }


def look(market: pd.Series, bills: pd.Series, table: pd.DataFrame) -> OverlayLook:
    """`market` and `bills` are monthly total returns; `table` holds the funds' month-end levels."""
    span = pd.period_range(FIRST - 1, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, table)):
        raise ValueError("the data does not cover the tested months")
    returns, bills = fund_returns(table.loc[span]), bills.loc[span]
    paid = returns.sub(bills, axis=0) - BORROWING_SPREAD / 12.0
    gaps, held = {}, {}
    for idea, chosen in weights(returns, bills).items():
        parts = chosen.shift(1).loc[START:]
        traded = parts.diff().abs().fillna(parts)
        gaps[idea] = (parts * paid.loc[START:]).sum(axis=1) - (traded * COSTS).sum(axis=1)
        held[idea] = parts.sum(axis=1)
    return judge(gaps, held, market, bills)
