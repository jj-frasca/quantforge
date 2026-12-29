"""Three ideas that hold currencies on top of a full share portfolio, judged once (ADR-538)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge

START = pd.Period("1975-01", "M")
ROLLING_COST = 0.002

REASONS = {
    "currency_carry": "Currencies with high interest rates fall less than the rate gap says.",
    "currency_trend": "Central banks and slow news move exchange rates in one direction for months.",
    "dollar_carry": "Investors want more pay for holding other currencies when US rates are low.",
}


def currency_returns(dollars: pd.DataFrame, yields: pd.DataFrame, us: pd.Series) -> pd.DataFrame:
    """Monthly gain from one dollar of each currency, earning its rate and paying the US one.

    `dollars` is the price of each currency at the month's end. `yields` and `us` are one-year
    yields in percent, continuously compounded. Missing yields leave the currency out.
    """
    earned = np.exp(yields.shift(1) / 1200.0) * dollars / dollars.shift(1)
    return earned.sub(np.exp(us.shift(1) / 1200.0), axis=0)


def positions(
    dollars: pd.DataFrame, yields: pd.DataFrame, us: pd.Series
) -> dict[str, pd.DataFrame]:
    """+1 to hold a currency and -1 to owe it, chosen at each month's end."""
    returns = currency_returns(dollars, yields, us)
    ahead = yields.sub(us, axis=0)
    year = np.log1p(returns).rolling(12).sum()
    together = ahead.mean(axis=1)

    def side(state: pd.DataFrame, known: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame(
            np.where(state, 1.0, -1.0), index=state.index, columns=state.columns
        ).where(known.notna())

    wide = pd.DataFrame(dict.fromkeys(ahead, together)).where(ahead.notna())
    return {
        "currency_carry": side(ahead > 0.0, ahead),
        "currency_trend": side(year > 0.0, year),
        "dollar_carry": side(wide > 0.0, wide),
    }


def look(
    market: pd.Series,
    bills: pd.Series,
    dollars: pd.DataFrame,
    yields: pd.DataFrame,
    us: pd.Series,
) -> OverlayLook:
    """Currencies worth 100 % of the money on top of US shares, in equal parts."""
    if list(dollars) != list(yields):
        raise ValueError("the currencies and yields differ")
    if min(market.index[-1], dollars.index[-1], yields.index[-1], us.index[-1]) < END:
        raise ValueError("the data ends too early")
    returns = currency_returns(dollars, yields, us)
    gaps, held = {}, {}
    for idea, side in positions(dollars, yields, us).items():
        parts = side.div(side.notna().sum(axis=1).replace(0, np.nan), axis=0)
        before = parts.shift(1).loc[START:END]
        if before.isna().all(axis=1).any():
            raise ValueError(f"{idea}: a month has no currency")
        traded = parts.fillna(0.0).diff().abs().sum(axis=1).shift(1).loc[START:END]
        gain = (before * returns.loc[START:END]).sum(axis=1)
        gaps[idea] = gain - ROLLING_COST / 12.0 - DEFAULT_COST_RATE * traded
        held[idea] = before.sum(axis=1)
    return judge(gaps, held, market, bills)
