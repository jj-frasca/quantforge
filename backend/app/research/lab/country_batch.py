"""One fixed batch of four ideas for choosing countries, for a US investor (ADR-509)."""

from collections.abc import Mapping

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import holm, one_sided_p

HOME = "USA"
START, MIDDLE, END = 1960, 1989, 2020
HOLD = 5
MIN_RANKED = 12
TRADING_COST = 0.005
DIVIDEND_TAX = 0.15
ALPHA = 0.05
FIELDS = ("total", "dividend", "dividend_yield", "currency", "loans", "output", "investment")
REASONS = {
    "high_dividends": "Investors give up on countries with poor prospects and price them too low.",
    "old_losers": "Investors overreact to several bad years in a country.",
    "little_credit": "Fast lending brings easy profits first, and losses later.",
    "little_building": "Countries that invest much more than before later earn less on it.",
}


class CountryIdea(BaseModel):
    model_config = ConfigDict(frozen=True)

    yearly_return: float
    yearly_vs_us: float
    ratio_vs_us: float
    p_vs_us: float
    adjusted_p: float
    first_half_vs_us: float
    second_half_vs_us: float
    growth_vs_us: float
    yearly_vs_all_countries: float
    p_vs_all_countries: float
    share_in_us: float
    yearly_turnover: float
    supported: bool


class CountryResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: int
    end: int
    all_countries_vs_us: float
    ideas: dict[str, CountryIdea]


def dollar_returns(data: Mapping[str, pd.DataFrame], tax: float) -> pd.DataFrame:
    """Total returns in US dollars, after `tax` on the dividends of other countries.

    A missing dividend is taken to be the middle one of that year.
    """
    dividend = data["dividend"].copy()
    dividend = dividend.apply(lambda year: year.fillna(year.median()), axis=1)
    dividend[HOME] = 0.0
    currency = data["currency"]
    return (1.0 + data["total"] - tax * dividend) * currency.shift(1) / currency - 1.0


def scores(data: Mapping[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Scores known at each year's end. The highest are held. Economic data waits a year more."""
    years = data["total"].index
    if len(years) != years[-1] - years[0] + 1:
        raise ValueError("years must be consecutive")
    credit = data["loans"] / data["output"]
    return {
        "high_dividends": data["dividend_yield"],
        "old_losers": -(1.0 + dollar_returns(data, 0.0)).rolling(5).apply(np.prod, raw=True),
        "little_credit": -(credit - credit.shift(3)).shift(1),
        "little_building": -(data["investment"] - data["investment"].shift(3)).shift(1),
    }


def choose(score: pd.DataFrame) -> npt.NDArray[np.float64]:
    """Equal parts of the best countries at each year's end from `START` - 1 on."""
    decisions = score.loc[START - 1 : END - 1]
    if (decisions.notna().sum(axis=1) < MIN_RANKED).any():
        raise ValueError("a year has too few ranked countries")
    best = decisions.rank(axis=1, ascending=False, method="first") <= HOLD
    weights: npt.NDArray[np.float64] = best.to_numpy(dtype=np.float64) / HOLD
    return weights


def _hold(returns: pd.DataFrame, weights: npt.NDArray[np.float64]) -> tuple[pd.Series, float]:
    net, traded = funded_returns(returns.to_numpy(dtype=np.float64), weights, TRADING_COST)
    return pd.Series(net, index=returns.index), float(traded[1:].mean() / 2.0)


def _growth(returns: pd.Series) -> float:
    return float((1.0 + returns).prod() ** (1.0 / len(returns)) - 1.0)


def run_once(data: Mapping[str, pd.DataFrame]) -> CountryResult:
    """Each table in `data` has a row for every year and a column for every country."""
    if set(data) != set(FIELDS):
        raise ValueError("the data must hold exactly the registered tables")
    countries = data["total"].columns
    if HOME not in countries or any(set(t.columns) != set(countries) for t in data.values()):
        raise ValueError("the tables must cover the same countries, with the United States")
    data = {name: table[countries] for name, table in data.items()}
    returns = dollar_returns(data, DIVIDEND_TAX).loc[START:END]
    if list(returns.index) != list(range(START, END + 1)):
        raise ValueError("the data must cover every test year")
    home = returns[HOME]
    everything, _ = _hold(returns, np.full(returns.shape, 1.0 / len(countries)))
    found: dict[str, dict[str, float]] = {}
    for idea, score in scores(data).items():
        weights = choose(score)
        net, turnover = _hold(returns, weights)
        gap = net - home
        found[idea] = {
            "yearly_return": float(net.mean()),
            "yearly_vs_us": float(gap.mean()),
            "ratio_vs_us": float(gap.mean() / gap.std()),
            "p_vs_us": one_sided_p(gap),
            "first_half_vs_us": float(gap.loc[:MIDDLE].mean()),
            "second_half_vs_us": float(gap.loc[MIDDLE + 1 :].mean()),
            "growth_vs_us": _growth(net) - _growth(home),
            "yearly_vs_all_countries": float((net - everything).mean()),
            "p_vs_all_countries": one_sided_p(net - everything),
            "share_in_us": float(weights[:, countries.get_loc(HOME)].mean()),
            "yearly_turnover": turnover,
        }
    adjusted = holm([values["p_vs_us"] for values in found.values()])
    ideas = {
        idea: CountryIdea(
            **values,
            adjusted_p=p,
            supported=p <= ALPHA
            and all(
                values[name] > 0.0
                for name in (
                    "first_half_vs_us",
                    "second_half_vs_us",
                    "growth_vs_us",
                    "yearly_vs_all_countries",
                )
            ),
        )
        for (idea, values), p in zip(found.items(), adjusted, strict=True)
    }
    return CountryResult(
        start=START,
        end=END,
        all_countries_vs_us=float((everything - home).mean()),
        ideas=ideas,
    )
