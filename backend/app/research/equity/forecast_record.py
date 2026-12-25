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
PREDICTORS = ("base", "corrected", "cheapness")


class Verdict(BaseModel):
    model_config = ConfigDict(frozen=True)

    monthly_mean: float
    p: float
    passed: bool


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
    other_rankings: dict[str, float]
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


def check_returns(returns: pd.DataFrame, ended: Mapping[str, pd.Period]) -> None:
    """Every company has a return each month until the month it stopped trading, and none after."""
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
    mean, spread = float(monthly.mean()), float(monthly.std(ddof=1))
    p = float(stats.t.sf(mean / (spread / sqrt(len(monthly))), len(monthly) - 1))
    return Verdict(monthly_mean=mean, p=p, passed=allowed and p <= limit)


def _yearly(monthly: pd.Series) -> float:
    return float((1.0 + monthly).prod() ** (12.0 / len(monthly)) - 1.0)


def look(
    forecasts: pd.DataFrame,
    returns: pd.DataFrame,
    index: pd.Series,
    ended: Mapping[str, pd.Period],
    earlier: Sequence[Outcome] = (),
) -> Outcome:
    """One of the three planned looks. `earlier` holds the results of the looks before it."""
    months = len(returns)
    if months not in LIMITS or [o.months for o in earlier] != [m for m in LIMITS if m < months]:
        raise ValueError("only the planned looks are allowed, in order")
    if not returns.index.equals(pd.period_range(FIRST_MONTH, periods=months, freq="M")):
        raise ValueError(f"returns must be consecutive months from {FIRST_MONTH}")
    if not index.index.equals(returns.index) or index.isna().any():
        raise ValueError("the index must cover the same months")
    if set(returns.columns) != set(forecasts.index):
        raise ValueError("the returns must cover exactly the frozen companies")
    check_returns(returns, ended)
    returns = returns[forecasts.index]
    limit = LIMITS[months]
    ranking = verdict(monthly_ranks(forecasts["base"], returns), limit)
    known = ranking.passed or any(o.ranking.passed for o in earlier)
    listed = held(returns.loc[:, forecasts["shortlisted"]], index)
    below = above = None
    if months == max(LIMITS):
        gained = returns.apply(lambda column: _yearly(column.fillna(index)))
        below = float((gained < forecasts["bear"]).mean())
        above = float((gained > forecasts["bull"]).mean())
    return Outcome(
        months=months,
        limit=limit,
        companies_at_start=len(forecasts),
        companies_ended=len(ended),
        ranking=ranking,
        shortlist_vs_index=verdict(listed - index, limit, allowed=known),
        shortlist_yearly=_yearly(listed),
        index_yearly=_yearly(index),
        all_companies_yearly=_yearly(held(returns, index)),
        other_rankings={
            name: float(monthly_ranks(forecasts[name], returns).mean()) for name in PREDICTORS[1:]
        },
        below_bear=below,
        above_bull=above,
    )
