"""The rule that passed ADR-535, unchanged, on the notes of four other countries (ADR-537)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import ALPHA, END, note_returns
from app.research.lab.industry_batch import one_sided_p
from app.research.lab.timing_batch import BORROWING_SPREAD, sharpe_gap

COUNTRIES = ("UK", "Germany", "Japan", "Canada")
START = pd.Period("1974-01", "M")
LEAST_COUNTRIES = 3
# The US one-year yield stood this far above the bill rate, in percent, from 1961 to 2026.
YEAR_ABOVE_BILLS = 0.5


def country_gaps(yields: pd.DataFrame) -> pd.DataFrame:
    """One country's monthly gain from notes on top: in an uptrend, always, and the part held."""
    if not (np.diff(yields.index.asi8) == 1).all():
        raise ValueError("a month is missing")
    bills = (yields["one_year"].shift(1) - YEAR_ABOVE_BILLS) / 1200.0
    extra = note_returns(yields) - bills
    year = np.log1p(extra).rolling(12).sum()
    held = (year > 0.0).astype(float).where(year.notna()).shift(1)
    traded = held.diff().abs().fillna(held)
    paid = extra - BORROWING_SPREAD / 12.0
    return pd.DataFrame(
        {"trend": held * paid - DEFAULT_COST_RATE * traded, "always": paid, "held": held}
    ).dropna()


class CountryResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    held: float
    yearly_gain: float
    yearly_gain_always: float


class ForeignResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    middle: str
    end: str
    yearly_vs_market: float
    p_vs_market: float
    sharpe: float
    market_sharpe: float
    p_sharpe: float
    first_half_vs_market: float
    second_half_vs_market: float
    since_2021_vs_market: float
    yearly_from_timing: float
    countries: dict[str, CountryResult]
    supported: bool


def _yearly(gap: pd.Series) -> float:
    return float(gap.mean() * 12.0)


def _sharpe(excess: pd.Series) -> float:
    return float(excess.mean() / excess.std() * 12.0**0.5)


def look(market: pd.Series, bills: pd.Series, yields: dict[str, pd.DataFrame]) -> ForeignResult:
    """US shares, with the four countries' notes on top in equal parts, as each one's data starts."""
    if tuple(yields) != COUNTRIES:
        raise ValueError("the countries differ from the plan")
    gaps = {name: country_gaps(table).loc[START:END] for name, table in yields.items()}
    if any(gap.index[-1] != END for gap in gaps.values()) or market.index[-1] < END:
        raise ValueError("the data ends too early")
    trend = pd.DataFrame({name: gap["trend"] for name, gap in gaps.items()}).mean(axis=1)
    timing = pd.DataFrame(
        {name: gap["trend"] - gap["held"].mean() * gap["always"] for name, gap in gaps.items()}
    ).mean(axis=1)
    if trend.index[0] != START:
        raise ValueError("no country has data at the start")
    plain = (market - bills).loc[START:END]
    half = len(plain) // 2
    p_market, p_sharpe = one_sided_p(trend), one_sided_p(sharpe_gap(plain + trend, plain))
    first, second = _yearly(trend.iloc[:half]), _yearly(trend.iloc[half:])
    countries = {
        name: CountryResult(
            start=str(gap.index[0]),
            held=float(gap["held"].mean()),
            yearly_gain=_yearly(gap["trend"]),
            yearly_gain_always=_yearly(gap["always"]),
        )
        for name, gap in gaps.items()
    }
    gaining = sum(result.yearly_gain > 0.0 for result in countries.values())
    return ForeignResult(
        start=str(START),
        middle=str(plain.index[half - 1]),
        end=str(END),
        yearly_vs_market=_yearly(trend),
        p_vs_market=p_market,
        sharpe=_sharpe(plain + trend),
        market_sharpe=_sharpe(plain),
        p_sharpe=p_sharpe,
        first_half_vs_market=first,
        second_half_vs_market=second,
        since_2021_vs_market=_yearly(trend.loc["2021-01":]),
        yearly_from_timing=_yearly(timing),
        countries=countries,
        supported=max(p_market, p_sharpe) <= ALPHA
        and first > 0.0
        and second > 0.0
        and _yearly(timing) > 0.0
        and gaining >= LEAST_COUNTRIES,
    )
