"""Conditional offline original-filing panel and funded comparisons (ADR431).

Source authenticity, historical availability and no-event inventory completeness
remain explicit audited assumptions. No acquisition, search or graduation occurs.
"""

import bisect
import hashlib
import json
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from itertools import pairwise
from typing import Any, cast

import pandas as pd

from app.data.fundamentals import FundamentalsHistory
from app.data.models import DataQualityReport, PriceBar
from app.data.original_filing_bundle import (
    OriginalFiling,
    VerifiedOriginalFiling,
    verify_original_filing,
)
from app.data.quality.engine import DataQualityEngine
from app.research.cross_sectional.prospective_portfolio import exact_funded_screen
from app.research.cross_sectional.published_portfolio import FundedHoldResult, funded_hold
from app.research.fundamentals.record import FundamentalRecord, compute_fundamental_record
from app.research.valuation.multiples import compute_multiples
from app.research.valuation.price_join import attach_fiscal_year_prices


@dataclass(frozen=True)
class EventAudit:
    document: bytes
    sha256: str
    event_date: date
    audit_reference: str
    disposition: str = "NO_CHANGE"


@dataclass(frozen=True)
class SecurityAudit:
    span_start: date
    span_end: date
    adjustment_basis_vintage: date
    inventory_complete: bool
    same_share_basis: bool
    continuity_assumption: str
    inventory_reference: str
    events: tuple[EventAudit, ...] = ()


@dataclass(frozen=True)
class PriceEvidence:
    symbol: str
    bars: tuple[PriceBar, ...]
    expected_sessions: tuple[datetime, ...]
    adjustment_basis_vintage: date
    source_reference: str


@dataclass(frozen=True)
class PanelSecurity:
    filings: tuple[OriginalFiling, ...]
    prices: PriceEvidence
    audit: SecurityAudit


@dataclass(frozen=True)
class OriginalPanelBundle:
    calendar: tuple[datetime, ...]
    evaluation_sessions: tuple[datetime, ...]
    securities: tuple[PanelSecurity, ...]
    benchmark: PriceEvidence
    calendar_complete_assertion: str
    synthetic_calendar: bool = True


@dataclass(frozen=True)
class ScoreObservation:
    symbol: str
    cik: int
    execution_time: datetime
    information_cutoff: datetime
    filed_date: date
    source_sha256: str
    original_history: FundamentalsHistory
    priced_history: FundamentalsHistory
    record: FundamentalRecord


@dataclass(frozen=True)
class ValidatedPrices:
    claim: PriceEvidence
    bars: tuple[PriceBar, ...]
    sha256: str
    quality_report: DataQualityReport


@dataclass(frozen=True)
class SegmentAccount:
    ordinal: int
    sessions: tuple[datetime, ...]
    selected: tuple[str, ...]
    top_quintile: FundedHoldResult
    eligible_equalweight: FundedHoldResult
    spy: FundedHoldResult
    exact_screen: dict[str, Any]
    exposure: tuple[float, ...]


@dataclass(frozen=True)
class OriginalPanelResult:
    bundle: OriginalPanelBundle
    observations: tuple[ScoreObservation, ...]
    segments: tuple[SegmentAccount, ...]
    prices: tuple[ValidatedPrices, ...]
    filing_hashes: tuple[str, ...]
    audit_hashes: tuple[str, ...]
    financial_gates: str = "NOT MEASURED"
    alpha_improved: bool = False


def _sessions(values: tuple[datetime, ...], label: str) -> None:
    if not values or any(
        not isinstance(t, datetime) or t.tzinfo is None or t.utcoffset() != timedelta(0)
        for t in values
    ):
        raise ValueError(f"{label} requires aware UTC sessions")
    if any(a >= b or a.date() == b.date() for a, b in pairwise(values)):
        raise ValueError(f"{label} requires ordered unique session dates")


def _prices(
    claim: PriceEvidence, calendar: tuple[datetime, ...], required: set[datetime]
) -> ValidatedPrices:
    _sessions(claim.expected_sessions, "price calendar")
    if not claim.source_reference.strip() or claim.symbol != claim.symbol.strip().upper():
        raise ValueError("price source reference and normalized symbol required")
    if not set(claim.expected_sessions).issubset(calendar) or not required.issubset(
        claim.expected_sessions
    ):
        raise ValueError("price calendar must cover all evaluation and predecessor quotes")
    start = calendar.index(claim.expected_sessions[0])
    end = calendar.index(claim.expected_sessions[-1])
    if calendar[start : end + 1] != claim.expected_sessions:
        raise ValueError("one contiguous quote span within supplied calendar required")
    if claim.adjustment_basis_vintage < claim.expected_sessions[-1].date():
        raise ValueError("price adjustment basis vintage precedes quotes")
    bars = tuple(PriceBar.model_validate(b.model_dump(round_trip=True)) for b in claim.bars)
    if tuple(b.timestamp_utc for b in bars) != claim.expected_sessions:
        raise ValueError("prices require exact declared calendar coverage; no drop or fill")
    report = DataQualityEngine().check(list(bars), claim.symbol, expected_source="yfinance")
    if not report.passed:
        raise ValueError("price quality failed")
    raw = json.dumps(
        [b.model_dump(mode="json") for b in bars], sort_keys=True, separators=(",", ":")
    ).encode()
    return ValidatedPrices(claim, bars, hashlib.sha256(raw).hexdigest(), report)


def _audit(security: PanelSecurity, earliest: date) -> tuple[str, ...]:
    audit = security.audit
    if (
        audit.inventory_complete is not True
        or audit.same_share_basis is not True
        or not audit.continuity_assumption.strip()
        or not audit.inventory_reference.strip()
    ):
        raise ValueError("complete inventory and same-share-basis continuity assertions required")
    if (
        audit.span_start > earliest
        or audit.span_end < security.prices.adjustment_basis_vintage
        or audit.adjustment_basis_vintage != security.prices.adjustment_basis_vintage
    ):
        raise ValueError(
            "no-change audit must cover full financial/quote span through basis vintage"
        )
    hashes = []
    for event in audit.events:
        actual = hashlib.sha256(event.document).hexdigest()
        if (
            not event.document
            or actual != event.sha256
            or not event.audit_reference.strip()
            or event.disposition != "NO_CHANGE"
            or not audit.span_start <= event.event_date <= audit.span_end
        ):
            raise ValueError("event bytes/hash/audit/date or no-change disposition invalid")
        hashes.append(actual)
    return tuple(hashes)


def _observation(
    verified: VerifiedOriginalFiling,
    execution: datetime,
    cutoff: datetime,
    bars: tuple[PriceBar, ...],
    symbol: str,
    cik: int,
) -> ScoreObservation:
    # Only private locals reverified at the public panel boundary reach this helper.
    available = [b for b in bars if b.timestamp_utc <= cutoff]
    # The caller's exact source timestamps govern availability; fiscal matching uses dates.
    closes = [(b.timestamp_utc.date(), float(b.close / b.adj_factor)) for b in available]
    dates = [d for d, _ in closes]
    history = verified.history
    for year in history.years:
        if year.period_end is None:
            raise ValueError("every annual period requires a fiscal quote anchor")
        ordinal = bisect.bisect_right(dates, year.period_end) - 1
        if ordinal < 0 or (year.period_end - dates[ordinal]).days > 7:
            raise ValueError("annual fiscal quote absent or older than seven calendar days")
    if not available or available[-1].timestamp_utc != cutoff:
        raise ValueError("exact preceding-close valuation quote required")
    priced = attach_fiscal_year_prices(history, closes)
    current = closes[-1][1]
    multiples = compute_multiples(priced, current)
    if (
        multiples.pe_history_n < 2
        or multiples.ps_history_n < 2
        or multiples.pe_percentile is None
        or multiples.ps_percentile is None
    ):
        raise ValueError("two usable positive P/E and P/S historical multiples required")
    record = compute_fundamental_record(priced, current)
    if record.combined_score is None:
        raise ValueError("complete actual combined score required")
    return ScoreObservation(
        symbol,
        cik,
        execution,
        cutoff,
        verified.filed_date,
        verified.source_sha256,
        history,
        priced,
        record,
    )


def evaluate_original_filing_panel(bundle: OriginalPanelBundle) -> OriginalPanelResult:
    """Revalidate original bytes, construct causal scores, then fund two fixed accounts.

    All source/control/scoring evidence validates before the first account call.
    Hashes bind supplied evidence; inventory, origin and historical availability
    remain explicitly conditional. Both accounts start from independent cash1.
    """
    evaluation = tuple(bundle.evaluation_sessions)
    if len(evaluation) != 504:
        raise ValueError("exactly 504 evaluation closes required")
    calendar = tuple(bundle.calendar)
    _sessions(calendar, "supplied calendar")
    _sessions(evaluation, "evaluation calendar")
    if not bundle.calendar_complete_assertion.strip():
        raise ValueError("complete supplied-calendar assertion required")
    positions = {t: i for i, t in enumerate(calendar)}
    try:
        first = positions[evaluation[0]]
    except KeyError as exc:
        raise ValueError("evaluation labels must belong to supplied calendar") from exc
    if first < 1 or calendar[first : first + 504] != evaluation:
        raise ValueError("504 consecutive labels and preceding session required")
    if len(bundle.securities) != 5:
        raise ValueError("exactly five issuer/securities required")
    required = set(evaluation) | {calendar[first - 1]}
    if bundle.benchmark.symbol != "SPY":
        raise ValueError("benchmark identity must be SPY")
    prices = [_prices(s.prices, calendar, required) for s in bundle.securities]
    prices.append(_prices(bundle.benchmark, calendar, required))
    observations: list[ScoreObservation] = []
    filing_hashes: list[str] = []
    audit_hashes: list[str] = []
    identities: list[tuple[str, int]] = []
    for security, price in zip(bundle.securities, prices[:-1], strict=True):
        if not security.filings:
            raise ValueError("original filing history required")
        verified = [verify_original_filing(c) for c in security.filings]
        identity = {(v.symbol, v.cik, v.security_title, v.exchange) for v in verified}
        if len(identity) != 1 or verified[0].symbol != security.prices.symbol:
            raise ValueError("filings require unchanged source-bound security identity")
        symbol, cik = verified[0].symbol, verified[0].cik
        identities.append((symbol, cik))
        if symbol == "SPY":
            raise ValueError("issuer identity cannot be benchmark SPY")
        filing_keys = [(v.filed_date, v.claim.accession) for v in verified]
        if len(set(filing_keys)) != len(filing_keys):
            raise ValueError("duplicate filing identity")
        earliest = min(
            [p.start for v in verified for p in v.claim.periods]
            + [price.bars[0].timestamp_utc.date()]
        )
        audit_hashes.extend(_audit(security, earliest))
        filing_hashes.extend(v.source_sha256 for v in verified)
        eligible = []
        for value in verified:
            if value.filed_date < calendar[0].date():
                raise ValueError("supplied calendar must cover complete filing lag span")
            later = [t for t in calendar if t.date() > value.filed_date]
            if len(later) < 5:
                raise ValueError("supplied calendar must cover all five filing lag sessions")
            eligible.append((later[4], value))
        for ordinal, execution in enumerate(evaluation):
            cutoff = calendar[first + ordinal - 1]
            admitted = [v for at, v in eligible if at <= cutoff]
            if not admitted:
                raise ValueError("no complete original filing eligible at preceding close")
            chosen = max(admitted, key=lambda v: (v.filed_date, v.claim.accession))
            observations.append(_observation(chosen, execution, cutoff, price.bars, symbol, cik))
    if len({s for s, _ in identities}) != 5 or len({c for _, c in identities}) != 5:
        raise ValueError("five unique symbol and CIK identities required")
    by_quote = {p.claim.symbol: {b.timestamp_utc: b.close for b in p.bars} for p in prices}
    universe = [s for s, _ in identities]
    accounts = []
    for ordinal in range(2):
        sessions = evaluation[ordinal * 252 : (ordinal + 1) * 252]
        candidates = [o for o in observations if o.execution_time == sessions[0]]
        ranked = sorted(
            candidates, key=lambda o: (-cast(float, o.record.combined_score), o.cik, o.symbol)
        )
        selected = (ranked[0].symbol,)
        frame = pd.DataFrame(
            {s: [float(by_quote[s][t]) for t in sessions] for s in universe},
            index=pd.DatetimeIndex(sessions),
        )
        spy_frame = pd.DataFrame(
            {"SPY": [float(by_quote["SPY"][t]) for t in sessions]},
            index=pd.DatetimeIndex(sessions),
        )
        endpoints = {
            s: (by_quote[s][sessions[0]], by_quote[s][sessions[-1]]) for s in (*universe, "SPY")
        }
        screen = exact_funded_screen(endpoints, list(selected), universe)
        accounts.append(
            SegmentAccount(
                ordinal,
                sessions,
                selected,
                funded_hold(frame[list(selected)], cost_rate=0.001),
                funded_hold(frame, cost_rate=0.001),
                funded_hold(spy_frame, cost_rate=0.001),
                screen,
                (0.0, *((1.0,) * 252), 0.0),
            )
        )
    return OriginalPanelResult(
        bundle,
        tuple(observations),
        tuple(accounts),
        tuple(prices),
        tuple(filing_hashes),
        tuple(audit_hashes),
    )
