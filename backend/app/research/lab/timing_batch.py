"""A pre-registered batch of market timing and sizing rules (ADR-500)."""

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.gate import minbtl_years
from app.research.lab.industry_batch import (
    CONFIRM_ALPHA,
    CONFIRM_START,
    MAX_SURVIVORS,
    SCREEN_ALPHA,
    SCREEN_END,
    SCREEN_START,
    holm,
    one_sided_p,
)
from app.validation.deflated_sharpe import deflated_sharpe, robust_sharpe_dispersion
from app.validation.pbo import probability_of_backtest_overfitting

MAX_SHARE = 1.5
BORROWING_SPREAD = 0.005
MIN_HISTORY = 60


@dataclass(frozen=True)
class MarketPanel:
    """Total returns by month and by day, with the yields and counts known at each month's end."""

    market: pd.Series
    bills: pd.Series
    daily: pd.Series
    industries: pd.DataFrame | None = None
    macro: pd.DataFrame | None = None

    def until(self, last: pd.Period) -> "MarketPanel":
        return replace(
            self,
            **{
                name: None
                if frame is None
                else frame.loc[: last.end_time]
                if name == "daily"
                else frame.loc[:last]
                for name, frame in vars(self).items()
            },
        )


def _level(panel: MarketPanel) -> pd.Series:
    return np.log1p(panel.market).cumsum()


def _when(state: pd.Series, known: pd.Series, yes: float, no: float) -> pd.Series:
    """`yes` where `state` holds, `no` where it does not, missing where it is not `known`."""
    return pd.Series(np.where(state, yes, no), index=state.index).where(known.notna())


def _middle(values: pd.Series) -> pd.Series:
    return values.expanding(MIN_HISTORY).median()


def daily_risk(panel: MarketPanel, months: int) -> pd.Series:
    """Root mean square daily return over the last `months` months."""
    month = pd.DatetimeIndex(panel.daily.index).to_period("M")
    squares = (panel.daily**2).groupby(month).agg(["sum", "count"]).reindex(panel.market.index)
    window = squares.rolling(months).sum()
    return np.sqrt(window["sum"] / window["count"])


def _macro(panel: MarketPanel, name: str) -> pd.Series:
    if panel.macro is None:
        raise ValueError(f"{name} needs economic data")
    return panel.macro[name]


def _industries(panel: MarketPanel) -> pd.DataFrame:
    if panel.industries is None:
        raise ValueError("this rule needs industry returns")
    return panel.industries


def above_average(panel: MarketPanel, months: int) -> pd.Series:
    level = np.exp(_level(panel))
    average = level.rolling(months).mean()
    return _when(level > average, average, 1.0, 0.0)


def beats_bills(panel: MarketPanel, months: int) -> pd.Series:
    excess = (np.log1p(panel.market) - np.log1p(panel.bills)).rolling(months).sum()
    return _when(excess > 0.0, excess, 1.0, 0.0)


def trend_vote(panel: MarketPanel) -> pd.Series:
    votes = [beats_bills(panel, months) for months in (3, 6, 9, 12)]
    return (votes[0] + votes[1] + votes[2] + votes[3]) / 4.0 * MAX_SHARE


def steady_risk(panel: MarketPanel, months: int) -> pd.Series:
    risk = daily_risk(panel, months)
    return (_middle(risk) / risk).clip(upper=MAX_SHARE)


def steady_variance(panel: MarketPanel, months: int) -> pd.Series:
    risk = daily_risk(panel, months) ** 2
    return (_middle(risk) / risk).clip(upper=MAX_SHARE)


def steady_downside(panel: MarketPanel, months: int) -> pd.Series:
    return steady_risk(replace(panel, daily=panel.daily.clip(upper=0.0)), months)


def calming(panel: MarketPanel) -> pd.Series:
    recent, year = daily_risk(panel, 1), daily_risk(panel, 12)
    return _when(recent < year, year, MAX_SHARE, 0.5)


def shock_exit(panel: MarketPanel) -> pd.Series:
    month = pd.DatetimeIndex(panel.daily.index).to_period("M")
    worst = panel.daily.groupby(month).min().reindex(panel.market.index)
    usual = daily_risk(panel, 12).shift(1)
    return _when(worst < -4.0 * usual, usual, 0.5, 1.0)


def fall_exit(panel: MarketPanel) -> pd.Series:
    level = _level(panel)
    fall = level - level.rolling(12).max()
    return _when(fall < math.log(0.9), fall, 0.0, 1.0)


def fall_buy(panel: MarketPanel) -> pd.Series:
    level = _level(panel)
    fall = level - level.rolling(36).max()
    return _when(fall < math.log(0.8), fall, MAX_SHARE, 1.0)


def long_run_value(panel: MarketPanel, months: int) -> pd.Series:
    past = np.log1p(panel.market).rolling(months).sum()
    middle = _middle(past)
    return _when(past < middle, middle, MAX_SHARE, 0.5)


def breadth(panel: MarketPanel, months: int) -> pd.Series:
    past = np.log1p(_industries(panel)).rolling(months).sum()
    share = (past > 0.0).sum(axis=1) / past.notna().sum(axis=1).replace(0, np.nan)
    return share * MAX_SHARE


def low_dispersion(panel: MarketPanel) -> pd.Series:
    spread = _industries(panel).std(axis=1).rolling(3).mean()
    middle = _middle(spread)
    return _when(spread < middle, middle, MAX_SHARE, 0.5)


def high_correlation(panel: MarketPanel) -> pd.Series:
    """Mean correlation of the industries over a year, from the variance of their average."""
    window = _industries(panel).rolling(12)
    total = _industries(panel).mean(axis=1, skipna=True).rolling(12).std()
    correlation = (total / window.std().mean(axis=1)) ** 2
    middle = _middle(correlation)
    return _when(correlation > middle, middle, MAX_SHARE, 0.5)


def credit_easing(panel: MarketPanel) -> pd.Series:
    spread = _macro(panel, "BAA") - _macro(panel, "AAA")
    average = spread.rolling(12).mean()
    return _when(spread < average, average, MAX_SHARE, 0.5)


def credit_fear(panel: MarketPanel) -> pd.Series:
    spread = _macro(panel, "BAA") - _macro(panel, "AAA")
    middle = _middle(spread)
    return _when(spread > middle, middle, MAX_SHARE, 0.5)


def yield_curve(panel: MarketPanel) -> pd.Series:
    slope = _macro(panel, "GS10") - _macro(panel, "TB3MS")
    return _when(slope < 0.0, slope, 0.0, 1.0)


def falling_bills(panel: MarketPanel) -> pd.Series:
    rate = _macro(panel, "TB3MS")
    average = rate.rolling(12).mean()
    return _when(rate < average, average, MAX_SHARE, 0.5)


def jobs_and_trend(panel: MarketPanel) -> pd.Series:
    """Leave the market only if it is below its average while unemployment is rising."""
    change = _macro(panel, "UNRATENSA").diff(12)
    trend = above_average(panel, 10)
    return trend.where(change > 0.0, 1.0).where(change.notna() & trend.notna())


def _months_of(panel: MarketPanel) -> npt.NDArray[np.int64]:
    """The calendar month that each decision is held for."""
    return np.asarray((pd.PeriodIndex(panel.market.index) + 1).month, dtype=np.int64)


def winter(panel: MarketPanel) -> pd.Series:
    held = _months_of(panel)
    return pd.Series(np.where((held >= 11) | (held <= 4), MAX_SHARE, 0.5), index=panel.market.index)


def january(panel: MarketPanel) -> pd.Series:
    index = pd.PeriodIndex(panel.market.index)
    first = panel.market.where(index.month == 1).ffill(limit=10)
    return _when(first > 0.0, first, 1.0, 0.5).fillna(1.0)


def election_cycle(panel: MarketPanel) -> pd.Series:
    held = pd.PeriodIndex(panel.market.index) + 1
    return pd.Series(np.where(held.year % 4 == 3, MAX_SHARE, 0.8), index=panel.market.index)


def calm_trend(panel: MarketPanel) -> pd.Series:
    return above_average(panel, 10) * steady_risk(panel, 3)


@dataclass(frozen=True)
class Rule:
    family: str
    share: Callable[..., pd.Series]
    months: int | None = None
    prices_only: bool = True

    @property
    def name(self) -> str:
        return self.family if self.months is None else f"{self.family}_{self.months}"

    def shares(self, panel: MarketPanel) -> pd.Series:
        """Share of money in the market for the next month; the market itself without history."""
        chosen = self.share(panel) if self.months is None else self.share(panel, self.months)
        return chosen.astype(np.float64).fillna(1.0).clip(0.0, MAX_SHARE)


REASONS = {
    "above_average": "Falls and rises last, because investors react slowly.",
    "beats_bills": "The same idea, measured against the bill rate.",
    "trend_vote": "Several trend lengths together are less fragile than one.",
    "steady_risk": "Risk is easier to forecast than return, so hold less when it is high.",
    "steady_variance": "The same, reacting more strongly.",
    "steady_downside": "Only the falls count as risk.",
    "calming": "Markets recover when recent swings shrink.",
    "shock_exit": "One extreme day is often followed by more.",
    "fall_exit": "Selling after a 10 % fall avoids the worst falls.",
    "fall_buy": "Buying after a 20 % fall earns more from fear.",
    "long_run_value": "Several poor years make shares cheap.",
    "breadth": "A rise shared by many industries is healthier.",
    "low_dispersion": "Industries drift apart when conditions worsen.",
    "high_correlation": "Investors demand more when everything moves together.",
    "credit_easing": "Cheaper credit for weaker companies helps profits.",
    "credit_fear": "Investors demand more when credit is feared.",
    "yield_curve": "Short rates above long rates often come before recessions.",
    "falling_bills": "Falling short rates support share prices.",
    "jobs_and_trend": "Falls are deep only when the economy is weakening.",
    "winter": "Shares have earned most between November and April.",
    "january": "January is said to set the tone for the year.",
    "election_cycle": "The year before a US election is said to be the best.",
    "calm_trend": "Trend decides whether to hold, and risk decides how much.",
}


def _each(family: str, share: Callable[..., pd.Series], *spans: int, **kwargs: bool) -> list[Rule]:
    return [Rule(family, share, span, **kwargs) for span in spans]


RULES: tuple[Rule, ...] = (
    *_each("above_average", above_average, 6, 10, 12),
    *_each("beats_bills", beats_bills, 6, 12),
    Rule("trend_vote", trend_vote),
    *_each("steady_risk", steady_risk, 1, 3, 6),
    *_each("steady_variance", steady_variance, 1, 3),
    *_each("steady_downside", steady_downside, 3),
    Rule("calming", calming),
    Rule("shock_exit", shock_exit),
    Rule("fall_exit", fall_exit),
    Rule("fall_buy", fall_buy),
    *_each("long_run_value", long_run_value, 36, 60),
    *_each("breadth", breadth, 6, 12, prices_only=False),
    Rule("low_dispersion", low_dispersion, prices_only=False),
    Rule("high_correlation", high_correlation, prices_only=False),
    Rule("credit_easing", credit_easing, prices_only=False),
    Rule("credit_fear", credit_fear, prices_only=False),
    Rule("yield_curve", yield_curve, prices_only=False),
    Rule("falling_bills", falling_bills, prices_only=False),
    Rule("jobs_and_trend", jobs_and_trend, prices_only=False),
    Rule("winter", winter),
    Rule("january", january),
    Rule("election_cycle", election_cycle),
    Rule("calm_trend", calm_trend),
)


def excess_returns(
    shares: pd.Series, asset: pd.Series, bills: pd.Series, cost_rate: float = DEFAULT_COST_RATE
) -> pd.Series:
    """Return over bills in month t from the share chosen at the end of month t-1, after costs."""
    chosen, r, b = (x.to_numpy(dtype=np.float64) for x in (shares, asset, bills))
    out = np.full(len(r), np.nan)
    held = 0.0
    for month in range(1, len(r)):
        share = chosen[month - 1]
        borrowed = max(share - 1.0, 0.0)
        out[month] = (
            share * (r[month] - b[month])
            - borrowed * BORROWING_SPREAD / 12.0
            - cost_rate * abs(share - held)
        )
        held = share * (1.0 + r[month]) / (1.0 + out[month] + b[month])
    return pd.Series(out, index=asset.index)


def sharpe_gap(rule: pd.Series, market: pd.Series) -> pd.Series:
    """Ledoit-Wolf influence values: their mean is the monthly gap between the Sharpe ratios."""

    def part(x: pd.Series) -> tuple[float, pd.Series]:
        sharpe = float(x.mean() / x.std(ddof=0))
        z = (x - x.mean()) / x.std(ddof=0)
        return sharpe, z - 0.5 * sharpe * (z**2 - 1.0)

    rule_sharpe, rule_part = part(rule)
    market_sharpe, market_part = part(market)
    return rule_sharpe - market_sharpe + rule_part - market_part


class RuleResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    family: str
    sharpe: float
    market_sharpe: float
    ratio: float
    p: float
    average_share: float
    yearly_return_at_market_risk: float
    market_yearly_return: float
    worst_fall: float
    market_worst_fall: float


def _yearly(returns: pd.Series) -> float:
    return float((1.0 + returns).prod() ** (12.0 / len(returns)) - 1.0)


def _worst_fall(returns: pd.Series) -> float:
    level = np.concatenate([[1.0], (1.0 + returns).cumprod().to_numpy()])
    return float((level / np.maximum.accumulate(level)).min() - 1.0)


def score(rule: Rule, panel: MarketPanel, asset: pd.Series, span: slice) -> RuleResult:
    shares = rule.shares(panel)
    excess = excess_returns(shares, asset, panel.bills).loc[span]
    bills = panel.bills.loc[span]
    market = asset.loc[span] - bills
    if not (np.isfinite(excess).all() and np.isfinite(market).all()):
        raise ValueError(f"{rule.name} has missing months in the tested span")
    gap = sharpe_gap(excess, market)
    idle = bool(np.allclose(gap, 0.0))
    scaled = excess * float(market.std() / excess.std())
    return RuleResult(
        name=rule.name,
        family=rule.family,
        sharpe=float(excess.mean() / excess.std() * math.sqrt(12.0)),
        market_sharpe=float(market.mean() / market.std() * math.sqrt(12.0)),
        ratio=0.0 if idle else float(gap.mean() / gap.std() * math.sqrt(12.0)),
        p=1.0 if idle else one_sided_p(gap),
        average_share=float(shares.shift(1).loc[span].mean()),
        yearly_return_at_market_risk=_yearly(scaled + bills),
        market_yearly_return=_yearly(market + bills),
        worst_fall=_worst_fall(excess + bills),
        market_worst_fall=_worst_fall(market + bills),
    )


def select_survivors(results: Sequence[RuleResult]) -> list[str]:
    best: dict[str, RuleResult] = {}
    for result in results:
        if result.family not in best or result.p < best[result.family].p:
            best[result.family] = result
    passing = sorted((r for r in best.values() if r.p <= SCREEN_ALPHA), key=lambda r: r.p)
    return [result.name for result in passing[:MAX_SURVIVORS]]


class ScreenResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    settings: int
    families: int
    results: list[RuleResult]
    survivors: list[str]
    overfitting_probability: float
    deflated_ratio: dict[str, float]
    years: float
    required_years: dict[str, float]


def screen(panel: MarketPanel, rules: Sequence[Rule] = RULES) -> ScreenResult:
    """Stage 1. Later months are cut off before anything is computed."""
    panel = panel.until(SCREEN_END)
    span = slice(SCREEN_START, SCREEN_END)
    results = [score(rule, panel, panel.market, span) for rule in rules]
    market = (panel.market - panel.bills).loc[span]
    gaps = [
        sharpe_gap(excess_returns(r.shares(panel), panel.market, panel.bills).loc[span], market)
        for r in rules
    ]
    ratios = {r.name: r.ratio for r in results}
    survivors = select_survivors(results)
    dispersion = robust_sharpe_dispersion(list(ratios.values()))
    return ScreenResult(
        start=str(market.index[0]),
        end=str(market.index[-1]),
        settings=len(rules),
        families=len({r.family for r in rules}),
        results=results,
        survivors=survivors,
        overfitting_probability=probability_of_backtest_overfitting(np.column_stack(gaps)),
        deflated_ratio={
            name: deflated_sharpe(ratios[name], len(rules), dispersion) for name in survivors
        },
        years=len(market) / 12.0,
        required_years={name: minbtl_years(len(rules), ratios[name]) for name in survivors},
    )


class ConfirmResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    results: list[RuleResult]
    adjusted_p: dict[str, float]
    leads: list[str]
    abroad: list[RuleResult]


def confirm(
    panel: MarketPanel,
    index: pd.Series,
    foreign: MarketPanel,
    screened: ScreenResult,
    rules: Sequence[Rule] = RULES,
) -> ConfirmResult:
    """Stage 2, for the screened survivors only. `index` is the S&P 500 total return by month."""
    if not screened.survivors:
        raise ValueError("no rule passed the screen, so the holdout stays closed")
    by_name = {rule.name: rule for rule in rules}
    chosen = [by_name[name] for name in screened.survivors]
    span = slice(CONFIRM_START, panel.market.index[-1])
    asset = panel.market.where(
        panel.market.index < CONFIRM_START, index.reindex(panel.market.index)
    )
    results = [score(rule, panel, asset, span) for rule in chosen]
    adjusted = dict(zip(screened.survivors, holm([r.p for r in results]), strict=True))
    abroad_span = slice(foreign.market.index[12], foreign.market.index[-1])
    return ConfirmResult(
        start=str(CONFIRM_START),
        end=str(panel.market.index[-1]),
        results=results,
        adjusted_p=adjusted,
        leads=[
            name
            for name in screened.survivors
            if adjusted[name] <= CONFIRM_ALPHA
            and screened.deflated_ratio[name] > 0.0
            and screened.overfitting_probability < 0.5
            and screened.years >= screened.required_years[name]
        ],
        abroad=[
            score(rule, foreign, foreign.market, abroad_span) for rule in chosen if rule.prices_only
        ],
    )
