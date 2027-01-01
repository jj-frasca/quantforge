"""New York session checks for the existing paper research book."""

import json
from collections.abc import Mapping
from contextlib import suppress
from datetime import UTC, date, datetime, time, timedelta
from functools import cache
from itertools import pairwise
from pathlib import Path
from types import MappingProxyType
from typing import NamedTuple
from zoneinfo import ZoneInfo

from app.research.dataset import ResearchDataset
from app.research.lab.calendar_batch import _closed, holidays
from app.research.lab.paper import PaperPosition
from app.research.strategies.builder import build_strategy_from_dict
from app.research.strategies.ultimate_oscillator import _LONG

NY = ZoneInfo("America/New_York")
# Extraordinary full closures since RECENT_HISTORY_START. Nasdaq notices
# UPC 068-06, MFQS 2012-002/003, ETA 2018-99 and ETA 2025-1.
_EXTRA_CLOSURES = frozenset(
    {
        date(2007, 1, 2),
        date(2012, 10, 29),
        date(2012, 10, 30),
        date(2018, 12, 5),
        date(2025, 1, 9),
    }
)


@cache
def _holidays(year: int) -> frozenset[date]:
    return frozenset(_closed(d) for d in holidays(year))


def _trading_day(day: date) -> bool:
    return day.weekday() < 5 and day not in _holidays(day.year) and day not in _EXTRA_CLOSURES


def _midnight(day: date) -> datetime:
    return datetime.combine(day, time(), NY).astimezone(UTC)


def session(now: datetime) -> datetime | None:
    """Return today's expected Alpaca daily label only after the regular-close buffer."""
    if now.utcoffset() is None:
        raise ValueError("paper session requires an aware clock")
    local = now.astimezone(NY)
    if local.time() < time(16, 15) or not _trading_day(local.date()):
        return None
    return _midnight(local.date())


def _labels(start: date, end: date) -> list[datetime]:
    days = (start + timedelta(days=i) for i in range((end - start).days + 1))
    return [_midnight(day) for day in days if _trading_day(day)]


def _unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate JSON key in paper book")
    return fields


def identities(book: list[PaperPosition], now: datetime) -> set[tuple[str, str]]:
    keys = {(p.symbol.strip().upper(), p.strategy_name.strip().casefold()) for p in book}
    if not keys or len(keys) != len(book) or any(not all(key) for key in keys):
        raise ValueError("Empty, blank or duplicate paper identity")
    for p in book:
        if p.frozen_at.utcoffset() is None or p.frozen_at > now:
            raise ValueError("Invalid paper freeze")
        if p.closed_at is not None and (
            p.closed_at.utcoffset() is None or not p.frozen_at <= p.closed_at <= now
        ):
            raise ValueError("Invalid paper exit")
        if p.score is not None and p.score.as_of > (p.closed_at or now):
            raise ValueError("Future paper score")
    return keys


def starting_book(path: Path, now: datetime) -> list[PaperPosition]:
    """The ordinary store permits creation. The scheduled writer must never bootstrap."""
    if path.is_symlink() or not path.is_file():
        raise ValueError("Existing regular paper book required")
    entries = json.loads(path.read_bytes(), object_pairs_hook=_unique_fields)
    if not isinstance(entries, list):
        raise ValueError("Paper book must be an array")
    book = [PaperPosition.model_validate(entry) for entry in entries]
    identities(book, now)
    return book


def _warmup_bars(p: PaperPosition, requested_sessions: int) -> int:
    """Input sessions through the last signal before forward scoring, inclusive.

    Resolve defaults exactly as evaluate_forward does. Stateful strategies
    need the entire requested prefix AND any finite rolling dependencies.
    Never guess a burn-in for exponential smoothing or carried positions.
    """
    params = build_strategy_from_dict(p.strategy_name, p.parameters).parameters

    def window(key: str) -> int:
        value = params[key]
        if type(value) is not int or value < 0:
            raise ValueError(f"Invalid paper strategy window: {key}")
        return value

    match p.strategy_name:
        case "sma" | "triple_ma_alignment":
            return window("slow")
        case (
            "aroon"
            | "bollinger_bands"
            | "cci"
            | "chaikin_money_flow"
            | "fifty_two_week_high"
            | "mean_reversion"
            | "vwap_reversion"
            | "williams_r"
        ):
            return window("window")
        case "chande_momentum" | "rsi_mean_reversion" | "narrow_range_breakout":
            return window("window") + 1  # differences or shifted window
        case "overnight_gap":
            return 2
        case "ultimate_oscillator":
            return _LONG + 1  # true range uses the previous close
        case "momentum":
            return window("skip") + window("lookback") + 1
        case "residual_momentum":
            return window("skip") + window("lookback") + window("mean_window")
        case "stochastic_oscillator":
            return window("k_window") + window("d_window") - 1
        case "coppock_curve":
            return max(window("roc_short"), window("roc_long")) + window("wma_window")
        case "dual_momentum":
            return max(window("lookback") + 1, window("trend_window"))
        case "trend_filtered_mean_reversion":
            return max(window("z_window"), window("trend_window"))
        case "vol_managed_momentum":
            return max(window("lookback"), window("vol_window")) + 1
        case "vol_targeted_sma":
            return max(window("slow"), window("vol_window") + 1)
        case "atr_channel_breakout":
            return max(requested_sessions, window("ma_window"))
        case "donchian_atr_trail":
            return max(requested_sessions, window("entry_window") + 1, window("atr_window") + 1)
        case "donchian_breakout":
            return max(requested_sessions, window("lookback") + 1)
        case "keltner_channel":
            return max(requested_sessions, window("atr_window") + 1)
        case "regime_filtered_trend":
            return max(requested_sessions, window("slow"))
        case "squeeze_breakout":
            return max(requested_sessions, window("window") + 1)
        case "adx" | "connors_rsi" | "macd_crossover" | "trix" | "true_strength_index":
            return max(requested_sessions, 2)
        case _:
            raise ValueError(f"No paper warmup contract for {p.strategy_name}")


def initialization_start(p: PaperPosition, requested_start: datetime) -> datetime:
    """Earliest required label, independent of what the vendor returned.

    The engine shifts exposure one bar. The first forward return and its
    turnover need the signal on the last session label <= the freeze instant.
    Later listings can supply a full finite window. A missing prefix alone
    cannot establish a later inception for a stateful strategy.
    """
    start = requested_start.astimezone(NY).date()
    if _midnight(start) < requested_start:
        start += timedelta(days=1)
    eligible = _labels(start, p.frozen_at.astimezone(NY).date())
    n = _warmup_bars(p, len(eligible))
    if not 0 < n <= len(eligible):
        raise ValueError(f"{p.symbol}: requested history cannot initialize {p.strategy_name}")
    return eligible[-n]


_INPUT_LABELS = MappingProxyType(
    {
        "adapter_io": "adapter I/O or wrapped provider failure",
        "validation": "adapter parsing or dataset validation",
        "source_session": "wrong source or request session",
        "final_session": "wrong final session label",
        "daily_bar": "invalid daily label or volume",
        "anchor": "missing history anchor",
        "history": "missing or unexpected session in history including anchor",
        "unknown": "unclassified input failure",
    }
)


def _input_code(value: object) -> str:
    # Never invoke equality, hashing, truth testing or formatting on an unknown object.
    return value if type(value) is str and value in _INPUT_LABELS else "unknown"


class HistoryDetail(NamedTuple):
    """Normalized NY dates only. The adapter may already have reordered rows."""

    missing: int
    missing_dates: tuple[date, ...]
    unexpected: int
    unexpected_dates: tuple[date, ...]
    duplicates: int
    decrease: bool


def _history_detail(observed: list[datetime], expected: list[datetime]) -> HistoryDetail:
    days = [t.astimezone(NY).date() for t in observed]
    actual = set(days)
    required = {t.astimezone(NY).date() for t in expected}
    missing, unexpected = required - actual, actual - required
    return HistoryDetail(
        len(missing),
        tuple(sorted(missing)[:2]),
        len(unexpected),
        tuple(sorted(unexpected)[:2]),
        len(days) - len(actual),
        any(b < a for a, b in pairwise(days)),
    )


def _failure_label(value: object) -> str:
    if type(value) is not HistoryDetail:
        return _INPUT_LABELS[_input_code(value)]
    generic = _INPUT_LABELS["history"]
    fields: tuple[object, ...] = value
    if len(fields) != len(HistoryDetail._fields) or type(fields[-1]) is not bool:
        return generic
    for count in (value.missing, value.unexpected, value.duplicates):
        if type(count) is not int or not 0 <= count <= date.max.toordinal():
            return generic
    for count, sample in (
        (value.missing, value.missing_dates),
        (value.unexpected, value.unexpected_dates),
    ):
        if type(sample) is not tuple or len(sample) != min(count, 2):
            return generic
        if any(type(day) is not date for day in sample) or tuple(sorted(set(sample))) != sample:
            return generic
    if set(value.missing_dates).intersection(value.unexpected_dates):
        return generic
    return (
        f"{generic}, normalized NY dates: "
        f"missing={value.missing}[{','.join(d.isoformat() for d in value.missing_dates)}] "
        f"unexpected={value.unexpected}[{','.join(d.isoformat() for d in value.unexpected_dates)}] "
        f"duplicate_surplus={value.duplicates} adjacent_decrease={str(value.decrease).lower()}"
    )


class PaperCoverageError(ValueError):
    """Carry a bounded code independently of exception text or arguments."""

    def __init__(self, *args: object) -> None:
        self.history: HistoryDetail | None = None
        self._code = _input_code(args[0] if len(args) == 1 else None)
        super().__init__(_INPUT_LABELS[self._code])

    @staticmethod
    def category(exc: "PaperCoverageError") -> str:
        if type(exc) is not PaperCoverageError:
            return "unknown"
        return _input_code(getattr(exc, "_code", None))

    @staticmethod
    def failure(exc: "PaperCoverageError") -> str | HistoryDetail:
        code = PaperCoverageError.category(exc)
        if code == "history":
            detail = getattr(exc, "history", None)
            if type(detail) is HistoryDetail:
                return detail
        return code


def require_bars(data: ResearchDataset, label: datetime, prior: datetime | None = None) -> datetime:
    """Validate the whole returned grid and report its first verified label."""
    frame = data.frame
    times = frame.index.tz_convert(NY)
    if data.source != "alpaca" or session(data.end) != label:
        raise PaperCoverageError("source_session")
    if times[-1] != label:
        raise PaperCoverageError("final_session")
    if not times.equals(times.normalize()) or ("volume" in frame and (frame["volume"] <= 0).any()):
        raise PaperCoverageError("daily_bar")
    # Strategies run on the whole actual frame, including pre-freeze warmup.
    # A Friday anchor cannot disappear by truncating the start to Monday.
    first, last = times[0].date(), label.astimezone(NY).date()
    boundary = (prior or label).astimezone(NY).date()
    anchor = boundary - timedelta(days=1)
    while not _trading_day(anchor):
        anchor -= timedelta(days=1)
    if boundary > last or first > anchor:
        raise PaperCoverageError("anchor")
    observed, expected = list(times), _labels(first, last)
    if observed != expected:
        error = PaperCoverageError("history")
        # Optional diagnostics must never replace the original rejection.
        with suppress(Exception):
            error.history = _history_detail(observed, expected)
        raise error
    return _midnight(first)


def require_book(
    book: list[PaperPosition],
    label: datetime,
    now: datetime,
    *,
    requested_start: datetime,
    first_bars: dict[str, datetime] | None,
    input_failures: Mapping[str, str | HistoryDetail] | None = None,
) -> None:
    """Publication and repeat detection require the same complete, post-close evidence."""
    identities(book, now)
    current = [p for p in book if p.status == "open" or (p.closed_at and p.closed_at >= label)]
    if not current:
        raise ValueError("No current research rows to publish")
    batch_end = None
    for p in current:
        score = p.score
        if score is None or score.as_of != label or score.evidence is None:
            if score is None:
                reason = "paper score absent"
            elif score.as_of != label:
                reason = "paper score not current"
            else:
                reason = "current paper score lacks source evidence"
            detail = ""
            if input_failures is not None and p.symbol in input_failures:
                failure = _failure_label(input_failures[p.symbol])
                detail = f" (first input failure for symbol: {failure})"
            raise ValueError(f"{p.symbol}: {reason}{detail}")
        evidence = score.evidence
        checked = evidence.quality_report.checked_at
        if (
            evidence.source != "alpaca"
            or evidence.start != requested_start
            or evidence.quality_report.symbol != p.symbol.strip().upper()
            or session(evidence.end) != label
            or not p.frozen_at <= evidence.end <= checked <= now
            or (p.closed_at is not None and p.closed_at != evidence.end)
            or (batch_end is not None and evidence.end != batch_end)
        ):
            raise ValueError(f"{p.symbol}: inconsistent or pre-close paper evidence")
        batch_end = evidence.end
        # Use the actual frozen rows, including promotions and same-day exits.
        # A read-only repeat has no fresh frames and never writes a publication.
        required = initialization_start(p, requested_start)
        if first_bars is not None and (
            p.symbol not in first_bars or first_bars[p.symbol] > required
        ):
            raise ValueError(f"{p.symbol}: incomplete {p.strategy_name} warmup from {required}")
        # Same strict post-freeze boundary as evaluate_forward. A new graduate has zero bars.
        first = p.frozen_at.astimezone(NY).date() + timedelta(days=1)
        expected = _labels(first, label.astimezone(NY).date())
        if (
            score.forward_bars != len(expected)
            or [v.timestamp for v in score.forward_equity] != expected
        ):
            raise ValueError(f"{p.symbol}: incomplete forward session history")
