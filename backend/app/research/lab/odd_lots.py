"""Fewer than 100 shares sold into a company's offer for its own shares, judged once (ADR-574)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict
from scipy import stats

SHARES = 99
COST = 0.001
FEE = 38.0
ACCOUNT = 100_000.0
LEAST_POINTS = 0.5
LIMIT = 0.05
# With this idea the ledger holds 219.
IDEAS_TRIED = 219
# A close this far from the last price stated in the offer belongs to another share.
MATCH = (0.4, 2.0)

REASONS = {
    "odd_lots": "Companies take small holders' shares in full, and large investors cannot use it.",
}


class OddLotResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    offers: int
    without_close: int
    wrong_match: int
    bought: int
    withdrawn: int
    months: int
    average_gain: float
    middle_gain: float
    worst_gain: float
    share_above_zero: float
    p_vs_market: float
    first_half: float
    second_half: float
    since_2021: float
    average_days: float
    dollars_a_year: float
    dollars_a_year_after_fees: float
    points_a_year: float
    supported: bool
    lead_p: bool
    lead: bool


class OddLotLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, OddLotResult]


def _matched(offers: pd.DataFrame) -> pd.Series:
    ratio = offers["entry"] / offers["stated"]
    return ratio.between(*MATCH)


def bought(offers: pd.DataFrame) -> pd.Series:
    """Offers with a close at or below the middle of the range, or below a single price."""
    single = offers["low"] == offers["high"]
    middle = (offers["low"] + offers["high"]) / 2.0
    cheap = (offers["entry"] < middle).where(single, offers["entry"] <= middle)
    return cheap & _matched(offers)


def gains(offers: pd.DataFrame, market: pd.Series) -> pd.DataFrame:
    """Gain of each offer over the market, as a part of the money and in dollars."""
    paid = offers["paid"].notna()
    price = offers["paid"].fillna(offers["sale"]).fillna(offers["stated"])
    day = offers["ended"].where(paid | offers["sale"].isna(), offers["sale_day"])
    grown = (1.0 + market).cumprod()
    before = grown.index.searchsorted(offers["entry_day"], side="right") - 1
    after = grown.index.searchsorted(day, side="right") - 1
    moved = grown.to_numpy()[after] / grown.to_numpy()[before] - 1.0
    gain = price / offers["entry"] - 1.0 - COST - moved
    return pd.DataFrame({"gain": gain, "dollars": gain * SHARES * offers["entry"], "day": day})


def clustered_p(values: pd.Series, groups: pd.Series) -> float:
    """One-sided p-value of an average above zero, with offers of one group moving together."""
    sums = (values - values.mean()).groupby(groups.to_numpy()).sum()
    count = len(sums)
    error = np.sqrt((sums**2).sum() * count / (count - 1)) / len(values)
    return float(stats.t.sf(values.mean() / error, count - 1))


def look(offers: pd.DataFrame, market: pd.Series) -> OddLotLook:
    offers = offers.sort_values("filed", kind="stable", ignore_index=True)
    held = offers[bought(offers)].reset_index(drop=True)
    found = gains(held, market)
    gain, half = found["gain"], len(held) // 2
    months = held["filed"].dt.to_period("M")
    first, last = offers.loc[offers["entry"].notna(), "filed"].min(), offers["ended"].max()
    years = (last - first).days / 365.25
    dollars = float(found["dollars"].sum()) / years
    points = 100.0 * dollars / ACCOUNT
    p = clustered_p(gain, months)
    halves = float(gain.iloc[:half].mean()), float(gain.iloc[half:].mean())
    supported = p <= LIMIT and min(halves) > 0.0
    lead_p = p <= LIMIT / IDEAS_TRIED
    closes = offers["entry"].notna()
    result = OddLotResult(
        offers=len(offers),
        without_close=int((~closes).sum()),
        wrong_match=int((closes & ~_matched(offers)).sum()),
        bought=len(held),
        withdrawn=int(held["paid"].isna().sum()),
        months=int(months.nunique()),
        average_gain=float(gain.mean()),
        middle_gain=float(gain.median()),
        worst_gain=float(gain.min()),
        share_above_zero=float((gain > 0.0).mean()),
        p_vs_market=p,
        first_half=halves[0],
        second_half=halves[1],
        since_2021=float(gain[held["filed"] >= pd.Timestamp("2021-01-01")].mean()),
        average_days=float((found["day"] - held["entry_day"]).dt.days.mean()),
        dollars_a_year=dollars,
        dollars_a_year_after_fees=dollars - FEE * len(held) / years,
        points_a_year=points,
        supported=supported,
        lead_p=lead_p,
        lead=supported and lead_p and points >= LEAST_POINTS,
    )
    return OddLotLook(start=str(first.date()), end=str(last.date()), ideas={"odd_lots": result})
