"""Risk of US and foreign shares with and without the currency (ADR-601).

The hedge is a proxy: the value held at each month's start is sold forward at no cost and no
interest difference. It is not the return of a fund or of real forward contracts.
"""

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict

FOREIGN = 0.30
WEIGHTS = {
    "Japan": 0.25,
    "UK": 0.17,
    "France": 0.066,
    "Germany": 0.066,
    "Italy": 0.066,
    "Nethrlnd": 0.066,
    "Spain": 0.066,
    "Canada": 0.10,
    "Swtzrlnd": 0.08,
    "Austrlia": 0.07,
}
FALL_NEEDED, HALF_NEEDED = 0.0065, 0.003
BLOCK, DRAWS, SEED = 12, 10_000, 601
WINDOW, SHARE_NEEDED = 240, 1 / 3
EARLY = (pd.Period("1977-01", "M"), pd.Period("2005-12", "M"))
LATER = (pd.Period("2006-01", "M"), pd.Period("2025-12", "M"))


class HedgeLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    first: str
    last: str
    us_only_risk: float
    plain_risk: float
    hedged_risk: float
    fall: float
    first_half: float
    second_half: float
    low: float
    high: float
    us_only_worst: float
    plain_worst: float
    hedged_worst: float
    passes: bool


class EarlyLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    whole: HedgeLook
    windows: int
    windows_met: int
    go_on: bool


def hedged(dollar: pd.DataFrame, local: pd.DataFrame) -> pd.DataFrame:
    """The dollar return less the change of the currency, which leaves the currency on the gain."""
    return local * (1 + dollar) / (1 + local)


def portfolio(us: pd.Series, foreign: pd.DataFrame) -> pd.Series:
    table = foreign[list(WEIGHTS)]
    if table.isna().any().any() or us.isna().any() or not table.index.equals(us.index):
        raise ValueError("months are missing or do not match")
    return (1 - FOREIGN) * us + FOREIGN * (table @ pd.Series(WEIGHTS))


def risk(returns: pd.Series) -> float:
    return float(returns.std(ddof=1) * np.sqrt(12))


def worst_fall(returns: pd.Series) -> float:
    wealth = np.concatenate([[1.0], np.cumprod(1 + returns.to_numpy())])
    return float((wealth / np.maximum.accumulate(wealth) - 1).min())


def interval(plain: pd.Series, hedge: pd.Series) -> tuple[float, float]:
    """95 % interval of the fall in risk; whole 12-month blocks are drawn from a circle of months."""
    pair: NDArray[np.float64] = np.column_stack([plain, hedge])
    months = len(pair)
    generator = np.random.default_rng(SEED)
    starts = generator.integers(0, months, size=(DRAWS, -(-months // BLOCK)))
    rows = (starts[:, :, None] + np.arange(BLOCK)).reshape(DRAWS, -1)[:, :months] % months
    spread = pair[rows].std(axis=1, ddof=1) * np.sqrt(12)
    low, high = np.quantile(spread[:, 0] - spread[:, 1], [0.025, 0.975])
    return float(low), float(high)


def look(us: pd.Series, dollar: pd.DataFrame, local: pd.DataFrame) -> HedgeLook:
    plain, hedge = portfolio(us, dollar), portfolio(us, hedged(dollar, local))
    middle = len(us) // 2
    fall, first, second = (
        risk(plain.iloc[part]) - risk(hedge.iloc[part])
        for part in (slice(None), slice(None, middle), slice(middle, None))
    )
    low, high = interval(plain, hedge)
    plain_worst, hedged_worst = worst_fall(plain), worst_fall(hedge)
    return HedgeLook(
        first=str(us.index[0]),
        last=str(us.index[-1]),
        us_only_risk=risk(us),
        plain_risk=risk(plain),
        hedged_risk=risk(hedge),
        fall=fall,
        first_half=first,
        second_half=second,
        low=low,
        high=high,
        us_only_worst=worst_fall(us),
        plain_worst=plain_worst,
        hedged_worst=hedged_worst,
        passes=fall >= FALL_NEEDED
        and min(first, second) >= HALF_NEEDED
        and low > 0
        and hedged_worst > plain_worst,
    )


def early_look(us: pd.Series, dollar: pd.DataFrame, local: pd.DataFrame) -> EarlyLook:
    """The rule on every 20-year window of the early years. The windows overlap almost entirely."""
    parts = [slice(i, i + WINDOW) for i in range(len(us) - WINDOW + 1)]
    met = sum(look(us.iloc[p], dollar.iloc[p], local.iloc[p]).passes for p in parts)
    return EarlyLook(
        whole=look(us, dollar, local),
        windows=len(parts),
        windows_met=met,
        go_on=met >= SHARE_NEEDED * len(parts),
    )
