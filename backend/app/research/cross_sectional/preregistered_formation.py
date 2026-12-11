"""Annual GP/A formation pre-registered by ADR-454 §1 and §3 (synthetic-tested; no data read)."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

import pandas as pd

from app.research.cross_sectional.long_only import long_only_weights

_FINANCIAL_SIC = range(6000, 7000)
_LAG_SESSIONS = 5
_MAX_FYE_AGE = pd.DateOffset(months=18)


@dataclass(frozen=True)
class AnnualFiling:
    cik: str
    form: str
    filed: date
    fiscal_year_end: date
    gross_profit: float | None
    revenues: float | None
    cost_of_revenue: float | None
    total_assets: float | None


@dataclass(frozen=True)
class Member:
    """An index member (one share class) at the formation date."""

    cik: str
    symbol: str
    sic: int
    dollar_volume: float


@dataclass(frozen=True)
class Formation:
    holdings: list[str]
    benchmark: list[str]
    n_members: int
    n_excluded_financial: int
    n_scorable: int
    n_unscorable: int


def gross_profitability_of(filing: AnnualFiling) -> float | None:
    """GP/A: reported gross profit, else revenues - cost of revenue; None if unscorable."""
    if filing.total_assets is None or not filing.total_assets > 0.0:
        return None
    gross = filing.gross_profit
    if gross is None and filing.revenues is not None and filing.cost_of_revenue is not None:
        gross = filing.revenues - filing.cost_of_revenue
    return None if gross is None else gross / filing.total_assets


def lag_satisfied(filed: date, formation: pd.Timestamp, sessions: pd.DatetimeIndex) -> bool:
    """ADR-454 §1: at least five sessions strictly after the filing date and before formation."""
    between = sessions[(sessions > pd.Timestamp(filed)) & (sessions < formation)]
    return len(between) >= _LAG_SESSIONS


def _eligible_filing(
    filings: Sequence[AnnualFiling], formation: pd.Timestamp, sessions: pd.DatetimeIndex
) -> AnnualFiling | None:
    """Latest original 10-K with five complete sessions strictly between filing and formation."""
    oldest_fye = (formation - _MAX_FYE_AGE).date()
    best: AnnualFiling | None = None
    for filing in filings:
        if filing.form != "10-K" or filing.fiscal_year_end < oldest_fye:
            continue
        if not lag_satisfied(filing.filed, formation, sessions):
            continue
        if best is None or (filing.filed, filing.fiscal_year_end) > (
            best.filed,
            best.fiscal_year_end,
        ):
            best = filing
    return best


def form_gp_portfolio(
    formation: pd.Timestamp,
    sessions: pd.DatetimeIndex,
    members: Sequence[Member],
    filings: Sequence[AnnualFiling],
) -> Formation:
    """Select ADR-454's top GP/A quintile and its equal-weight benchmark at one formation close.

    Notes:
        The benchmark is the scorable eligible set, so book minus benchmark is selection only
        (implementation record choice 5).
    """
    if formation not in sessions:
        raise ValueError("formation must be a supplied session")
    symbols = [m.symbol for m in members]
    if len(set(symbols)) != len(symbols):
        raise ValueError("member symbols must be unique")
    non_financial = [m for m in members if m.sic not in _FINANCIAL_SIC]
    by_issuer: dict[str, Member] = {}
    for member in sorted(non_financial, key=lambda m: m.symbol):
        kept = by_issuer.get(member.cik)
        if kept is None or member.dollar_volume > kept.dollar_volume:
            by_issuer[member.cik] = member
    filings_by_cik: dict[str, list[AnnualFiling]] = {}
    for filing in filings:
        filings_by_cik.setdefault(filing.cik, []).append(filing)
    scores: dict[str, float] = {}
    for cik, member in by_issuer.items():
        chosen = _eligible_filing(filings_by_cik.get(cik, []), formation, sessions)
        score = None if chosen is None else gross_profitability_of(chosen)
        if score is not None:
            scores[member.symbol] = score
    ordered = sorted(scores)
    holdings: list[str] = []
    if ordered:
        panel = pd.DataFrame([[scores[s] for s in ordered]], columns=ordered)
        weights = long_only_weights(panel, quantile=0.2).iloc[0]
        holdings = sorted(weights.index[weights > 0.0])
    return Formation(
        holdings=holdings,
        benchmark=ordered,
        n_members=len(members),
        n_excluded_financial=len(members) - len(non_financial),
        n_scorable=len(scores),
        n_unscorable=len(by_issuer) - len(scores),
    )
