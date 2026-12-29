"""Cash parked in the shares of companies being bought for cash, judged once (ADR-580)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import one_sided_p

LEAST_SPREAD = 0.01
MOST_SPREAD = 0.20
MOST_EACH = 0.05
SLOTS = 40
COST = 0.002
PAYMENT_COST = 0.001
FUTURES_COST = 0.003
LIMIT = 0.05
# With this idea the ledger holds 225.
IDEAS_TRIED = 225
LEAST_POINTS = 0.5

REASONS = {
    "cash_deals": "Holders sell after a cash offer rather than wait and bear the risk of failure.",
}


class CashDealsResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    deals: int
    paid: int
    months: int
    average_holdings: float
    average_gain: float
    share_with_loss: float
    worst_month: float
    correlation_with_shares: float
    points_a_year: float
    p_more_return: float
    points_beyond_shares: float
    p_vs_market: float
    first_half_points: float
    second_half_points: float
    since_2021_points: float
    supported: bool
    lead: bool


class CashDealsLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, CashDealsResult]


def chosen(deals: pd.DataFrame) -> pd.DataFrame:
    """Deals bought at the first close, in order, while fewer than SLOTS are held."""
    spread = deals["offer"] / deals["buy_price"] - 1.0
    fits = deals[(spread >= LEAST_SPREAD) & (spread <= MOST_SPREAD)]
    fits = fits.sort_values(["buy_day", "deal"], ignore_index=True)
    ends: list[pd.Timestamp] = []
    kept = []
    for row in fits.itertuples():
        ends = [end for end in ends if end >= row.buy_day]
        if len(ends) < SLOTS:
            ends.append(row.end_day)
            kept.append(row.Index)
    return fits.loc[kept].reset_index(drop=True)


def held_returns(bought: pd.DataFrame, prices: pd.DataFrame, bills: pd.Series) -> pd.DataFrame:
    """Return of each deal in each month it is held; idle days of a month earn bills."""
    closes = dict(iter(prices.sort_values("day").groupby("deal")))
    found = pd.DataFrame(np.nan, index=bills.index, columns=bought["deal"].tolist())
    for row in bought.itertuples():
        seen = closes.get(row.deal)
        mark = row.buy_price
        first, last = row.buy_day.to_period("M"), row.end_day.to_period("M")
        for month in pd.period_range(first, min(last, bills.index[-1]), freq="M"):
            if month == last:
                value = row.end_price * (1.0 - (PAYMENT_COST if row.paid else COST))
            else:
                value = mark
                if seen is not None:
                    days = seen["day"]
                    inside = seen[(days > row.buy_day) & (days.dt.to_period("M") == month)]
                    value = inside["close"].iloc[-1] if len(inside) else mark
            size = month.days_in_month
            begin = row.buy_day.day if month == first else 0
            finish = row.end_day.day if month == last else size
            idle = 1.0 - max(finish - begin, 0) / size
            cost = COST if month == first else 0.0
            found.at[month, row.deal] = value / mark - 1.0 - cost + idle * bills[month]
            mark = value
    return found


def account(held: pd.DataFrame, bills: pd.Series) -> pd.Series:
    """The account's month: equal parts in the deals, at most 5 % each, and the rest in bills."""
    count = held.notna().sum(axis=1)
    part = 1.0 / count.clip(lower=1.0 / MOST_EACH)
    return held.sum(axis=1) * part + (1.0 - count * part) * bills


def beyond_shares(points: pd.Series, shares: pd.Series) -> pd.Series:
    """The gain less what the same swings in US shares would have paid."""
    slope = float(np.cov(points, shares)[0, 1] / np.var(shares, ddof=1))
    return points - slope * shares


def look(
    deals: pd.DataFrame,
    prices: pd.DataFrame,
    bills: pd.Series,
    shares: pd.Series,
    start: str,
    end: str,
) -> CashDealsLook:
    """`shares` is the monthly return of US shares over bills."""
    bought = chosen(deals)
    held = held_returns(bought, prices, bills).loc[start:end]
    bills, shares = bills.loc[start:end], 100.0 * shares.loc[start:end]
    points = 100.0 * (account(held, bills) - bills - FUTURES_COST / 12.0)
    own = beyond_shares(points, shares)
    half = len(points) // 2
    halves = float(own.iloc[:half].mean() * 12.0), float(own.iloc[half:].mean() * 12.0)
    more, p = one_sided_p(points), one_sided_p(own)
    worse = max(more, p)
    supported = worse <= LIMIT and min(halves) > 0.0
    yearly = float(points.mean() * 12.0)
    gain = bought["end_price"] / bought["buy_price"] - 1.0
    result = CashDealsResult(
        deals=len(bought),
        paid=int(bought["paid"].sum()),
        months=len(points),
        average_holdings=float(held.notna().sum(axis=1).mean()),
        average_gain=float(gain.mean()),
        share_with_loss=float((gain < 0.0).mean()),
        worst_month=float(points.min()),
        correlation_with_shares=float(np.corrcoef(points, shares)[0, 1]),
        points_a_year=yearly,
        p_more_return=more,
        points_beyond_shares=float(own.mean() * 12.0),
        p_vs_market=worse,
        first_half_points=halves[0],
        second_half_points=halves[1],
        since_2021_points=float(np.nan_to_num(own.loc["2021-01":].mean()) * 12.0),
        supported=supported,
        lead=supported and worse <= LIMIT / IDEAS_TRIED and yearly >= LEAST_POINTS,
    )
    return CashDealsLook(start=start, end=end, ideas={"cash_deals": result})
