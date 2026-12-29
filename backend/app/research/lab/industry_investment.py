"""One fixed batch of three industry ideas from investment records (ADR-528)."""

from collections.abc import Mapping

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

START = pd.Period("1954-01", "M")
END = pd.Period("2026-10", "M")
MIDDLE = pd.Period("1990-05", "M")
MIN_INDUSTRIES = 30
ALPHA = 0.05
REASONS = {
    "slow_building": "Companies build most when they are too hopeful, and returns then disappoint.",
    "little_capacity": "Years of little building leave too little capacity, so profits recover.",
    "more_research": "Research lowers profit today, so investors may miss what it earns later.",
}


class InvestmentIdea(BaseModel):
    model_config = ConfigDict(frozen=True)

    yearly_return: float
    yearly_vs_market: float
    ratio_vs_market: float
    p_vs_market: float
    adjusted_p: float
    first_half_vs_market: float
    second_half_vs_market: float
    yearly_vs_paired_industries: float
    by_value_vs_market: float
    yearly_turnover: float
    supported: bool


class InvestmentResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    paired_industries_vs_market: float
    ideas: dict[str, InvestmentIdea]


def scores(table: Mapping[str, pd.DataFrame], months: pd.PeriodIndex) -> dict[str, pd.DataFrame]:
    """Each year's figures, used from the end of the next December. The highest are held."""
    total, stock = table["investment"], table["stock"]
    share = table["research"] / total
    for frame in (total, stock, share):
        if (np.diff(frame.index) != 1).any():
            raise ValueError("years must be consecutive")
    found = {
        "slow_building": -(total / total.shift(1).rolling(3).mean()),
        "little_capacity": -(stock / stock.shift(5)),
        "more_research": share - share.shift(5),
    }
    newest = months.year - 1 - (months.month < 12)
    return {idea: frame.reindex(newest).set_axis(months) for idea, frame in found.items()}


def _hold(industries: IndustryPanel, weights: Array) -> tuple[pd.Series, float]:
    """Net monthly returns from START, and the part of the portfolio replaced each year."""
    first = industries.value.index.get_loc(START)
    net, traded = funded_returns(
        industries.value.to_numpy(dtype=np.float64)[first:],
        weights[first - 1 : -1],
        DEFAULT_COST_RATE,
    )
    return pd.Series(net, index=industries.value.index[first:]), float(traded[1:].mean() * 6.0)


def _yearly(gap: pd.Series) -> float:
    return float(gap.mean() * 12.0)


def run_once(industries: IndustryPanel, table: Mapping[str, pd.DataFrame]) -> InvestmentResult:
    industries = industries.until(END)
    index, names = industries.value.index, industries.value.columns
    paired = table["investment"].columns
    if not set(paired) <= set(names):
        raise ValueError("the table has an unknown industry")
    live = (industries.value[paired].notna() & (industries.firms[paired] > 0)).to_numpy()
    everyone = np.zeros((len(index), len(names)))
    everyone[:, names.get_indexer(paired)] = live / np.maximum(live.sum(axis=1, keepdims=True), 1)
    peers, _ = _hold(industries, everyone)
    market = industries.market.loc[START:]
    usable = pd.DataFrame(live, index, paired).loc[START - 1 : END - 1]
    found: dict[str, dict[str, float]] = {}
    for idea, frame in scores(table, index).items():
        score = frame.reindex(columns=names)
        ready = score.loc[START - 1 : END - 1, paired].notna() & usable
        if (ready.sum(axis=1) < MIN_INDUSTRIES).any():
            raise ValueError(f"{idea}: a month has too few ranked industries")
        weights = target_weights(industries, score)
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
            "yearly_vs_paired_industries": _yearly(net - peers),
            "by_value_vs_market": _yearly(by_size - market),
            "yearly_turnover": turnover,
        }
    adjusted = holm([values["p_vs_market"] for values in found.values()])
    ideas = {
        idea: InvestmentIdea(
            **values,
            adjusted_p=p,
            supported=p <= ALPHA
            and values["first_half_vs_market"] > 0.0
            and values["second_half_vs_market"] > 0.0
            and values["yearly_vs_paired_industries"] > 0.0,
        )
        for (idea, values), p in zip(found.items(), adjusted, strict=True)
    }
    return InvestmentResult(
        start=str(market.index[0]),
        end=str(market.index[-1]),
        paired_industries_vs_market=_yearly(peers - market),
        ideas=ideas,
    )
