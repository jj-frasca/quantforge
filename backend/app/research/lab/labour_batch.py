"""One fixed batch of three industry ideas from employment data (ADR-506)."""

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

START = pd.Period("1991-05", "M")
END = pd.Period("2026-10", "M")
MIDDLE = pd.Period("2009-01", "M")
KNOWN_AFTER = 3
MIN_INDUSTRIES = 30
ALPHA = 0.05
REASONS = {
    "slow_hiring": "Companies hire most when they are too hopeful, and later returns disappoint.",
    "longer_hours": "Hours rise before hiring does, so they show demand before profits do.",
    "slow_wages": "Pay that rises slowly leaves more profit than investors expect.",
}


class IdeaResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    yearly_return: float
    yearly_vs_market: float
    ratio_vs_market: float
    p_vs_market: float
    adjusted_p: float
    first_half_vs_market: float
    second_half_vs_market: float
    yearly_turnover: float
    equal_parts_vs_all_equal: float
    supported: bool


class LabourResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, IdeaResult]


def scores(table: Mapping[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Changes over a year, from data published by each month's end. The highest are held."""
    rows = table["jobs"]
    if len(rows) != (rows.index[-1] - rows.index[0]).n + 1:
        raise ValueError("months must be consecutive")
    yearly = {
        name: (frame / frame.shift(12) - 1.0).shift(KNOWN_AFTER) for name, frame in table.items()
    }
    return {
        "slow_hiring": -yearly["jobs"],
        "longer_hours": yearly["hours"],
        "slow_wages": -yearly["wages"],
    }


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


def run_once(industries: IndustryPanel, table: Mapping[str, pd.DataFrame]) -> LabourResult:
    industries = industries.until(END)
    index, names = industries.value.index, industries.value.columns
    everything, _ = _hold(industries, target_weights(industries, None))
    market = industries.market.loc[START:]
    found: dict[str, dict[str, float]] = {}
    for idea, score in scores(table).items():
        if not set(score.columns) <= set(names):
            raise ValueError("the table has an unknown industry")
        ranked = score.reindex(index=index, columns=names)
        if (ranked.loc[START - 1 : END - 1].notna().sum(axis=1) < MIN_INDUSTRIES).any():
            raise ValueError(f"{idea}: a month has too few ranked industries")
        chosen = target_weights(industries, ranked)
        weights = by_value(industries, chosen)
        net, turnover = _hold(industries, weights)
        gap = net - market
        equal, _ = _hold(industries, chosen)
        found[idea] = {
            "yearly_return": float(net.mean() * 12.0),
            "yearly_vs_market": float(gap.mean() * 12.0),
            "ratio_vs_market": float(gap.mean() / gap.std() * 12.0**0.5),
            "p_vs_market": one_sided_p(gap),
            "first_half_vs_market": float(gap.loc[:MIDDLE].mean() * 12.0),
            "second_half_vs_market": float(gap.loc[MIDDLE + 1 :].mean() * 12.0),
            "yearly_turnover": turnover,
            "equal_parts_vs_all_equal": float((equal - everything).mean() * 12.0),
        }
    adjusted = holm([values["p_vs_market"] for values in found.values()])
    ideas = {
        idea: IdeaResult(
            **values,
            adjusted_p=p,
            supported=p <= ALPHA
            and values["first_half_vs_market"] > 0.0
            and values["second_half_vs_market"] > 0.0,
        )
        for (idea, values), p in zip(found.items(), adjusted, strict=True)
    }
    return LabourResult(start=str(market.index[0]), end=str(market.index[-1]), ideas=ideas)
