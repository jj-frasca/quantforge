"""One look at fixed industry ideas: the test that ADR-529 set and ADR-530 uses again."""

from collections.abc import Mapping, Sequence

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

END = pd.Period("2026-10", "M")
ALPHA = 0.05


class IdeaResult(BaseModel):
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


class OneLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    end: str
    ideas: dict[str, IdeaResult]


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


def look_once(
    industries: IndustryPanel,
    scores: Mapping[str, pd.DataFrame],
    starts: Mapping[str, pd.Period],
    group: Sequence[str],
    least: int,
) -> OneLook:
    """Judge every idea against the market and against `group`, the industries it can choose from."""
    industries = industries.until(END)
    outside = ~industries.value.columns.isin(group)
    live = industries.value.notna() & (industries.firms > 0)
    live.loc[:, outside] = False
    everyone = live.to_numpy() / np.maximum(live.to_numpy().sum(axis=1, keepdims=True), 1)
    found: dict[str, dict[str, float]] = {}
    spans: dict[str, dict[str, str]] = {}
    for idea, score in scores.items():
        start = starts[idea]
        score = score.reindex(industries.value.index)
        ready = (score.notna() & live).loc[start - 1 : END - 1]
        if (ready.sum(axis=1) < least).any():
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
        idea: IdeaResult.model_validate(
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
    return OneLook(end=str(END), ideas=ideas)
