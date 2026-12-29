"""Do the published company estimates predict returns? A frozen forward test (ADR-507)."""

import json
from collections.abc import Mapping, Sequence
from math import sqrt
from pathlib import Path

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict
from scipy import stats

from app.research.equity.shortlist import read_entries, shortlisted

Array = npt.NDArray[np.float64]
FIRST_MONTH = pd.Period("2027-01", "M")
# One-sided limits for three looks with a 5 % error rate overall (O'Brien-Fleming).
LIMITS = {12: 0.0015, 24: 0.0181, 36: 0.0436}
TRADING_COST = 0.001
MIN_NAMES = 100
# Months are treated as if each repeats at least this much of the one before.
LEAST_TOGETHER = 0.2
MOST_TOGETHER = 0.9
# A pass is firm if it also holds when months repeat this much of the one before.
FIRM_TOGETHER = 0.4
OPENING_DAY = "2026-12-31"
# An opening price further than this from the estimate's price is a split or a mistake.
MOST_CHANGE = 3.0
# A second kind of share in a company that the list already holds.
SECOND_SHARES = ("CENT",)
PREDICTORS = ("base", "corrected", "cheapness")


class Verdict(BaseModel):
    model_config = ConfigDict(frozen=True)

    monthly_mean: float
    together: float
    p: float
    passed: bool
    firm: bool


class OtherRanking(BaseModel):
    """Another measure's average rank correlation, and the estimate's for the same companies."""

    model_config = ConfigDict(frozen=True)

    companies: int
    average: float
    estimate_average: float


class Outcome(BaseModel):
    model_config = ConfigDict(frozen=True)

    months: int
    limit: float
    companies_at_start: int
    companies_ended: int
    ranking: Verdict
    shortlist_vs_index: Verdict
    shortlist_yearly: float
    index_yearly: float
    all_companies_yearly: float
    other_rankings: dict[str, OtherRanking]
    below_bear: float | None
    above_bull: float | None


def freeze(root: Path) -> pd.DataFrame:
    """One row for each company's latest published estimate."""
    entries = read_entries(root)
    listed = {entry.symbol for entry in shortlisted(entries)}
    rows = []
    for entry in entries:
        inputs = json.loads((root / entry.folder / "inputs.json").read_text())
        result = json.loads((root / entry.folder / "result.json").read_text())
        business = inputs["price"] * inputs["shares"] + inputs["debt"] - inputs["cash"]
        earnings = inputs["revenue"] * inputs["current_margin"]
        rows.append(
            {
                "symbol": entry.symbol,
                "folder": entry.folder,
                "price": entry.price,
                "bear": entry.bear,
                "base": entry.base,
                "bull": result["bull"]["annual_return"],
                "corrected": None if entry.corrected is None else entry.corrected[0],
                "cheapness": earnings / business if business > 0.0 else None,
                "shortlisted": entry.symbol in listed,
            }
        )
    return pd.DataFrame(rows).set_index("symbol").sort_index()


def opening_prices(table: pd.DataFrame, forecasts: pd.DataFrame) -> pd.Series:
    """The close of `OPENING_DAY` for every frozen company, from `symbol`, `date` and `price`."""
    if list(table.columns) != ["symbol", "date", "price"]:
        raise ValueError("opening prices need the columns symbol, date and price")
    if not table["symbol"].is_unique or set(table["symbol"]) != set(forecasts.index):
        raise ValueError("opening prices must list each frozen company once")
    if not (table["date"].astype(str) == OPENING_DAY).all():
        raise ValueError(f"every opening price must be the close of {OPENING_DAY}")
    prices = pd.to_numeric(table.set_index("symbol")["price"], errors="coerce").astype(float)
    change = prices / forecasts["price"]
    odd = change.index[~change.between(1.0 / MOST_CHANGE, MOST_CHANGE)]
    if len(odd):
        raise ValueError(f"check for a split or a mistake: {', '.join(odd)}")
    return prices


def check_returns(returns: pd.DataFrame, ended: Mapping[str, pd.Period]) -> None:
    """Every company has a return each month until the month it stopped trading, and none after."""
    for symbol, month in ended.items():
        if symbol not in returns.columns:
            raise ValueError(f"{symbol} is not a frozen company")
        if month not in returns.index:
            raise ValueError(f"{symbol} ended outside the measured months")
    if np.isinf(returns.to_numpy(dtype=np.float64)).any():
        raise ValueError("returns must be finite")
    for symbol, column in returns.items():
        last = ended.get(str(symbol), returns.index[-1])
        if not np.array_equal(column.notna(), returns.index <= last):
            raise ValueError(f"{symbol}: a month is missing, or the company ended unrecorded")
    if (returns < -1.0).any().any():
        raise ValueError("a return is below -100 %")


def monthly_ranks(estimate: pd.Series, returns: pd.DataFrame) -> pd.Series:
    """Rank correlation of the frozen estimate with each month's returns."""
    known = estimate.dropna().astype(float)
    out = {}
    for month, row in returns.iterrows():
        both = row[known.index].dropna()
        if len(both) < MIN_NAMES:
            raise ValueError(f"{month}: only {len(both)} companies")
        out[month] = float(stats.spearmanr(known[both.index], both).statistic)
    return pd.Series(out)


def held(returns: pd.DataFrame, index: pd.Series) -> pd.Series:
    """Equal parts bought once. Money from a company that ends goes into the index."""
    filled = returns.apply(lambda column: column.fillna(index))
    wealth = (1.0 - TRADING_COST) * (1.0 + filled).cumprod().mean(axis=1)
    return wealth / wealth.shift(1, fill_value=1.0) - 1.0


def verdict(monthly: pd.Series, limit: float, *, allowed: bool = True) -> Verdict:
    """A one-sided t-test that allows for months that move together."""
    gap = monthly.to_numpy(dtype=np.float64) - float(monthly.mean())
    repeated = float((gap[1:] * gap[:-1]).sum() / (gap**2).sum())
    together = min(max(repeated, LEAST_TOGETHER), MOST_TOGETHER)
    mean = float(monthly.mean())

    def chance(repeat: float) -> float:
        error = float(monthly.std(ddof=1)) * sqrt((1.0 + repeat) / (1.0 - repeat) / len(gap))
        return float(stats.t.sf(mean / error, len(gap) - 1))

    p = chance(together)
    passed = allowed and p <= limit
    firm = passed and chance(max(together, FIRM_TOGETHER)) <= limit
    return Verdict(monthly_mean=mean, together=together, p=p, passed=passed, firm=firm)


def yearly(monthly: pd.Series) -> float:
    return float((1.0 + monthly).prod() ** (12.0 / len(monthly)) - 1.0)


def beats(portfolio: pd.Series, index: pd.Series, limit: float, *, allowed: bool) -> Verdict:
    """The average monthly gap must pass, and the portfolio must also have grown more."""
    ahead = yearly(portfolio) > yearly(index)
    return verdict(portfolio - index, limit, allowed=allowed and ahead)


def compare(forecasts: pd.DataFrame, returns: pd.DataFrame, name: str) -> OtherRanking:
    known = forecasts[name].dropna().index
    return OtherRanking(
        companies=len(known),
        average=float(monthly_ranks(forecasts[name], returns).mean()),
        estimate_average=float(monthly_ranks(forecasts.loc[known, "base"], returns).mean()),
    )


def outside_cases(
    forecasts: pd.DataFrame,
    returns: pd.DataFrame,
    opening: pd.Series,
    ended: Mapping[str, pd.Period],
) -> tuple[float, float]:
    """Shares of the companies still trading that ended below their bear or above their bull case.

    The cases start from the price in the estimate, and the returns from the opening price.
    """
    names = [name for name in forecasts.index if name not in ended]
    start = opening[names] / forecasts.loc[names, "price"]
    grown = start * (1.0 + returns[names]).prod()
    gained = grown ** (12.0 / len(returns)) - 1.0
    return (
        float((gained < forecasts.loc[names, "bear"]).mean()),
        float((gained > forecasts.loc[names, "bull"]).mean()),
    )


def look(
    forecasts: pd.DataFrame,
    returns: pd.DataFrame,
    index: pd.Series,
    ended: Mapping[str, pd.Period],
    opening: pd.Series,
    earlier: Sequence[Outcome] = (),
) -> Outcome:
    """One of the three planned looks. `earlier` holds the results of the looks before it."""
    months = len(returns)
    if months not in LIMITS or [o.months for o in earlier] != [m for m in LIMITS if m < months]:
        raise ValueError("only the planned looks are allowed, in order")
    if not returns.index.equals(pd.period_range(FIRST_MONTH, periods=months, freq="M")):
        raise ValueError(f"returns must be consecutive months from {FIRST_MONTH}")
    if not index.index.equals(returns.index) or not (
        np.isfinite(index).all() and (index > -1.0).all()
    ):
        raise ValueError("the index must cover the same months")
    if set(returns.columns) != set(forecasts.index):
        raise ValueError("the returns must cover exactly the frozen companies")
    check_returns(returns, ended)
    if set(opening.index) != set(forecasts.index) or not (
        np.isfinite(opening).all() and (opening > 0.0).all()
    ):
        raise ValueError("every frozen company needs an opening price")
    forecasts = forecasts.drop(index=[name for name in SECOND_SHARES if name in forecasts.index])
    ended = {name: month for name, month in ended.items() if name in forecasts.index}
    returns = returns[forecasts.index]
    limit = LIMITS[months]
    ranking = verdict(monthly_ranks(forecasts["base"], returns), limit)
    known = ranking.passed or any(o.ranking.passed for o in earlier)
    listed = held(returns.loc[:, forecasts["shortlisted"]], index)
    below = above = None
    if months == max(LIMITS):
        below, above = outside_cases(forecasts, returns, opening, ended)
    return Outcome(
        months=months,
        limit=limit,
        companies_at_start=len(forecasts),
        companies_ended=len(ended),
        ranking=ranking,
        shortlist_vs_index=beats(listed, index, limit, allowed=known),
        shortlist_yearly=yearly(listed),
        index_yearly=yearly(index),
        all_companies_yearly=yearly(held(returns, index)),
        other_rankings={name: compare(forecasts, returns, name) for name in PREDICTORS[1:]},
        below_bear=below,
        above_bull=above,
    )
