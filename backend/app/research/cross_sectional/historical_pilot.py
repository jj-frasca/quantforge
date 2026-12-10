"""ADR452 two-fixed-original historical pilot, conditional and network-free.

The caller retains original captures and the independently sealed calendar. This
kernel reverifies original claims, keeps native vendor stamps, and makes a separate
calendar-date projection. It neither acquires sources nor authorizes graduation.
"""

import bisect
import hashlib
import math
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

import pandas as pd

from app.data.fundamentals import FundamentalsHistory
from app.data.historical_original import IndexIdentity, OriginalClaim, verify_original_claim
from app.data.models import PriceBar
from app.data.quality.engine import DataQualityEngine
from app.research.cross_sectional.prospective_portfolio import exact_funded_screen
from app.research.cross_sectional.published_portfolio import FundedHoldResult, funded_hold
from app.research.dataset import ResearchDataset, ResearchDatasetEvidence
from app.research.frames import bars_to_frame
from app.research.fundamentals.quality import QualityScore, quality_score
from app.research.fundamentals.record import FundamentalRecord, compute_fundamental_record
from app.research.valuation.price_join import is_clean_split
from app.research.valuation.score import UndervaluationScore, score_valuation

OPERANDS = (
    "revenue",
    "net_income",
    "eps",
    "shares_diluted",
    "free_cash_flow",
    "total_assets",
    "total_current_assets",
    "total_current_liabilities",
    "long_term_debt",
    "gross_profit",
    "operating_cash_flow",
    "retained_earnings",
    "total_equity",
)
PROCESSING_END = datetime(2023, 1, 4, tzinfo=UTC)
CUTOFF_DATES = (date(2020, 12, 31), date(2021, 12, 31))


@dataclass(frozen=True)
class PilotSnapshot:
    raw_primary: bytes
    identity: IndexIdentity
    claim: OriginalClaim


@dataclass(frozen=True)
class PilotPrice:
    symbol: str
    bars: tuple[PriceBar, ...]
    splits: tuple[tuple[date, float], ...]
    basis_vintage: date
    source_reference: str
    request_start: datetime
    request_end: datetime
    adapter_version: str
    git_revision: str
    historical_processing_end: datetime


@dataclass(frozen=True)
class PilotSecurity:
    symbol: str
    cik: int
    sic_code: str
    snapshots: tuple[PilotSnapshot, ...]
    prices: PilotPrice
    class_continuity_assumption: str
    vendor_continuity_assumption: str


@dataclass(frozen=True)
class PilotBundle:
    calendar: tuple[datetime, ...]
    securities: tuple[PilotSecurity, ...]
    benchmark: PilotPrice
    calendar_reference: str


@dataclass(frozen=True)
class PilotValidatedPrice:
    claim: PilotPrice
    canonical_sha256: str
    evidence: ResearchDatasetEvidence
    projection: tuple[tuple[datetime, datetime], ...]
    filter_policy: str = "Historical date slice only; request bounds are actual provider arguments"


@dataclass(frozen=True)
class PilotQuote:
    purpose: str
    period_end: date | None
    session_close: datetime
    native_timestamp: datetime
    canonical_close: str
    adj_factor: str
    raw_close_proxy: float
    filing_basis_factor: float
    filing_basis_price: float


@dataclass(frozen=True)
class PilotObservation:
    symbol: str
    cik: int
    execution_time: datetime
    information_cutoff: datetime
    filed_date: date
    source_sha256: str
    audit_reference: str
    class_identity: str
    raw_title: str
    exchange: str
    original_history: FundamentalsHistory
    priced_history: FundamentalsHistory
    record: FundamentalRecord
    quality_components: QualityScore
    valuation_components: UndervaluationScore
    source_claim: OriginalClaim
    source_exact_values: tuple[tuple[int, tuple[tuple[str, str], ...]], ...]
    source_derivations: tuple[tuple[int, str, str], ...]
    quotes: tuple[PilotQuote, ...]
    split_factor: float


@dataclass(frozen=True)
class PilotAccount:
    gross: FundedHoldResult
    net: FundedHoldResult
    # Cash mark, each actual held-session mark, then liquidated cash mark.
    exposure: tuple[float, ...]


@dataclass(frozen=True)
class PilotSegment:
    ordinal: int
    sessions: tuple[datetime, ...]
    selected: tuple[str, ...]
    eligible: tuple[str, ...]
    top_quintile: PilotAccount
    eligible_equalweight: PilotAccount
    spy: PilotAccount
    exact_screen: dict[str, object]
    cash_equity: tuple[float, ...]


@dataclass(frozen=True)
class PilotResult:
    observations: tuple[PilotObservation, ...]
    segments: tuple[PilotSegment, ...]
    validated_prices: tuple[PilotValidatedPrice, ...]
    verdict: str
    calendar_reference: str
    conditional_assumptions: tuple[tuple[str, str, str], ...]
    financial_gates: str = "NOT MEASURED"
    evaluation_kind: str = "Conditional exploratory retrospective; not OOS confirmation"
    economic_trials: int = 1
    source_attempts: int = 1
    related_episodes: int = 2
    scorer_vintage: str = "Current direct compute_fundamental_record; default closing-assets ROA"


def filing_basis_factor(
    filed: date, vintage: date, splits: tuple[tuple[date, float], ...]
) -> float:
    """Explicit original filing date, with ADR429's unchanged clean-ratio rule."""
    if vintage < filed:
        raise ValueError("split vintage precedes original filing")
    dates = [event_date for event_date, _ in splits]
    if dates != sorted(set(dates)):
        raise ValueError("split dates must be unique and ordered")
    factor = 1.0
    for event_date, ratio in splits:
        if event_date > vintage:
            raise ValueError("split event exceeds captured basis vintage")
        if ratio == 0:
            continue  # Vendor Stock Splits zero sentinel is not an event.
        if not is_clean_split(ratio):
            raise ValueError("unsupported observed split ratio")
        if filed < event_date <= filed + timedelta(days=7):
            raise ValueError("ambiguous postfiling split within seven days")
        if event_date > filed:
            factor *= ratio
    if not math.isfinite(factor) or factor <= 0:
        raise ValueError("invalid cumulative split factor")
    return factor


def _calendar(bundle: PilotBundle) -> tuple[tuple[datetime, ...], dict[date, datetime]]:
    calendar = bundle.calendar
    if not bundle.calendar_reference.strip() or not calendar:
        raise ValueError("sealed calendar reference required")
    if any(t.tzinfo is None or t.utcoffset() != timedelta(0) for t in calendar):
        raise ValueError("calendar closes must be aware UTC")
    digest = hashlib.sha256("\n".join(t.isoformat() for t in calendar).encode()).hexdigest()
    if digest != "81e38a2bf03b37cf729032c1902348aaae175473ef0aee4251932174a437e48a":
        raise ValueError("calendar differs from independently sealed ADR452 closes")
    dates = [t.date() for t in calendar]
    if dates != sorted(set(dates)):
        raise ValueError("calendar dates must be unique and ordered")
    if dates[0] != date(2017, 1, 3) or dates[-1] != date(2023, 1, 3):
        raise ValueError("complete sealed calendar bounds required")
    sessions = tuple(t for t in calendar if t.date() >= date(2021, 1, 4))
    if (
        len(sessions) != 504
        or sessions[0].date() != date(2021, 1, 4)
        or sessions[251].date() != date(2021, 12, 31)
        or sessions[252].date() != date(2022, 1, 3)
    ):
        raise ValueError("fixed two 252-close geometry required")
    mapping = dict(zip(dates, calendar, strict=True))
    if any(d not in mapping for d in CUTOFF_DATES):
        raise ValueError("exact prior decision closes required")
    return sessions, mapping


def _prices(claim: PilotPrice, calendar: dict[date, datetime]) -> PilotValidatedPrice:
    if not claim.source_reference.strip() or claim.historical_processing_end != PROCESSING_END:
        raise ValueError("price source and explicit historical slice required")
    if claim.basis_vintage < date(2023, 1, 3):
        raise ValueError("quote basis vintage predates evaluation")
    dates = [bar.timestamp_utc.date() for bar in claim.bars]
    if dates != sorted(set(dates)) or any(d not in calendar for d in dates):
        raise ValueError("native vendor daily date labels must be unique ordered calendar dates")
    if any(bar.timestamp_utc >= PROCESSING_END for bar in claim.bars):
        raise ValueError("price slice extends beyond predeclared historical end")
    report = DataQualityEngine().check(
        list(claim.bars),
        claim.symbol,
        expected_source="yfinance",
        expected_start=claim.request_start,
        expected_end=claim.request_end,
    )
    if not report.passed:
        raise ValueError("price data quality failed")
    dataset = ResearchDataset(
        frame=bars_to_frame(list(claim.bars)),
        quality_report=report,
        source="yfinance",
        adapter_version=claim.adapter_version,
        start=claim.request_start,
        end=claim.request_end,
        git_commit_hash=claim.git_revision,
    )
    payload = "\n".join(b.model_dump_json() for b in claim.bars).encode()
    return PilotValidatedPrice(
        claim,
        hashlib.sha256(payload).hexdigest(),
        dataset.evidence(),
        tuple((b.timestamp_utc, calendar[b.timestamp_utc.date()]) for b in claim.bars),
    )


def _anchor(period: date, calendar: dict[date, datetime]) -> date:
    dates = list(calendar)
    index = bisect.bisect_right(dates, period) - 1
    if index < 0 or (period - dates[index]).days > 7:
        raise ValueError("fiscal quote has no scheduled close within seven days")
    return dates[index]


def _quote(
    bar: PriceBar, close: datetime, factor: float, purpose: str, period: date | None = None
) -> PilotQuote:
    raw = float(bar.close / bar.adj_factor)
    price = raw * factor
    if not math.isfinite(price) or price <= 0:
        raise ValueError("filing-basis quote must be finite positive")
    return PilotQuote(
        purpose,
        period,
        close,
        bar.timestamp_utc,
        str(bar.close),
        str(bar.adj_factor),
        raw,
        factor,
        price,
    )


def evaluate_historical_pilot(bundle: PilotBundle) -> PilotResult:
    """Refuse any incomplete member before producing either funded comparison."""
    sessions, calendar = _calendar(bundle)
    securities = bundle.securities
    if (
        len(securities) != 5
        or len({s.symbol for s in securities}) != 5
        or len({s.cik for s in securities}) != 5
        or bundle.benchmark.symbol != "SPY"
        or any(s.symbol == "SPY" for s in securities)
    ):
        raise ValueError("exactly five distinct frozen issuers and SPY required")
    prices = (
        *(_prices(s.prices, calendar) for s in securities),
        _prices(bundle.benchmark, calendar),
    )
    price_maps = {p.claim.symbol: {b.timestamp_utc.date(): b for b in p.claim.bars} for p in prices}
    account_dates = {t.date() for t in sessions}
    for evidence in prices:
        if not account_dates <= price_maps[evidence.claim.symbol].keys():
            raise ValueError("missing required account date")
    observations: list[PilotObservation] = []
    for security in securities:
        if (
            security.prices.symbol != security.symbol
            or not security.sic_code.strip()
            or security.sic_code.startswith("6")
            or len(security.snapshots) != 2
            or not security.class_continuity_assumption.strip()
            or not security.vendor_continuity_assumption.strip()
        ):
            raise ValueError("frozen security identity/SIC/conditional assumptions required")
        originals = tuple(
            verify_original_claim(s.raw_primary, s.identity, s.claim) for s in security.snapshots
        )
        if (
            originals[0].filed_date != date(2020, 3, 2)
            or not date(2021, 1, 1) <= originals[1].filed_date <= date(2021, 3, 31)
            or len({o.class_identity for o in originals}) != 1
        ):
            raise ValueError("two fixed original filings and same audited class required")
        bars = price_maps[security.symbol]
        for ordinal, original in enumerate(originals):
            history = original.history
            if (
                original.symbol != security.symbol
                or original.cik != security.cik
                or history.symbol != security.symbol
                or history.cik != security.cik
                or original.common_class_kind != "ordinary_common"
            ):
                raise ValueError("original issuer/class identity mismatch")
            cutoff = calendar[CUTOFF_DATES[ordinal]]
            later = [t for t in bundle.calendar if original.filed_date < t.date() <= cutoff.date()]
            if len(later) < 5:
                raise ValueError("five complete postfiling sessions required")
            if len(history.years) != 2:
                raise ValueError("two actual annual periods required")
            factor = filing_basis_factor(
                original.filed_date, security.prices.basis_vintage, security.prices.splits
            )
            quotes: list[PilotQuote] = []
            priced_years = []
            prior_period: date | None = None
            for year in history.years:
                if (
                    year.period_end is None
                    or year.period_end > original.filed_date
                    or year.shares_scale_repair is not None
                    or year.flow_facts is not None
                    or any(
                        getattr(year, field) is None or not math.isfinite(getattr(year, field))
                        for field in OPERANDS
                    )
                ):
                    raise ValueError(
                        "all thirteen original annual operands required without repair"
                    )
                if (
                    prior_period is not None
                    and not 300 <= (year.period_end - prior_period).days <= 400
                ):
                    raise ValueError("consecutive physical annual periods required")
                prior_period = year.period_end
                anchor = _anchor(year.period_end, calendar)
                if anchor not in bars:
                    raise ValueError("missing exact scheduled fiscal quote anchor")
                quote = _quote(bars[anchor], calendar[anchor], factor, "fiscal", year.period_end)
                quotes.append(quote)
                priced_years.append(year.model_copy(update={"price": quote.filing_basis_price}))
            if cutoff.date() not in bars:
                raise ValueError("missing exact prior decision quote")
            current = _quote(bars[cutoff.date()], cutoff, factor, "decision")
            quotes.append(current)
            priced = history.model_copy(update={"years": tuple(priced_years)})
            record = compute_fundamental_record(
                priced, current.filing_basis_price, sic_code=security.sic_code
            )
            if record.combined_score is None:
                raise ValueError("None combined score makes whole pilot UNEVALUABLE")
            observations.append(
                PilotObservation(
                    security.symbol,
                    security.cik,
                    sessions[ordinal * 252],
                    cutoff,
                    original.filed_date,
                    original.source_sha256,
                    original.audit_reference,
                    original.class_identity,
                    original.raw_title,
                    original.exchange,
                    history,
                    priced,
                    record,
                    quality_score(priced),
                    score_valuation(priced, current.filing_basis_price),
                    security.snapshots[ordinal].claim,
                    original.exact_values,
                    original.derivations,
                    tuple(quotes),
                    factor,
                )
            )
    # All source, price, temporal, identity and financial checks precede ALL accounts.
    segments: list[PilotSegment] = []
    eligible = tuple(s.symbol for s in securities)
    for ordinal in range(2):
        period_sessions = sessions[ordinal * 252 : (ordinal + 1) * 252]
        records = [
            o.record for o in observations if o.information_cutoff.date() == CUTOFF_DATES[ordinal]
        ]
        ranked = sorted(records, key=lambda r: (-float(r.combined_score or 0), r.cik, r.symbol))
        selected = (ranked[0].symbol,)
        endpoints = {
            symbol: (bars[period_sessions[0].date()].close, bars[period_sessions[-1].date()].close)
            for symbol, bars in price_maps.items()
        }
        screen = exact_funded_screen(endpoints, list(selected), list(eligible))

        def account(
            symbols: tuple[str, ...], held_sessions: tuple[datetime, ...] = period_sessions
        ) -> PilotAccount:
            frame = pd.DataFrame(
                {
                    symbol: [float(price_maps[symbol][t.date()].close) for t in held_sessions]
                    for symbol in symbols
                },
                index=pd.DatetimeIndex(held_sessions),
            )
            return PilotAccount(
                funded_hold(frame, cost_rate=0.0),
                funded_hold(frame, cost_rate=0.001),
                (0.0, *((1.0,) * 252), 0.0),
            )

        segments.append(
            PilotSegment(
                ordinal + 1,
                period_sessions,
                selected,
                eligible,
                account(selected),
                account(eligible),
                account(("SPY",)),
                screen,
                (1.0,) * 254,
            )
        )
    return PilotResult(
        tuple(observations),
        tuple(segments),
        prices,
        "SUPPORT" if all(s.exact_screen["screen_passed"] for s in segments) else "NOT_SUPPORTED",
        bundle.calendar_reference,
        tuple(
            (s.symbol, s.class_continuity_assumption, s.vendor_continuity_assumption)
            for s in securities
        ),
    )
