"""One fixed batch of large-company ideas on published portfolios (ADR-501)."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace

import numpy as np
import numpy.typing as npt
import pandas as pd

from app.research.lab.industry_batch import (
    CONFIRM_START,
    SCREEN_END,
    ConfirmResult,
    ScreenResult,
    confirm_nets,
    parse_sections,
    screen_nets,
)

Array = npt.NDArray[np.float64]

SCREEN_START = pd.Period("1965-07", "M")
TRADING_COST = 0.001
MIN_HISTORY = 24
# Share of a group's money replaced each month, one way. Trend, reversal and own risk are from
# Novy-Marx and Velikov (2016); the last two are assumed.
TURNOVER = {
    "trend": 0.345,
    "month": 0.909,
    "own_risk": 0.246,
    "risk": 0.246,
    "long": 0.10,
    "beta": 0.06,
}
SORTS = tuple(TURNOVER)
GROUPS = range(1, 6)


@dataclass(frozen=True)
class StylePanel:
    """Large companies in five groups per sort. `weight` is known when month t starts."""

    returns: pd.DataFrame
    weight: pd.DataFrame
    market: pd.Series

    def until(self, last: pd.Period) -> "StylePanel":
        return replace(self, **{name: getattr(self, name).loc[:last] for name in vars(self)})


def read_sort(text: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Monthly return and starting value of the five groups in the two largest size fifths.

    The text is cut before any book-value section, so those numbers are never parsed.
    """
    sections = parse_sections(text.split("Value Weight Average of BE")[0])
    value = sections["Average Value Weighted Returns -- Monthly"].iloc[:, -10:] / 100.0
    firms = sections["Number of Firms in Portfolios"].iloc[:, -10:]
    names = [name for name in sections if name in ("Average Market Cap", "Average Firm Size")]
    caps = (firms * sections[names[0]].iloc[:, -10:]).where(value.notna()).fillna(0.0)
    returns, weights = {}, {}
    for group in GROUPS:
        pair = [group - 1, group + 4]
        total = caps.iloc[:, pair].sum(axis=1)
        gained = (caps.iloc[:, pair] * value.iloc[:, pair].fillna(0.0)).sum(axis=1)
        returns[group] = (gained / total).where(total > 0.0)
        weights[group] = total
    return pd.DataFrame(returns), pd.DataFrame(weights)


def build_panel(sorts: Mapping[str, str], market: pd.Series) -> StylePanel:
    parts = {name: read_sort(sorts[name]) for name in SORTS}
    returns = pd.concat({name: part[0] for name, part in parts.items()}, axis=1, join="inner")
    weight = pd.concat({name: part[1] for name, part in parts.items()}, axis=1, join="inner")
    if returns.isna().any().any() or (weight <= 0.0).any().any():
        raise ValueError("a large-company group has a missing month")
    return StylePanel(returns, weight, market.reindex(returns.index))


@dataclass(frozen=True)
class Holding:
    """Return and one-way turnover of a set of groups from one sort, before trading costs."""

    gross: pd.Series
    turnover: pd.Series


def hold(panel: StylePanel, sort: str, groups: Sequence[int]) -> Holding:
    """The groups together by value. Holding more of the sort's companies means fewer changes."""
    weight = panel.weight[sort][list(groups)]
    held = weight.sum(axis=1)
    gross = (weight * panel.returns[sort][list(groups)]).sum(axis=1) / held
    return Holding(gross, TURNOVER[sort] * (1.0 - held / panel.weight[sort].sum(axis=1)))


def everything(panel: StylePanel) -> pd.Series:
    """All large companies by value."""
    return hold(panel, "trend", GROUPS).gross


def mix(panel: StylePanel, holdings: Sequence[Holding], shares: pd.DataFrame) -> pd.Series:
    """Net return of a mix. Row t of `shares` applies to month t and uses earlier months only."""
    chosen = shares.to_numpy(dtype=np.float64)
    gross = np.column_stack([h.gross.to_numpy() for h in holdings])
    inside = np.column_stack([h.turnover.to_numpy() for h in holdings])
    before = np.vstack([np.zeros(chosen.shape[1]), chosen[:-1]])
    traded = 2.0 * (chosen * inside).sum(axis=1) + np.abs(chosen - before).sum(axis=1)
    return pd.Series((chosen * gross).sum(axis=1) - TRADING_COST * traded, index=shares.index)


def _even(panel: StylePanel, holdings: Sequence[Holding]) -> pd.Series:
    count = len(holdings)
    shares = np.full((len(panel.returns), count), 1.0 / count)
    return mix(panel, holdings, pd.DataFrame(shares, index=panel.returns.index))


def _switch(panel: StylePanel, use_first: pd.Series, first: Holding, second: Holding) -> pd.Series:
    """Hold the first set in month t+1 when month t says so."""
    chosen = use_first.astype(float).shift(1).fillna(0.0)
    return mix(panel, [first, second], pd.DataFrame({"a": chosen, "b": 1.0 - chosen}))


Group = tuple[str, tuple[int, ...]]
WINNERS: Group = ("trend", (5,))
CALM: Group = ("risk", (1,))
QUIET: Group = ("own_risk", (1,))
LOW_BETA: Group = ("beta", (1,))
OLD_LOSERS: Group = ("long", (1,))
MONTH_LOSERS: Group = ("month", (1,))
ENDS: tuple[Group, ...] = tuple((sort, (group,)) for sort in SORTS for group in (1, 5))


def blend(panel: StylePanel, *groups: Group) -> pd.Series:
    return _even(panel, [hold(panel, *group) for group in groups])


def after_rises(panel: StylePanel, first: Group, second: Group) -> pd.Series:
    """The first set after a rising year for the market, otherwise the second."""
    rising = np.log1p(panel.market).rolling(12).sum() > 0.0
    return _switch(panel, rising, hold(panel, *first), hold(panel, *second))


def after_calm(panel: StylePanel, first: Group, second: Group) -> pd.Series:
    """The first set when six-month risk is below its median so far, otherwise the second."""
    risk = panel.market.rolling(6).std()
    calm = risk < risk.expanding(MIN_HISTORY).median()
    return _switch(panel, calm, hold(panel, *first), hold(panel, *second))


def _best_of(panel: StylePanel, scores: pd.DataFrame, holdings: list[Holding]) -> pd.Series:
    """The three best-scoring sets in equal parts; all of them until each has a score."""
    order = np.argsort(-scores.to_numpy(dtype=np.float64), axis=1, kind="stable")[:, :3]
    shares = np.zeros(scores.shape)
    np.put_along_axis(shares, order, 1.0 / 3.0, axis=1)
    shares[~np.isfinite(scores).all(axis=1).to_numpy()] = 1.0 / scores.shape[1]
    frame = pd.DataFrame(shares, index=scores.index).shift(1)
    return mix(panel, holdings, frame.fillna(1.0 / scores.shape[1]))


def style_trend(panel: StylePanel, months: int, skip: int = 0) -> pd.Series:
    """Of the lowest and highest group of every sort, hold the three that rose most."""
    holdings = [hold(panel, *group) for group in ENDS]
    logs = pd.DataFrame({i: np.log1p(h.gross) for i, h in enumerate(holdings)})
    return _best_of(panel, logs.shift(skip).rolling(months - skip).sum(), holdings)


def style_reversal(panel: StylePanel, months: int) -> pd.Series:
    holdings = [hold(panel, *group) for group in ENDS]
    logs = pd.DataFrame({i: np.log1p(h.gross) for i, h in enumerate(holdings)})
    return _best_of(panel, -logs.rolling(months).sum(), holdings)


def own_trend(panel: StylePanel, group: Group) -> pd.Series:
    """The set while it beat all large companies over a year, otherwise all of them."""
    chosen = hold(panel, *group)
    everyone = Holding(everything(panel), pd.Series(0.0, index=panel.market.index))
    ahead = (np.log1p(chosen.gross) - np.log1p(everyone.gross)).rolling(12).sum() > 0.0
    return _switch(panel, ahead, chosen, everyone)


@dataclass(frozen=True)
class Idea:
    family: str
    run: Callable[..., pd.Series]
    args: tuple[object, ...]
    reason: str
    label: str = ""

    @property
    def name(self) -> str:
        return f"{self.family}_{self.label}" if self.label else self.family

    def net(self, panel: StylePanel) -> pd.Series:
        return self.run(panel, *self.args)


def _without(sort: str, *dropped: int) -> Group:
    return sort, tuple(group for group in GROUPS if group not in dropped)


_ROTATE = "Investors chase the kind of share that did well, and slowly."
_WINNERS = "Good news about large companies reaches prices slowly."
IDEAS: tuple[Idea, ...] = (
    Idea("winners", blend, (WINNERS,), _WINNERS, "top"),
    Idea("winners", blend, (("trend", (4, 5)),), _WINNERS, "top_two"),
    Idea("month_losers", blend, (MONTH_LOSERS,), "Forced selling in one month is undone."),
    Idea("old_losers", blend, (OLD_LOSERS,), "Investors give up on companies after bad years."),
    Idea("low_beta", blend, (LOW_BETA,), "Investors who cannot borrow overpay for risky shares."),
    Idea("calm", blend, (CALM,), "Steady shares are dull, so they are underpriced."),
    Idea("quiet", blend, (QUIET,), "Shares with little news of their own attract no gamblers."),
    Idea("no_losers", blend, (_without("trend", 1),), "Bad news also travels slowly."),
    Idea("no_wild", blend, (_without("risk", 5),), "Avoiding lottery tickets costs little to do."),
    Idea("no_gambles", blend, (_without("own_risk", 5),), "The same, for company-specific risk."),
    Idea("no_high_beta", blend, (_without("beta", 5),), "The same, for market risk."),
    Idea("no_old_winners", blend, (_without("long", 5),), "Years of success are overpriced."),
    Idea("no_month_winners", blend, (_without("month", 5),), "One-month jumps are partly undone."),
    Idea("no_extremes", blend, (_without("month", 1, 5),), "Extreme months draw emotional trades."),
    Idea(
        "all_exclusions",
        blend,
        tuple(_without(*pair) for pair in (("trend", 1), ("risk", 5), ("long", 5))),
        "Several small and different mistakes are avoided at once.",
    ),
    Idea("winners_calm", blend, (WINNERS, CALM), "The two rarely fail together."),
    Idea("winners_old_losers", blend, (WINNERS, OLD_LOSERS), "Slow news and overreaction differ."),
    Idea("winners_quiet", blend, (WINNERS, QUIET), "The same, with company-specific risk."),
    Idea("four_ways", blend, (WINNERS, CALM, OLD_LOSERS, LOW_BETA), "Four causes are steadier."),
    Idea("winners_after_rises", after_rises, (WINNERS, CALM), "Trends break after falling years."),
    Idea("losers_after_falls", after_rises, (WINNERS, OLD_LOSERS), "Fear leaves old losers cheap."),
    Idea("winners_in_calm", after_calm, (WINNERS, CALM), "Trends break in turbulent markets."),
    Idea("bold_in_calm", after_calm, (("beta", (5,)), CALM), "Risk pays only in calm markets."),
    Idea("style_trend", style_trend, (1,), _ROTATE, "1"),
    Idea("style_trend", style_trend, (6,), _ROTATE, "6"),
    Idea("style_trend", style_trend, (12,), _ROTATE, "12"),
    Idea("style_trend", style_trend, (12, 1), _ROTATE, "12_skip1"),
    Idea("style_reversal", style_reversal, (36,), "Popular kinds of share become dear.", "36"),
    Idea("style_reversal", style_reversal, (60,), "Popular kinds of share become dear.", "60"),
    Idea("winners_own_trend", own_trend, (WINNERS,), "Trend following itself runs in streaks."),
    Idea("calm_own_trend", own_trend, (CALM,), "Demand for steady shares runs in streaks."),
)
REASONS = {idea.family: idea.reason for idea in IDEAS}


def screen(panel: StylePanel, ideas: Sequence[Idea] = IDEAS) -> ScreenResult:
    """Stage 1. Later months are cut off before anything is computed."""
    panel = panel.until(SCREEN_END)
    span = slice(SCREEN_START, SCREEN_END)
    return screen_nets(
        {idea.name: (idea.family, idea.net(panel).loc[span]) for idea in ideas},
        panel.market.loc[span],
        everything(panel).loc[span],
    )


def confirm(
    panel: StylePanel, benchmark: pd.Series, screened: ScreenResult, ideas: Sequence[Idea] = IDEAS
) -> ConfirmResult:
    """Stage 2, for the screened survivors only."""
    span = slice(CONFIRM_START, panel.market.index[-1])
    by_name = {idea.name: idea for idea in ideas}
    return confirm_nets(
        {
            name: (by_name[name].family, by_name[name].net(panel).loc[span])
            for name in screened.survivors
        },
        benchmark.reindex(panel.market.loc[span].index),
        everything(panel).loc[span],
        screened,
    )
