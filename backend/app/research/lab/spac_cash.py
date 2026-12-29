"""Cash parked in blank-cheque companies' shares below their trust value, judged once (ADR-579)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import one_sided_p

DISCOUNT = 0.01
BROKEN = 0.10  # a price this far below the trust value is taken for an error or a finished merger
SLOTS = 40
MOST_EACH = 0.05
COST = 0.002
REDEEM_COST = 0.001
TAX = 0.21
FUTURES_COST = 0.003
LIMIT = 0.05
# With this idea the ledger holds 224.
IDEAS_TRIED = 224
LEAST_POINTS = 0.5

REASONS = {
    "spac_cash": "Holders of blank-cheque companies sell below the cash they could take out.",
}


class SpacCashResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    companies: int
    purchases: int
    months: int
    average_holdings: float
    invested_share: float
    worst_month: float
    points_a_year: float
    p_vs_market: float
    first_half_points: float
    second_half_points: float
    since_2023_points: float
    supported: bool
    lead: bool


class SpacCashLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, SpacCashResult]


def known_values(values: pd.DataFrame, ends: pd.DataFrame, bills: pd.Series) -> pd.DataFrame:
    """Trust value a share at each month-end, from reports filed by then and grown with bills."""
    months = bills.index
    closing = months.to_timestamp(how="end")
    foreign = ends.set_index("spac")["foreign"]
    found = {}
    for spac, rows in values.sort_values("quarter").groupby("spac"):
        grown = (1.0 + bills * (1.0 if foreign[spac] else 1.0 - TAX)).cumprod()
        path = pd.Series(np.nan, index=months)
        for row in rows.itertuples():
            before = grown[: row.quarter.to_period("M")]
            base = before.iloc[-1] if len(before) else 1.0
            path = path.where(closing < row.known, row.value * grown / base)
        found[spac] = path
    return pd.DataFrame(found)


def trades(
    prices: pd.DataFrame, values: pd.DataFrame, ends: pd.DataFrame, bills: pd.Series
) -> pd.DataFrame:
    """Return of each holding in each month, after costs; empty where nothing is held."""
    worth = known_values(values, ends, bills)
    prices = prices.sort_values("day")
    grouped = prices.groupby([prices["day"].dt.to_period("M"), "spac"])["close"]
    none = pd.DataFrame(index=bills.index, columns=worth.columns, dtype=float)
    first, last = (
        side.unstack().reindex(index=bills.index, columns=worth.columns)
        for side in (grouped.first(), grouped.last())
    )
    ratio = last / worth
    end = ends.set_index("spac")
    out = end["paid"].fillna(end["stop"]).dt.to_period("M")
    found = none.copy()
    held: dict[int, float] = {}
    for before, month in zip(bills.index[:-1], bills.index[1:], strict=True):
        for spac, mark in list(held.items()):
            sale = first.at[month, spac]
            if out[spac] <= month:
                payoff = end.at[spac, "payoff"]
                close = last.at[month, spac]
                unpaid = mark if np.isnan(close) else close
                price, cost = (unpaid, COST) if np.isnan(payoff) else (payoff, REDEEM_COST)
            elif mark >= worth.at[before, spac] and not np.isnan(sale):
                price, cost = sale, COST
            else:
                close = last.at[month, spac]
                price, cost = (mark if np.isnan(close) else close), 0.0
                held[spac] = price
            found.at[month, spac] = price / mark - 1.0 - cost
            if cost:
                del held[spac]
        cheap = ratio.loc[before]
        cheap = cheap[(cheap <= 1.0 - DISCOUNT) & (cheap >= 1.0 - BROKEN)].sort_values(
            kind="stable"
        )
        wanted = [spac for spac in cheap.index if np.isnan(found.at[month, spac])]
        for spac in wanted[: SLOTS - len(held)]:
            price = first.at[month, spac] / worth.at[before, spac]
            if 1.0 - BROKEN <= price <= 1.0 - DISCOUNT and out[spac] > month:
                held[spac] = last.at[month, spac]
                found.at[month, spac] = held[spac] / first.at[month, spac] - 1.0 - COST
    return found


def account(held: pd.DataFrame, bills: pd.Series) -> pd.Series:
    """The account's month: equal parts in the holdings, at most 5 % each, and the rest in bills."""
    count = held.notna().sum(axis=1)
    part = 1.0 / count.clip(lower=1.0 / MOST_EACH)
    return held.sum(axis=1) * part + (1.0 - count * part) * bills


def look(
    prices: pd.DataFrame,
    values: pd.DataFrame,
    ends: pd.DataFrame,
    bills: pd.Series,
    start: str,
    end: str,
) -> SpacCashLook:
    held = trades(prices, values, ends, bills).loc[start:end]
    bills = bills.loc[start:end]
    points = 100.0 * (account(held, bills) - bills - FUTURES_COST / 12.0)
    half = len(points) // 2
    halves = float(points.iloc[:half].mean() * 12.0), float(points.iloc[half:].mean() * 12.0)
    yearly = float(points.mean() * 12.0)
    p = one_sided_p(points)
    supported = p <= LIMIT and min(halves) > 0.0
    count = held.notna().sum(axis=1)
    result = SpacCashResult(
        companies=int(held.notna().any().sum()),
        purchases=int((held.notna() & held.shift().isna()).sum().sum()),
        months=len(points),
        average_holdings=float(count.mean()),
        invested_share=float((count * MOST_EACH).clip(upper=1.0).mean()),
        worst_month=float(points.min()),
        points_a_year=yearly,
        p_vs_market=p,
        first_half_points=halves[0],
        second_half_points=halves[1],
        since_2023_points=float(np.nan_to_num(points.loc["2023-01":].mean()) * 12.0),
        supported=supported,
        lead=supported and p <= LIMIT / IDEAS_TRIED and yearly >= LEAST_POINTS,
    )
    return SpacCashLook(start=start, end=end, ideas={"spac_cash": result})
