"""New shares bought from companies at a stated discount, judged once (ADR-576)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import one_sided_p

ACCOUNT = 100_000.0
MOST_A_PURCHASE = 25_000.0
MOST_A_MONTH = 100_000.0
LEAVE = 5  # trading days before the purchase
SELL_FIRST, SELL_LAST = 5, 15  # trading days after it
OLDEST_CLOSE = 10
SALE_COST, SALE_FEE, SHARE_FEE = 0.005, 25.0, 0.12
MARKET_COST = 0.001
LIMIT = 0.05
# With this idea the ledger holds 221.
IDEAS_TRIED = 221
LEAST_POINTS = 0.5

REASONS = {
    "plan_discounts": "Companies sell small holders new shares below the price, up to a limit.",
}


class PlanDiscountResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    purchases: int
    without_close: int
    bought: int
    companies: int
    months: int
    average_gain: float
    average_dollars: float
    share_above_zero: float
    worst_dollars: float
    worst_month: float
    dollars_a_year: float
    points_a_year: float
    p_vs_market: float
    first_half_points: float
    second_half_points: float
    since_2021_points: float
    supported: bool
    lead: bool


class PlanDiscountLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, PlanDiscountResult]


def purchases(plans: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:
    """Every purchase the plans allow. Day 31 stands for the last trading day of a month."""
    rows = []
    for plan in plans.to_dict("records"):
        months = {int(month) for month in str(plan["months"]).split()}
        for month in pd.period_range(plan["first_day"], plan["last_day"], freq="M"):
            if month.month not in months:
                continue
            if plan["day"] == 31:
                place = int(days.searchsorted(month.end_time, side="right")) - 1
            else:
                place = int(
                    days.searchsorted(month.start_time + pd.Timedelta(days=plan["day"] - 1))
                )
            if LEAVE <= place < len(days) - SELL_FIRST:
                bought = days[place]
                if plan["first_day"] <= bought <= plan["last_day"]:
                    rows.append(plan | {"bought": bought, "place": place, "month": month})
    found = pd.DataFrame(rows)
    found["amount"] = found["cap"].clip(upper=MOST_A_PURCHASE).astype(float)
    order = ["month", "discount", "bought", "ticker"]
    found = found.sort_values(order, ascending=[True, False, True, True], ignore_index=True)
    before = found.groupby("month")["amount"].cumsum() - found["amount"]
    found["amount"] = np.minimum(found["amount"], (MOST_A_MONTH - before).clip(lower=0.0))
    return found[found["amount"] > 0.0].reset_index(drop=True)


def _price(row: dict[str, object], closes: pd.Series) -> float:
    last = int(str(row["place"])) + (1 if row["with_day"] else 0)
    span = max(int(str(row["window"])), 1)
    window = closes.iloc[max(last - span, 0) : last].dropna()
    if window.empty and span == 1:
        # SEC closes are not daily, so the last known one stands in for a single day's close.
        window = closes.iloc[max(last - OLDEST_CLOSE, 0) : last].dropna().iloc[-1:]
    if window.empty:
        return float("nan")
    price = (1.0 - float(str(row["discount"]))) * float(window.mean())
    today = closes.iloc[int(str(row["place"]))]
    if float(str(row["least"])) > 0.0 and not np.isnan(today):
        price = max(price, float(str(row["least"])) * float(today))
    return price


def fill(found: pd.DataFrame, closes: pd.DataFrame, market: pd.Series) -> pd.DataFrame:
    """Price paid, day of the sale and dollars gained over the market, for each purchase."""
    prices = closes.reindex(market.index)
    grown = (1.0 + market).cumprod().to_numpy()
    paid, sold, dollars = [], [], []
    for row in found.to_dict("records"):
        place, amount = int(row["place"]), float(row["amount"])
        own = prices[row["ticker"]] if row["ticker"] in prices else pd.Series(np.nan, prices.index)
        price = _price(row, own)
        later = own.iloc[place + SELL_FIRST : place + SELL_LAST + 1].dropna()
        paid.append(price)
        if later.empty or np.isnan(price):
            sold.append(pd.NaT)
            dollars.append(float("nan"))
            continue
        shares = amount / price
        proceeds = shares * (float(later.iloc[0]) * (1.0 - SALE_COST) - SHARE_FEE) - SALE_FEE
        end = int(prices.index.get_indexer(pd.DatetimeIndex([later.index[0]]))[0])
        missed = amount * (grown[end] / grown[place - LEAVE] - 1.0)
        sold.append(later.index[0])
        dollars.append(proceeds - amount - missed - amount * MARKET_COST)
    return found.assign(paid=paid, sold=sold, dollars=dollars)


def look(
    plans: pd.DataFrame, closes: pd.DataFrame, market: pd.Series, start: str, end: str
) -> PlanDiscountLook:
    """`closes` has a column for each ticker, `market` the daily returns of US shares."""
    every = purchases(plans, pd.DatetimeIndex(market.index))
    every = every[every["month"].between(pd.Period(start, "M"), pd.Period(end, "M"))]
    filled = fill(every.reset_index(drop=True), closes, market)
    held = filled.dropna(subset=["dollars"])
    span = pd.period_range(start, end, freq="M")
    points = held.groupby("month")["dollars"].sum().reindex(span, fill_value=0.0)
    points = 100.0 * points / ACCOUNT
    half = len(points) // 2
    halves = float(points.iloc[:half].mean() * 12.0), float(points.iloc[half:].mean() * 12.0)
    yearly = float(points.mean() * 12.0)
    p = one_sided_p(points)
    supported = p <= LIMIT and min(halves) > 0.0
    result = PlanDiscountResult(
        purchases=len(filled),
        without_close=len(filled) - len(held),
        bought=len(held),
        companies=int(held["ticker"].nunique()),
        months=len(points),
        average_gain=float((held["dollars"] / held["amount"]).mean()),
        average_dollars=float(held["dollars"].mean()),
        share_above_zero=float((held["dollars"] > 0.0).mean()),
        worst_dollars=float(held["dollars"].min()),
        worst_month=float(points.min()),
        dollars_a_year=yearly * ACCOUNT / 100.0,
        points_a_year=yearly,
        p_vs_market=p,
        first_half_points=halves[0],
        second_half_points=halves[1],
        since_2021_points=float(points.loc[pd.Period("2021-01", "M") :].mean() * 12.0),
        supported=supported,
        lead=supported and p <= LIMIT / IDEAS_TRIED and yearly >= LEAST_POINTS,
    )
    return PlanDiscountLook(start=start, end=end, ideas={"plan_discounts": result})
