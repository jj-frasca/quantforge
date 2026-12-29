"""Holding the cheaper of two share classes of one company, judged once (ADR-578)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import one_sided_p

START = pd.Period("2006-01", "M")
END = pd.Period("2026-06", "M")
YEAR = 252
RECENT = 5
QUARTER = 63
WAIT = 2  # trading days between the signal and the trade
BAND = 0.01
LEAST_TRADED = 250_000.0
EASILY_TRADED = 2_000_000.0
COST, HIGH_COST = 0.005, 0.010
FEWEST_PAIRS = 3
PART_OF_ACCOUNT = 0.02
LIMIT = 0.05
# With this idea the ledger holds 223.
IDEAS_TRIED = 223
LEAST_POINTS = 0.5

REASONS = {
    "cheaper_class": "Few investors compare two classes of one share, so one can be too cheap.",
}


class ShareClassResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    pairs: int
    average_pairs: float
    months: int
    switches_a_year: float
    gain_a_year: float
    gain_before_costs: float
    p_vs_both: float
    first_half: float
    second_half: float
    since_2021: float
    pairs_above_zero: float
    least_without_one_pair: float
    account_points: float
    supported: bool
    lead: bool


class ShareClassLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, ShareClassResult]


def pair_months(days: pd.DataFrame) -> pd.DataFrame:
    """Monthly gain of the held class over half in each, for one pair's daily prices."""
    gap = np.log(days["close_a"] / days["close_b"])
    signal = (gap.rolling(RECENT).mean() - gap.rolling(YEAR).mean()).to_numpy()
    traded = days["dollars"].rolling(QUARTER).median().to_numpy()
    total_a, total_b = days["total_a"].to_numpy(), days["total_b"].to_numpy()
    month = pd.DatetimeIndex(days.index).to_period("M")
    ends = np.flatnonzero(month[:-1] != month[1:])
    last = len(days) - 1
    rows = []
    part = 0.5
    for i, end in enumerate(ends):
        if not (np.isfinite(signal[end]) and traded[end] >= LEAST_TRADED):
            part = 0.5
            continue
        wanted = 0.0 if signal[end] > BAND else 1.0 if signal[end] < -BAND else part
        moved, part = abs(wanted - part), wanted
        buy = min(end + WAIT, last)
        sell = min(ends[i + 1] + WAIT, last) if i + 1 < len(ends) else last
        apart = total_a[sell] / total_a[buy] - total_b[sell] / total_b[buy]
        cost = moved * (COST if traded[end] >= EASILY_TRADED else HIGH_COST)
        rows.append((month[end] + 1, (part - 0.5) * apart, cost, moved))
    return pd.DataFrame(rows, columns=["month", "gross", "cost", "moved"])


def all_months(prices: pd.DataFrame) -> pd.DataFrame:
    found = [
        pair_months(days.set_index("day")).assign(pair=p) for p, days in prices.groupby("pair")
    ]
    table = pd.concat(found, ignore_index=True)
    table["net"] = table["gross"] - table["cost"]
    return table[(table["month"] >= START) & (table["month"] <= END)]


def _average(table: pd.DataFrame, column: str) -> pd.Series:
    grouped = table.groupby("month")[column]
    return grouped.mean()[grouped.size() >= FEWEST_PAIRS]


def look(prices: pd.DataFrame) -> ShareClassLook:
    table = all_months(prices)
    gain = _average(table, "net")
    half = len(gain) // 2
    halves = (
        float(gain.iloc[:half].mean() * 12.0),
        float(gain.iloc[half:].mean() * 12.0),
    )
    yearly = float(gain.mean() * 12.0)
    p = one_sided_p(gain)
    names = table["pair"].unique()
    without = [_average(table[table["pair"] != name], "net").mean() * 12.0 for name in names]
    held = float(table.groupby("month").size().mean())
    points = 100.0 * PART_OF_ACCOUNT * float(table["net"].sum()) * 12.0 / len(gain)
    supported = p <= LIMIT and min(halves) > 0.0
    result = ShareClassResult(
        pairs=len(names),
        average_pairs=held,
        months=len(gain),
        switches_a_year=float(table["moved"].sum() / table["month"].nunique() * 12.0),
        gain_a_year=yearly,
        gain_before_costs=float(_average(table, "gross").mean() * 12.0),
        p_vs_both=p,
        first_half=halves[0],
        second_half=halves[1],
        since_2021=float(np.nan_to_num(gain.loc[pd.Period("2021-01", "M") :].mean()) * 12.0),
        pairs_above_zero=float((table.groupby("pair")["net"].mean() > 0.0).mean()),
        least_without_one_pair=float(min(without)),
        account_points=points,
        supported=supported,
        lead=supported and p <= LIMIT / IDEAS_TRIED and points >= LEAST_POINTS,
    )
    return ShareClassLook(start=str(START), end=str(END), ideas={"cheaper_class": result})
