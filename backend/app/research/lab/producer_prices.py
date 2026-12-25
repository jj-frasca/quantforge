"""One fixed batch of three industry ideas from producer prices (ADR-508)."""

from collections.abc import Mapping

import numpy as np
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

START = pd.Period("1964-01", "M")
END = pd.Period("2026-10", "M")
MIDDLE = pd.Period("1995-05", "M")
KNOWN_AFTER = 2
MIN_INDUSTRIES = 20
ALPHA = 0.05
REASONS = {
    "rising_prices": "Industries that can charge more earn more, and investors notice slowly.",
    "wider_margins": "Selling prices that outrun material costs lift profits before reports do.",
    "long_slump": "Years of weak prices drive rivals out, and profits then recover.",
}


class PriceIdea(BaseModel):
    model_config = ConfigDict(frozen=True)

    yearly_return: float
    yearly_vs_market: float
    ratio_vs_market: float
    p_vs_market: float
    adjusted_p: float
    first_half_vs_market: float
    second_half_vs_market: float
    yearly_vs_goods_industries: float
    by_value_vs_market: float
    yearly_turnover: float
    supported: bool


class PriceResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    goods_industries_vs_market: float
    ideas: dict[str, PriceIdea]


def scores(table: Mapping[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Price changes published by each month's end. The highest are held."""
    output, material = table["output"], table["input"]
    if len(output) != (output.index[-1] - output.index[0]).n + 1:
        raise ValueError("months must be consecutive")
    year = output / output.shift(12) - 1.0
    found = {
        "rising_prices": year,
        "wider_margins": year - (material / material.shift(12) - 1.0),
        "long_slump": -(output / output.shift(60) - 1.0),
    }
    return {name: frame.shift(KNOWN_AFTER) for name, frame in found.items()}


def _hold(industries: IndustryPanel, weights: np.ndarray) -> tuple[pd.Series, float]:
    """Net monthly returns from START, and the part of the portfolio replaced each year."""
    first = industries.value.index.get_loc(START)
    months = industries.value.index[first:]
    net, traded = funded_returns(
        industries.value.to_numpy(dtype=np.float64)[first:],
        weights[first - 1 : -1],
        DEFAULT_COST_RATE,
    )
    return pd.Series(net, index=months), float(traded[1:].mean() * 6.0)


def _yearly(gap: pd.Series) -> float:
    return float(gap.mean() * 12.0)


def run_once(industries: IndustryPanel, table: Mapping[str, pd.DataFrame]) -> PriceResult:
    industries = industries.until(END)
    index, names = industries.value.index, industries.value.columns
    goods = table["output"].columns
    if not set(goods) <= set(names):
        raise ValueError("the table has an unknown industry")
    live = (industries.value[goods].notna() & (industries.firms[goods] > 0)).to_numpy()
    all_goods = np.zeros((len(index), len(names)))
    all_goods[:, names.get_indexer(goods)] = live / np.maximum(live.sum(axis=1, keepdims=True), 1)
    peers, _ = _hold(industries, all_goods)
    market = industries.market.loc[START:]
    usable = pd.DataFrame(live, index, goods).loc[START - 1 : END - 1]
    found: dict[str, dict[str, float]] = {}
    for idea, score in scores(table).items():
        ranked = score.reindex(index=index, columns=names)
        ready = ranked.loc[START - 1 : END - 1, goods].notna() & usable
        if (ready.sum(axis=1) < MIN_INDUSTRIES).any():
            raise ValueError(f"{idea}: a month has too few ranked industries")
        weights = target_weights(industries, ranked)
        net, turnover = _hold(industries, weights)
        by_size, _ = _hold(industries, by_value(industries, weights))
        gap = net - market
        found[idea] = {
            "yearly_return": _yearly(net),
            "yearly_vs_market": _yearly(gap),
            "ratio_vs_market": float(gap.mean() / gap.std() * 12.0**0.5),
            "p_vs_market": one_sided_p(gap),
            "first_half_vs_market": _yearly(gap.loc[:MIDDLE]),
            "second_half_vs_market": _yearly(gap.loc[MIDDLE + 1 :]),
            "yearly_vs_goods_industries": _yearly(net - peers),
            "by_value_vs_market": _yearly(by_size - market),
            "yearly_turnover": turnover,
        }
    adjusted = holm([values["p_vs_market"] for values in found.values()])
    ideas = {
        idea: PriceIdea(
            **values,
            adjusted_p=p,
            supported=p <= ALPHA
            and values["first_half_vs_market"] > 0.0
            and values["second_half_vs_market"] > 0.0
            and values["yearly_vs_goods_industries"] > 0.0,
        )
        for (idea, values), p in zip(found.items(), adjusted, strict=True)
    }
    return PriceResult(
        start=str(market.index[0]),
        end=str(market.index[-1]),
        goods_industries_vs_market=_yearly(peers - market),
        ideas=ideas,
    )
