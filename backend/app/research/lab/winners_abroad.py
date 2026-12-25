"""One test, in unread markets, of holding large companies that rose most (ADR-504)."""

from collections.abc import Mapping

import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import one_sided_p
from app.research.lab.style_batch import TURNOVER, read_sort

START = pd.Period("1990-11", "M")
RECENT = pd.Period("2012-01", "M")
TRADING_COST = 0.002
ALPHA = 0.05
WINNERS = 5


class GapResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    yearly_vs_market: float
    yearly_vs_large: float
    ratio_vs_market: float
    p_vs_market: float
    p_vs_large: float
    recent_yearly_vs_market: float


class AbroadResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    together: GapResult
    by_region: dict[str, GapResult]
    yearly_vs_us_market: float
    supported: bool


def region_returns(portfolios: str, market: pd.Series) -> pd.DataFrame:
    """Monthly returns of the winners after costs, of all large companies, and of the market."""
    returns, weight = read_sort(portfolios)
    share = weight.div(weight.sum(axis=1), axis=0)
    turnover = TURNOVER["trend"] * (1.0 - share[WINNERS])
    frame = pd.DataFrame(
        {
            "winners": returns[WINNERS] - 2.0 * TRADING_COST * turnover,
            "large": (share * returns).sum(axis=1, skipna=False),
            "market": market.reindex(returns.index),
        }
    ).loc[START:]
    if frame.isna().any().any():
        raise ValueError("a region has a missing month")
    return frame


def _summary(frame: pd.DataFrame) -> GapResult:
    market, large = frame["winners"] - frame["market"], frame["winners"] - frame["large"]
    return GapResult(
        yearly_vs_market=float(market.mean() * 12.0),
        yearly_vs_large=float(large.mean() * 12.0),
        ratio_vs_market=float(market.mean() / market.std() * 12.0**0.5),
        p_vs_market=one_sided_p(market),
        p_vs_large=one_sided_p(large),
        recent_yearly_vs_market=float(market.loc[RECENT:].mean() * 12.0),
    )


def run_once(regions: Mapping[str, pd.DataFrame], us_market: pd.Series) -> AbroadResult:
    """The regions in equal parts. Only `together` decides."""
    frames = list(regions.values())
    if any(not frame.index.equals(frames[0].index) for frame in frames):
        raise ValueError("the regions cover different months")
    average = sum(frames[1:], frames[0]) / len(frames)
    together = _summary(average)
    return AbroadResult(
        start=str(average.index[0]),
        end=str(average.index[-1]),
        together=together,
        by_region={name: _summary(frame) for name, frame in regions.items()},
        yearly_vs_us_market=float(
            (average["winners"] - us_market.reindex(average.index)).mean() * 12.0
        ),
        supported=max(together.p_vs_market, together.p_vs_large) <= ALPHA
        and together.recent_yearly_vs_market > 0.0,
    )
