"""One fixed batch of three ideas on slow answers to commodity prices (ADR-529)."""

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import (
    IndustryPanel,
    holm,
    one_sided_p,
    target_weights,
)
from app.research.lab.insider_buying import by_value

Array = npt.NDArray[np.float64]

STARTS = {
    "energy_lag": pd.Period("1984-01", "M"),
    "metals_lag": pd.Period("1972-01", "M"),
    "farm_lag": pd.Period("1972-01", "M"),
}
END = pd.Period("2026-10", "M")
CHANGE, WINDOW = 3, 120
MIN_INDUSTRIES = 30
ALPHA = 0.05
REASONS = {
    "energy_lag": "Energy prices change profits for months, and investors work out slowly for whom.",
    "metals_lag": "The same, for metals and minerals.",
    "farm_lag": "The same, for food and other farm goods.",
}


class CommodityIdea(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    middle: str
    yearly_return: float
    yearly_vs_market: float
    ratio_vs_market: float
    p_vs_market: float
    adjusted_p: float
    first_half_vs_market: float
    second_half_vs_market: float
    yearly_vs_all_industries: float
    by_value_vs_market: float
    yearly_turnover: float
    supported: bool


class CommodityResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    end: str
    ideas: dict[str, CommodityIdea]


def scores(industries: IndustryPanel, prices: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """The gap to the market that each industry's own past predicts from prices already published.

    A month's gap is matched with the price change that ended two months before it.
    An unchanged price ranks no industry, so the last change that was not zero is used.
    """
    if (np.diff(prices.index.asi8) != 1).any():
        raise ValueError("months must be consecutive")
    if not (prices > 0.0).all(axis=None):
        raise ValueError("prices must be above zero")
    gaps = industries.value.sub(industries.market, axis=0)
    found = {}
    for idea in REASONS:
        change = np.log(prices[idea]).diff(CHANGE)
        earlier = change.shift(2).reindex(gaps.index)
        rolling = gaps.rolling(WINDOW, min_periods=WINDOW)
        slope = rolling.cov(earlier).div(earlier.rolling(WINDOW).var(), axis=0)
        newest = change.mask(change == 0.0).ffill().shift(1)
        found[idea] = slope.mul(newest.reindex(gaps.index), axis=0)
    return found


def _hold(industries: IndustryPanel, weights: Array, start: pd.Period) -> tuple[pd.Series, float]:
    """Net monthly returns from `start`, and the part of the portfolio replaced each year."""
    first = industries.value.index.get_loc(start)
    net, traded = funded_returns(
        industries.value.to_numpy(dtype=np.float64)[first:],
        weights[first - 1 : -1],
        DEFAULT_COST_RATE,
    )
    return pd.Series(net, index=industries.value.index[first:]), float(traded[1:].mean() * 6.0)


def _yearly(gap: pd.Series) -> float:
    return float(gap.mean() * 12.0)


def run_once(industries: IndustryPanel, prices: pd.DataFrame) -> CommodityResult:
    industries = industries.until(END)
    live = industries.value.notna() & (industries.firms > 0)
    everyone = target_weights(industries, None)
    found: dict[str, dict[str, float]] = {}
    spans: dict[str, dict[str, str]] = {}
    for idea, score in scores(industries, prices).items():
        start = STARTS[idea]
        ready = (score.notna() & live).loc[start - 1 : END - 1]
        if (ready.sum(axis=1) < MIN_INDUSTRIES).any():
            raise ValueError(f"{idea}: a month has too few ranked industries")
        weights = target_weights(industries, score)
        net, turnover = _hold(industries, weights, start)
        by_size, _ = _hold(industries, by_value(industries, weights), start)
        peers, _ = _hold(industries, everyone, start)
        market = industries.market.loc[start:]
        gap = net - market
        half = len(gap) // 2
        spans[idea] = {"start": str(start), "middle": str(gap.index[half - 1])}
        found[idea] = {
            "yearly_return": _yearly(net),
            "yearly_vs_market": _yearly(gap),
            "ratio_vs_market": float(gap.mean() / gap.std() * 12.0**0.5),
            "p_vs_market": one_sided_p(gap),
            "first_half_vs_market": _yearly(gap.iloc[:half]),
            "second_half_vs_market": _yearly(gap.iloc[half:]),
            "yearly_vs_all_industries": _yearly(net - peers),
            "by_value_vs_market": _yearly(by_size - market),
            "yearly_turnover": turnover,
        }
    adjusted = holm([values["p_vs_market"] for values in found.values()])
    ideas = {
        idea: CommodityIdea.model_validate(
            {
                **spans[idea],
                **values,
                "adjusted_p": p,
                "supported": p <= ALPHA
                and values["first_half_vs_market"] > 0.0
                and values["second_half_vs_market"] > 0.0
                and values["yearly_vs_all_industries"] > 0.0,
            }
        )
        for (idea, values), p in zip(found.items(), adjusted, strict=True)
    }
    return CommodityResult(end=str(END), ideas=ideas)
