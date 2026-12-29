"""One fixed batch of three ideas about news from customers and suppliers (ADR-510)."""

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

START = pd.Period("1975-01", "M")
END = pd.Period("2026-10", "M")
STUDIED_UNTIL = pd.Period("2005-12", "M")
MIN_INDUSTRIES = 30
ALPHA = 0.05
# The year each table was printed. It is used from the end of that December.
PRINTED = {1967: 1974, 1972: 1979, 1977: 1984, 1982: 1991, 1987: 1994, 1992: 1997}
# Some of Ken French's industries share one of the bureau's, so they share a score.
SHARED = {
    "Food": ("Food", "Soda", "Beer"),
    "LabEq": ("LabEq", "MedEq"),
    "Trade": ("Whlsl", "Rtail"),
    "Money": ("Banks", "Insur", "Fin"),
    "BusSv": ("BusSv", "Softw"),
}
ALONE = [
    "Agric",
    "Mines",
    "Coal",
    "Oil",
    "Cnstr",
    "Guns",
    "Smoke",
    "Txtls",
    "Clths",
    "BldMt",
    "Hshld",
    "Paper",
    "Boxes",
    "Books",
    "Chems",
    "Drugs",
    "Rubbr",
    "Steel",
    "FabPr",
    "Mach",
    "Hardw",
    "ElcEq",
    "Chips",
    "Autos",
    "Aero",
    "Ships",
    "Toys",
    "Trans",
    "Telcm",
    "Util",
    "RlEst",
    "PerSv",
    "Meals",
    "Fun",
    "Hlth",
]
GROUPS: dict[str, tuple[str, ...]] = {**{name: (name,) for name in ALONE}, **SHARED}
REASONS = {
    "customers_month": "Good news for an industry's customers reaches its own price a month late.",
    "suppliers_month": "Good news for an industry's suppliers reaches its own price a month late.",
    "partners_year": "The same news spreads over many months, and is cheaper to follow slowly.",
}


class LinkedIdea(BaseModel):
    model_config = ConfigDict(frozen=True)

    yearly_return: float
    yearly_vs_market: float
    ratio_vs_market: float
    p_vs_market: float
    adjusted_p: float
    studied_years_vs_market: float
    later_years_vs_market: float
    yearly_vs_linked_industries: float
    by_value_vs_market: float
    yearly_turnover: float
    supported: bool


class LinkedResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    linked_industries_vs_market: float
    ideas: dict[str, LinkedIdea]


def group_returns(industries: IndustryPanel) -> pd.DataFrame:
    """Each group's return, weighted by its industries' value at the start of the month."""
    size = (industries.firms * industries.size).where(industries.value.notna())
    found = {}
    for group, members in GROUPS.items():
        part = size[list(members)]
        total = part.sum(axis=1)
        gain = (industries.value[list(members)] * part).sum(axis=1)
        found[group] = gain / total.where(total > 0.0)
    return pd.DataFrame(found)


def _news(returns: Array, links: Array) -> Array:
    """Average return of each row's partners, over the partners that have one."""
    known = np.isfinite(returns)
    weight = known.astype(np.float64) @ links.T
    total = np.where(known, returns, 0.0) @ links.T
    return np.where(weight > 0.0, total / np.where(weight > 0.0, weight, 1.0), np.nan)


def to_industries(industries: IndustryPanel, groups: pd.DataFrame) -> pd.DataFrame:
    """Gives every industry the figure of its group."""
    found = {name: groups[group] for group, members in GROUPS.items() for name in members}
    return pd.DataFrame(found).reindex(columns=industries.value.columns)


def scores(
    industries: IndustryPanel, sales: pd.DataFrame, printed: Mapping[int, int] = PRINTED
) -> dict[str, pd.DataFrame]:
    """What each industry's customers and suppliers earned, by the newest table in print."""
    if set(sales["table"]) != set(printed):
        raise ValueError("the sales must cover every registered table")
    if (sales["seller"] == sales["buyer"]).any() or not (sales["value"] > 0.0).all():
        raise ValueError("sales must be positive and between different groups")
    month = group_returns(industries)
    year = np.log1p(month).rolling(12).sum()
    names = list(GROUPS)
    empty = pd.DataFrame(np.nan, month.index, names)
    found = {idea: empty.copy() for idea in REASONS}
    for table, year_printed in sorted(printed.items()):
        rows = sales[sales["table"] == table]
        matrix = rows.pivot(index="seller", columns="buyer", values="value")
        sold = matrix.reindex(index=names, columns=names).fillna(0.0).to_numpy(np.float64)
        now = month.index >= pd.Period(f"{year_printed}-12", "M")
        for idea, links in (("customers_month", sold), ("suppliers_month", sold.T)):
            found[idea].loc[now] = _news(month.to_numpy(np.float64)[now], links)
        both = [_news(year.to_numpy(np.float64)[now], links) for links in (sold, sold.T)]
        found["partners_year"].loc[now] = (both[0] + both[1]) / 2.0
    return {idea: to_industries(industries, frame) for idea, frame in found.items()}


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


def run_once(industries: IndustryPanel, sales: pd.DataFrame) -> LinkedResult:
    industries = industries.until(END)
    index, names = industries.value.index, industries.value.columns
    linked = [name for members in GROUPS.values() for name in members]
    if not set(linked) <= set(names):
        raise ValueError("the returns lack a linked industry")
    live = (industries.value[linked].notna() & (industries.firms[linked] > 0)).to_numpy()
    everyone = np.zeros((len(index), len(names)))
    everyone[:, names.get_indexer(linked)] = live / np.maximum(live.sum(axis=1, keepdims=True), 1)
    peers, _ = _hold(industries, everyone)
    market = industries.market.loc[START:]
    usable = pd.DataFrame(live, index, linked).loc[START - 1 : END - 1]
    found: dict[str, dict[str, float]] = {}
    for idea, score in scores(industries, sales).items():
        ready = score.loc[START - 1 : END - 1, linked].notna() & usable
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
            "studied_years_vs_market": _yearly(gap.loc[:STUDIED_UNTIL]),
            "later_years_vs_market": _yearly(gap.loc[STUDIED_UNTIL + 1 :]),
            "yearly_vs_linked_industries": _yearly(net - peers),
            "by_value_vs_market": _yearly(by_size - market),
            "yearly_turnover": turnover,
        }
    adjusted = holm([values["p_vs_market"] for values in found.values()])
    ideas = {
        idea: LinkedIdea(
            **values,
            adjusted_p=p,
            supported=p <= ALPHA
            and values["studied_years_vs_market"] > 0.0
            and values["later_years_vs_market"] > 0.0
            and values["yearly_vs_linked_industries"] > 0.0,
        )
        for (idea, values), p in zip(found.items(), adjusted, strict=True)
    }
    return LinkedResult(
        start=str(market.index[0]),
        end=str(market.index[-1]),
        linked_industries_vs_market=_yearly(peers - market),
        ideas=ideas,
    )
