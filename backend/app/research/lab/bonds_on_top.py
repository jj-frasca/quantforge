"""Three ideas that hold Treasury notes on top of a full share portfolio, judged once (ADR-535)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.industry_batch import holm, one_sided_p
from app.research.lab.timing_batch import BORROWING_SPREAD, sharpe_gap

START = pd.Period("1962-07", "M")
END = pd.Period("2026-10", "M")
ALPHA = 0.05
YEARS = 5.0
MONTH = 1.0 / 12.0

REASONS = {
    "bonds_on_top": "Notes pay more than short bills, and often rise when shares fall.",
    "bonds_when_paid": "The extra pay is larger when long yields stand above short ones.",
    "bonds_in_trend": "Yields move slowly in one direction for months.",
}


def note_returns(yields: pd.DataFrame) -> pd.Series:
    """Monthly return of a five-year zero-coupon note, sold a month later at the curve's yield.

    `yields` holds continuously compounded month-end yields in percent.
    """
    four, five = yields["four_year"] / 100.0, yields["five_year"] / 100.0
    later = four + (five - four) * (1.0 - MONTH)
    return pd.Series(np.expm1(YEARS * five.shift(1) - (YEARS - MONTH) * later), index=yields.index)


def shares(yields: pd.DataFrame, bills: pd.Series) -> pd.DataFrame:
    """The notes held on top at each month's end, as a part of the money."""
    extra = note_returns(yields) - bills.reindex(yields.index)
    year = np.log1p(extra).rolling(12).sum()
    paid = yields["five_year"] > yields["one_year"]
    return pd.DataFrame(
        {
            "bonds_on_top": 1.0,
            "bonds_when_paid": paid.astype(float),
            "bonds_in_trend": (year > 0.0).astype(float).where(year.notna()),
        },
        index=yields.index,
    )


class OverlayResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    middle: str
    average_held: float
    changes: int
    yearly_vs_market: float
    p_vs_market: float
    sharpe: float
    market_sharpe: float
    p_sharpe: float
    adjusted_p: float
    first_half_vs_market: float
    second_half_vs_market: float
    since_2021_vs_market: float
    worst_fall: float
    market_worst_fall: float
    supported: bool


class OverlayLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, OverlayResult]


def _yearly(gap: pd.Series) -> float:
    return float(gap.mean() * 12.0)


def _sharpe(excess: pd.Series) -> float:
    return float(excess.mean() / excess.std() * 12.0**0.5)


def _worst_fall(returns: pd.Series) -> float:
    level = np.concatenate([[1.0], (1.0 + returns).cumprod().to_numpy()])
    return float((level / np.maximum.accumulate(level)).min() - 1.0)


def judge(
    gaps: dict[str, pd.Series], held: dict[str, pd.Series], market: pd.Series, bills: pd.Series
) -> OverlayLook:
    """Judge monthly gains that come on top of US shares. ADR-538 uses this test again."""
    first = next(iter(gaps.values()))
    start, end = first.index[0], first.index[-1]
    plain, bill = (market - bills).loc[start:end], bills.loc[start:end]
    half = len(plain) // 2
    found: dict[str, dict[str, float | int | str]] = {}
    worst: list[float] = []
    for idea, gap in gaps.items():
        net = plain + gap
        p_market, p_sharpe = one_sided_p(gap), one_sided_p(sharpe_gap(net, plain))
        worst.append(max(p_market, p_sharpe))
        found[idea] = {
            "middle": str(gap.index[half - 1]),
            "average_held": float(held[idea].mean()),
            "changes": int((held[idea].diff().iloc[1:] != 0.0).sum()),
            "yearly_vs_market": _yearly(gap),
            "p_vs_market": p_market,
            "sharpe": _sharpe(net),
            "market_sharpe": _sharpe(plain),
            "p_sharpe": p_sharpe,
            "first_half_vs_market": _yearly(gap.iloc[:half]),
            "second_half_vs_market": _yearly(gap.iloc[half:]),
            "since_2021_vs_market": _yearly(gap.loc["2021-01":]),
            "worst_fall": _worst_fall(net + bill),
            "market_worst_fall": _worst_fall(plain + bill),
        }
    ideas = {
        idea: OverlayResult.model_validate(
            {
                **values,
                "adjusted_p": p,
                "supported": p <= ALPHA
                and float(values["first_half_vs_market"]) > 0.0
                and float(values["second_half_vs_market"]) > 0.0,
            }
        )
        for (idea, values), p in zip(found.items(), holm(worst), strict=True)
    }
    return OverlayLook(start=str(start), end=str(end), ideas=ideas)


def look(market: pd.Series, bills: pd.Series, yields: pd.DataFrame) -> OverlayLook:
    """`market` and `bills` are monthly total returns."""
    span = pd.period_range(START - 1, END, freq="M")
    if not (span.isin(market.index).all() and span.isin(yields.index).all()):
        raise ValueError("the returns or yields do not cover the tested months")
    chosen = shares(yields, bills).loc[START - 1 : END]
    if chosen.isna().any().any():
        raise ValueError("a month has no choice")
    note = (note_returns(yields) - bills.reindex(yields.index)).loc[START:END]
    held = {idea: chosen[idea].shift(1).loc[START:END] for idea in REASONS}
    gaps = {
        idea: part * (note - BORROWING_SPREAD / 12.0)
        - DEFAULT_COST_RATE * part.diff().abs().fillna(part)
        for idea, part in held.items()
    }
    return judge(gaps, held, market, bills)
