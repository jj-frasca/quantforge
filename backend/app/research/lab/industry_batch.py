"""A pre-registered batch of industry ideas, screened once and confirmed once (ADR-499)."""

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cache
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.cross_sectional.preregistered_active_test import (
    hac_one_sided_t,
    hac_t_rows,
)
from app.research.lab.gate import minbtl_years
from app.validation.deflated_sharpe import deflated_sharpe, robust_sharpe_dispersion
from app.validation.pbo import probability_of_backtest_overfitting

Array = npt.NDArray[np.float64]

HOLD = 10
MIN_RANKED = 20
SCREEN_START = pd.Period("1931-07", "M")
SCREEN_END = pd.Period("1999-12", "M")
CONFIRM_START = pd.Period("2000-01", "M")
SCREEN_ALPHA = 0.01
MAX_SURVIVORS = 5
CONFIRM_ALPHA = 0.05
NULL_DRAWS = 20_000
MISSING = -99.0


@dataclass(frozen=True)
class IndustryPanel:
    """Monthly industry data. Firm counts and sizes are as of the start of each month."""

    value: pd.DataFrame
    equal: pd.DataFrame
    firms: pd.DataFrame
    size: pd.DataFrame
    market: pd.Series

    def until(self, last: pd.Period) -> "IndustryPanel":
        return replace(self, **{name: getattr(self, name).loc[:last] for name in vars(self)})


def parse_sections(text: str) -> dict[str, pd.DataFrame]:
    """French library CSV text -> its monthly sections by title, raw units, missing as NaN."""
    sections: dict[str, pd.DataFrame] = {}
    title = ""
    header: list[str] | None = None
    rows: list[list[str]] = []

    def close() -> None:
        nonlocal header, rows
        if header is not None and rows:
            index = pd.PeriodIndex([f"{row[0][:4]}-{row[0][4:]}" for row in rows], freq="M")
            values = np.array([row[1:] for row in rows], dtype=np.float64)
            frame = pd.DataFrame(values, index=index, columns=header)
            if title in sections or not frame.index.is_unique:
                raise ValueError(f"section {title!r} repeats")
            sections[title] = frame.where(frame > MISSING)
        header, rows = None, []

    for line in text.splitlines():
        cells = [cell.strip() for cell in line.split(",")]
        if len(cells[0]) == 6 and cells[0].isdigit():
            if header is None or len(cells) != len(header) + 1:
                raise ValueError(f"row without a matching header: {line[:40]!r}")
            rows.append(cells)
        elif cells[0] == "" and len(cells) > 1:
            close()
            header = cells[1:]
        elif line.strip() and not cells[0].isdigit():
            close()
            title = line.strip()
    close()
    return sections


def build_panel(industries: str, factors: str) -> IndustryPanel:
    parts = parse_sections(industries)
    (factor,) = parse_sections(factors).values()
    value = parts["Average Value Weighted Returns -- Monthly"] / 100.0
    panel = IndustryPanel(
        value=value,
        equal=parts["Average Equal Weighted Returns -- Monthly"] / 100.0,
        firms=parts["Number of Firms in Portfolios"],
        size=parts["Average Firm Size"],
        market=(factor["Mkt-RF"] + factor["RF"]) / 100.0,
    )
    for name, frame in vars(panel).items():
        if not frame.index.equals(value.index):
            raise ValueError(f"{name} does not cover the same months")
        if name != "market" and list(frame.columns) != list(value.columns):
            raise ValueError(f"{name} does not cover the same industries")
    if len(value) != (value.index[-1] - value.index[0]).n + 1:
        raise ValueError("months must be consecutive")
    return panel


def _windows(frame: pd.DataFrame | pd.Series, months: int) -> Array:
    values = frame.to_numpy(dtype=np.float64)
    if values.ndim == 1:
        values = values[:, None]
    padded = np.vstack([np.full((months - 1, values.shape[1]), np.nan), values])
    return np.lib.stride_tricks.sliding_window_view(padded, months, axis=0)


def _like(panel: IndustryPanel, values: Array) -> pd.DataFrame:
    return pd.DataFrame(values, index=panel.value.index, columns=panel.value.columns)


def _logs(frame: pd.DataFrame) -> pd.DataFrame:
    return np.log1p(frame.clip(lower=-0.9999))


def _sum(frame: pd.DataFrame, months: int, skip: int = 0) -> pd.DataFrame:
    return frame.rolling(months).sum().shift(skip)


@dataclass(frozen=True)
class _Fit:
    alpha: Array
    beta: Array
    residual_sd: Array
    correlation: Array


def _market_fit(panel: IndustryPanel, months: int) -> _Fit:
    r = _windows(panel.value, months)
    m = _windows(panel.market, months)
    r_mean, m_mean = r.mean(axis=2), m.mean(axis=2)
    covariance = (r * m).mean(axis=2) - r_mean * m_mean
    m_var, r_var = m.var(axis=2), r.var(axis=2)
    beta = covariance / m_var
    return _Fit(
        alpha=r_mean - beta * m_mean,
        beta=beta,
        residual_sd=np.sqrt(np.maximum(r_var - beta**2 * m_var, 0.0)),
        correlation=covariance / np.sqrt(m_var * r_var),
    )


def momentum(panel: IndustryPanel, months: int, skip: int = 0) -> pd.DataFrame:
    return _sum(_logs(panel.value), months - skip, skip)


def long_reversal(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return -_sum(_logs(panel.value), months - 12, 12)


def low_volatility(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return -panel.value.rolling(months).std()


def low_beta(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return _like(panel, -_market_fit(panel, months).beta)


def residual_momentum(panel: IndustryPanel, months: int) -> pd.DataFrame:
    fit = _market_fit(panel, months)
    recent = panel.value.rolling(12).mean().to_numpy()
    market = panel.market.rolling(12).mean().to_numpy()[:, None]
    return _like(panel, (recent - fit.alpha - fit.beta * market) / fit.residual_sd)


def same_month(panel: IndustryPanel, years: int) -> pd.DataFrame:
    terms = [panel.value.shift(12 * year - 1) for year in range(1, years + 1)]
    return _like(panel, np.mean([term.to_numpy() for term in terms], axis=0))


def acceleration(panel: IndustryPanel, months: int) -> pd.DataFrame:
    recent = _sum(_logs(panel.value), months)
    return recent - recent.shift(months)


def low_skewness(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return -panel.value.rolling(months).skew()


def low_best_month(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return -panel.value.rolling(months).max()


def near_high(panel: IndustryPanel, months: int) -> pd.DataFrame:
    level = _logs(panel.value).cumsum()
    return level - level.rolling(months).max()


def deep_drawdown(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return -near_high(panel, months)


def steady_gains(panel: IndustryPanel, months: int) -> pd.DataFrame:
    gains = (panel.value > 0.0).astype(float).where(panel.value.notna())
    return gains.rolling(months).mean()


def smooth_momentum(panel: IndustryPanel, months: int) -> pd.DataFrame:
    window = panel.value.rolling(months)
    return window.mean() / window.std()


def low_own_risk(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return _like(panel, -_market_fit(panel, months).residual_sd)


def low_downside_beta(panel: IndustryPanel, months: int) -> pd.DataFrame:
    r, m = _windows(panel.value, months), _windows(panel.market, months)
    down = (m < 0.0).astype(np.float64)
    count = down.sum(axis=2)
    with np.errstate(invalid="ignore", divide="ignore"):
        r_mean = (r * down).sum(axis=2) / count
        m_mean = (m * down).sum(axis=2) / count
        covariance = (r * m * down).sum(axis=2) / count - r_mean * m_mean
        variance = (m * m * down).sum(axis=2) / count - m_mean**2
        beta = np.where(count >= 12, covariance / variance, np.nan)
    return _like(panel, -beta)


def low_coskewness(panel: IndustryPanel, months: int) -> pd.DataFrame:
    r, m = _windows(panel.value, months), _windows(panel.market, months)
    r_gap = r - r.mean(axis=2, keepdims=True)
    m_gap = m - m.mean(axis=2, keepdims=True)
    scale = r.std(axis=2) * m.var(axis=2)
    return _like(panel, -(r_gap * m_gap**2).mean(axis=2) / scale)


def low_correlation(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return _like(panel, -_market_fit(panel, months).correlation)


def market_spillover(panel: IndustryPanel, months: int) -> pd.DataFrame:
    lagged = replace(panel, market=panel.market.shift(1))
    beta = _market_fit(lagged, months).beta
    return _like(panel, beta * panel.market.to_numpy()[:, None])


def _only_when(scores: pd.DataFrame, state: pd.Series) -> pd.DataFrame:
    return scores.where(np.broadcast_to(state.to_numpy()[:, None], scores.shape))


def dispersed_momentum(panel: IndustryPanel, months: int) -> pd.DataFrame:
    spread = panel.value.std(axis=1).rolling(months).mean()
    return _only_when(momentum(panel, months), spread > spread.expanding(60).median())


def up_market_momentum(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return _only_when(momentum(panel, months), panel.market.rolling(36).sum() > 0.0)


def calm_market_momentum(panel: IndustryPanel, months: int) -> pd.DataFrame:
    risk = panel.market.rolling(6).std()
    return _only_when(momentum(panel, months), risk < risk.expanding(60).median())


def few_entrants(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return -np.log(panel.firms.where(panel.firms > 0)).diff(months)


def _log_cap(panel: IndustryPanel) -> pd.DataFrame:
    cap = panel.firms * panel.size
    return np.log(cap.where(cap > 0))


def low_issuance(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return _sum(_logs(panel.value), months, 1) - _log_cap(panel).diff(months)


def shrinking_share(panel: IndustryPanel, months: int) -> pd.DataFrame:
    cap = _log_cap(panel)
    total = np.log(np.exp(cap).sum(axis=1))
    return -cap.sub(total, axis=0).diff(months)


def small_firms_lead(panel: IndustryPanel, months: int) -> pd.DataFrame:
    return _sum(_logs(panel.equal), months) - _sum(_logs(panel.value), months)


def small_average_size(panel: IndustryPanel) -> pd.DataFrame:
    return -np.log(panel.size.where(panel.size > 0))


def combined_momentum(panel: IndustryPanel) -> pd.DataFrame:
    ranks = [momentum(panel, months).rank(axis=1, pct=True) for months in (1, 6, 12)]
    return ranks[0] + ranks[1] + ranks[2]


def calm_winners(panel: IndustryPanel) -> pd.DataFrame:
    return momentum(panel, 12).rank(axis=1, pct=True) + low_volatility(panel, 36).rank(
        axis=1, pct=True
    )


@dataclass(frozen=True)
class Setting:
    family: str
    signal: Callable[..., pd.DataFrame]
    options: tuple[tuple[str, int], ...] = ()

    @property
    def name(self) -> str:
        return "_".join([self.family, *(f"{key}{value}" for key, value in self.options)])

    def scores(self, panel: IndustryPanel) -> pd.DataFrame:
        return self.signal(panel, **dict(self.options))


# Family -> why the best-ranked industries might earn more.
REASONS = {
    "momentum": "News about an industry reaches prices slowly.",
    "long_reversal": "Investors overreact to several years of good or bad results.",
    "low_volatility": "Investors who cannot borrow overpay for risky industries.",
    "low_beta": "The same limit on borrowing, measured against the market.",
    "residual_momentum": "Industry news is clearer once market moves are taken out.",
    "same_month": "Yearly patterns in demand and money flows repeat.",
    "acceleration": "Improving trends attract buyers before long trends do.",
    "low_skewness": "Investors overpay for industries that look like lottery tickets.",
    "low_best_month": "One spectacular month attracts late buyers.",
    "near_high": "Investors hesitate to pay a record price, so good news is priced late.",
    "deep_drawdown": "Forced sellers push fallen industries too low.",
    "steady_gains": "Small steady gains draw less notice than one jump.",
    "smooth_momentum": "The same, weighing gains against their variation.",
    "low_own_risk": "Industry-specific risk draws optimistic buyers.",
    "low_downside_beta": "Industries that hold up in falls lose less to recover from.",
    "low_coskewness": "Industries that do badly in turbulent markets must pay more.",
    "low_correlation": "Industries that move alone get less attention from index traders.",
    "market_spillover": "Some industries react to market news a month late.",
    "dispersed_momentum": "Trends carry more news when industries move apart.",
    "up_market_momentum": "Trend followers are overconfident after rising markets.",
    "calm_market_momentum": "Trends break in turbulent markets.",
    "few_entrants": "Profits last where few new companies arrive.",
    "low_issuance": "Industries that raise much new capital later earn less on it.",
    "shrinking_share": "Money chases industries whose share of the market has grown.",
    "small_firms_lead": "Small companies in an industry can show its news first.",
    "small_average_size": "Industries of small companies are followed less.",
    "combined_momentum": "Trends that agree over several spans are more reliable.",
    "calm_winners": "Trends in calm industries are less likely to be noise.",
}


def _months(family: str, signal: Callable[..., pd.DataFrame], *spans: int) -> list[Setting]:
    return [Setting(family, signal, (("months", span),)) for span in spans]


SETTINGS: tuple[Setting, ...] = (
    *_months("momentum", momentum, 1, 6, 12),
    Setting("momentum", momentum, (("months", 12), ("skip", 1))),
    *_months("long_reversal", long_reversal, 36, 60),
    *_months("low_volatility", low_volatility, 12, 36, 60),
    *_months("low_beta", low_beta, 36, 60),
    *_months("residual_momentum", residual_momentum, 36, 60),
    *(Setting("same_month", same_month, (("years", years),)) for years in (5, 10, 20)),
    *_months("acceleration", acceleration, 6),
    *_months("low_skewness", low_skewness, 60),
    *_months("low_best_month", low_best_month, 12),
    *_months("near_high", near_high, 12, 36),
    *_months("deep_drawdown", deep_drawdown, 60),
    *_months("steady_gains", steady_gains, 12),
    *_months("smooth_momentum", smooth_momentum, 12),
    *_months("low_own_risk", low_own_risk, 36, 60),
    *_months("low_downside_beta", low_downside_beta, 60),
    *_months("low_coskewness", low_coskewness, 60),
    *_months("low_correlation", low_correlation, 36, 60),
    *_months("market_spillover", market_spillover, 36, 60),
    *_months("dispersed_momentum", dispersed_momentum, 12),
    *_months("up_market_momentum", up_market_momentum, 12),
    *_months("calm_market_momentum", calm_market_momentum, 12),
    *_months("few_entrants", few_entrants, 12, 36),
    *_months("low_issuance", low_issuance, 12, 36, 60),
    *_months("shrinking_share", shrinking_share, 36),
    *_months("small_firms_lead", small_firms_lead, 1, 12),
    Setting("small_average_size", small_average_size),
    Setting("combined_momentum", combined_momentum),
    Setting("calm_winners", calm_winners),
)


def target_weights(panel: IndustryPanel, scores: pd.DataFrame | None) -> Array:
    """Weights chosen at each month's end. No scores means every live industry equally."""
    live = (panel.value.notna() & (panel.firms > 0)).to_numpy()
    weights = np.zeros(live.shape)
    ranked = None if scores is None else scores.to_numpy(dtype=np.float64)
    for month in range(len(live)):
        members = np.flatnonzero(live[month])
        if ranked is not None:
            usable = members[np.isfinite(ranked[month, members])]
            if len(usable) >= MIN_RANKED:
                order = np.argsort(-ranked[month, usable], kind="stable")
                members = usable[order[:HOLD]]
        if len(members):
            weights[month, members] = 1.0 / len(members)
    return weights


def net_returns(
    panel: IndustryPanel, weights: Array, cost_rate: float = DEFAULT_COST_RATE
) -> pd.Series:
    """Month t earns the weights chosen at the end of month t-1, less the cost of reaching them."""
    returns = np.nan_to_num(panel.value.to_numpy(dtype=np.float64))
    out = np.full(len(returns), np.nan)
    held = np.zeros(returns.shape[1])
    for month in range(1, len(returns)):
        target = weights[month - 1]
        turnover = float(np.abs(target - held).sum())
        gross = float(target @ returns[month])
        out[month] = gross - cost_rate * turnover
        held = target * (1.0 + returns[month]) / (1.0 + gross)
    return pd.Series(out, index=panel.value.index)


def hac_lag(n_obs: int) -> int:
    return math.ceil(1.3 * math.sqrt(n_obs))


@cache
def _null_t(n_obs: int) -> Array:
    rng = np.random.default_rng(499)
    draws = [
        hac_t_rows(rng.standard_normal((2_000, n_obs)), hac_lag(n_obs))
        for _ in range(NULL_DRAWS // 2_000)
    ]
    return np.sort(np.concatenate(draws))


def one_sided_p(active: pd.Series) -> float:
    """P(t at least this large) when the true mean is zero, by simulation at the same length."""
    lag = hac_lag(len(active))
    observed = hac_one_sided_t(active.to_numpy(dtype=np.float64), lag).t
    null = _null_t(len(active))
    return float((1 + len(null) - np.searchsorted(null, observed, side="left")) / (1 + len(null)))


def holm(p_values: Sequence[float]) -> list[float]:
    order = np.argsort(p_values, kind="stable")
    adjusted = [0.0] * len(p_values)
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (len(p_values) - rank) * p_values[index]))
        adjusted[index] = running
    return adjusted


def _sharpe(active: pd.Series) -> float:
    return float(active.mean() / active.std() * math.sqrt(12.0))


class SettingResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    family: str
    yearly_return: float
    yearly_active_vs_market: float
    yearly_active_vs_equal: float
    active_ratio_vs_market: float
    p_vs_market: float
    p_vs_equal: float
    p: float


def score(
    name: str, family: str, net: pd.Series, market: pd.Series, equal: pd.Series
) -> SettingResult:
    frame = pd.DataFrame({"net": net, "market": market, "equal": equal})
    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError(f"{name} has missing months in the tested span")
    vs_market, vs_equal = frame["net"] - frame["market"], frame["net"] - frame["equal"]
    p_market, p_equal = one_sided_p(vs_market), one_sided_p(vs_equal)
    return SettingResult(
        name=name,
        family=family,
        yearly_return=float((1.0 + net).prod() ** (12.0 / len(net)) - 1.0),
        yearly_active_vs_market=float(vs_market.mean() * 12.0),
        yearly_active_vs_equal=float(vs_equal.mean() * 12.0),
        active_ratio_vs_market=_sharpe(vs_market),
        p_vs_market=p_market,
        p_vs_equal=p_equal,
        p=max(p_market, p_equal),
    )


class ScreenResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    settings: int
    families: int
    results: list[SettingResult]
    survivors: list[str]
    overfitting_probability: float
    deflated_ratio: dict[str, float]
    years: float
    required_years: dict[str, float]


def select_survivors(results: Sequence[SettingResult]) -> list[str]:
    best: dict[str, SettingResult] = {}
    for result in results:
        held = best.get(result.family)
        if held is None or result.p < held.p:
            best[result.family] = result
    passing = sorted((r for r in best.values() if r.p <= SCREEN_ALPHA), key=lambda r: r.p)
    return [result.name for result in passing[:MAX_SURVIVORS]]


Nets = Mapping[str, tuple[str, pd.Series]]
type Comparator = pd.Series | Mapping[str, pd.Series]


def _score_all(nets: Nets, market: pd.Series, other: Comparator) -> list[SettingResult]:
    """`other` is one series for every setting, or one series per setting name."""
    return [
        score(
            name,
            family,
            net,
            market,
            other if isinstance(other, pd.Series) else other[name],
        )
        for name, (family, net) in nets.items()
    ]


def screen_nets(nets: Nets, market: pd.Series, other: Comparator) -> ScreenResult:
    """Stage 1 for net returns by setting name, each with its family, against two comparators."""
    results = _score_all(nets, market, other)
    ratios = {r.name: r.active_ratio_vs_market for r in results}
    survivors = select_survivors(results)
    dispersion = robust_sharpe_dispersion(list(ratios.values()))
    return ScreenResult(
        start=str(market.index[0]),
        end=str(market.index[-1]),
        settings=len(nets),
        families=len({family for family, _ in nets.values()}),
        results=results,
        survivors=survivors,
        overfitting_probability=probability_of_backtest_overfitting(
            np.column_stack([(net - market).to_numpy() for _, net in nets.values()])
        ),
        deflated_ratio={
            name: deflated_sharpe(ratios[name], len(nets), dispersion) for name in survivors
        },
        years=len(market) / 12.0,
        required_years={name: minbtl_years(len(nets), ratios[name]) for name in survivors},
    )


def screen(panel: IndustryPanel, settings: Sequence[Setting] = SETTINGS) -> ScreenResult:
    """Stage 1. Later months are cut off before anything is computed."""
    panel = panel.until(SCREEN_END)
    span = slice(SCREEN_START, SCREEN_END)
    nets = {
        s.name: (
            s.family,
            net_returns(panel, target_weights(panel, s.scores(panel))).loc[span],
        )
        for s in settings
    }
    equal = net_returns(panel, target_weights(panel, None)).loc[span]
    return screen_nets(nets, panel.market.loc[span], equal)


class ConfirmResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    results: list[SettingResult]
    adjusted_p: dict[str, float]
    leads: list[str]


def can_lead(screened: Mapping[str, Any]) -> list[str]:
    """The survivors of a saved screen that stage 2 could still turn into leads."""
    return [
        name
        for name in screened["survivors"]
        if screened["deflated_ratio"][name] > 0.0
        and screened["overfitting_probability"] < 0.5
        and screened["years"] >= screened["required_years"][name]
    ]


def eligible(screened: ScreenResult) -> ScreenResult:
    return screened.model_copy(update={"survivors": can_lead(screened.model_dump())})


def confirm_nets(
    nets: Nets, market: pd.Series, other: Comparator, screened: ScreenResult
) -> ConfirmResult:
    """Stage 2 for the survivors' net returns."""
    if not screened.survivors:
        raise ValueError("no setting passed the screen, so the holdout stays closed")
    results = _score_all({name: nets[name] for name in screened.survivors}, market, other)
    adjusted = dict(zip(screened.survivors, holm([r.p for r in results]), strict=True))
    leads = [name for name in can_lead(screened.model_dump()) if adjusted[name] <= CONFIRM_ALPHA]
    return ConfirmResult(
        start=str(market.index[0]),
        end=str(market.index[-1]),
        results=results,
        adjusted_p=adjusted,
        leads=leads,
    )


def confirm(
    panel: IndustryPanel,
    benchmark: pd.Series,
    screened: ScreenResult,
    settings: Sequence[Setting] = SETTINGS,
) -> ConfirmResult:
    """Stage 2, for the screened survivors only."""
    by_name = {s.name: s for s in settings}
    span = slice(CONFIRM_START, panel.value.index[-1])
    nets = {
        name: (
            by_name[name].family,
            net_returns(panel, target_weights(panel, by_name[name].scores(panel))).loc[span],
        )
        for name in screened.survivors
    }
    equal = net_returns(panel, target_weights(panel, None)).loc[span]
    return confirm_nets(nets, benchmark.reindex(equal.index), equal, screened)
