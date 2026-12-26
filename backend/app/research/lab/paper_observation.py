"""Label what one paper-scoring pass did to each active row of the book (ADR-464)."""

from collections.abc import Mapping
from datetime import UTC, date, datetime, time, timedelta
from math import isclose
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict

from app.research.lab.paper import ForwardScore, PaperPosition

NEW_YORK = ZoneInfo("America/New_York")
CLOSE_BUFFER = time(16, 15)

RowKind = Literal["added", "later_session", "revised", "evidence_only", "unchanged"]
Measurement = Literal["measured", "not_yet_measurable", "not_shown"]
History = Literal["preserved", "lost", "unverified", "none"]
_LIFECYCLE_FIELDS = {"score", "status", "closed_at", "exit_reasons"}


class ObservedRow(BaseModel):
    """What one pass showed about one row. Source reach, measurement and history are separate
    claims: none of them implies another."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    strategy_name: str
    kind: RowKind
    exited: bool
    source_changed: bool
    session_before: date | None
    session_after: date | None
    forward_bars_before: int
    forward_bars_after: int
    source_reached: bool
    measurement: Measurement
    history: History
    missing_sessions: list[date]
    inserted_sessions: list[date]
    revised_sessions: int
    weekdays_without_bars: list[date]


def session_window(session: date, now: datetime) -> datetime:
    """Exclusive end of the bars an observation of `session` launched at `now` may use.

    Daily bars are stamped at New York midnight, so no later session can enter. This checks neither
    exchange holidays nor whether the vendor has finalized the bar.
    """
    if now.utcoffset() is None:
        raise ValueError("observation requires an aware clock")
    if session.weekday() >= 5:
        raise ValueError(f"{session} is a weekend")
    if now < datetime.combine(session, CLOSE_BUFFER, NEW_YORK):
        raise ValueError(f"session {session} is not complete")
    next_midnight = datetime.combine(session + timedelta(days=1), time(), NEW_YORK)
    return min(now, next_midnight).astimezone(UTC)


def _by_key(book: list[PaperPosition]) -> dict[tuple[str, str], PaperPosition]:
    rows = {(p.symbol, p.strategy_name): p for p in book}
    if len(rows) != len(book):
        raise ValueError("book has duplicate rows")
    return rows


def _session(score: ForwardScore | None) -> date | None:
    return score.as_of.astimezone(NEW_YORK).date() if score is not None else None


def _score_kind(before: ForwardScore | None, after: ForwardScore | None) -> RowKind:
    if after == before:
        return "unchanged"
    if after is None:
        raise ValueError("row lost its score")
    if before is None or after.as_of > before.as_of:
        return "later_session"
    if after.as_of < before.as_of:
        raise ValueError("row moved to an earlier session")
    if after.model_dump(exclude={"evidence", "bars_sha256"}) != before.model_dump(
        exclude={"evidence", "bars_sha256"}
    ):
        return "revised"
    return "evidence_only"


def _source(score: ForwardScore | None) -> str | None:
    return score.evidence.source if score is not None and score.evidence is not None else None


def _curve(score: ForwardScore | None) -> dict[date, tuple[float, float]]:
    points = score.forward_equity if score is not None else []
    curve = {
        p.timestamp.astimezone(NEW_YORK).date(): (p.strategy_equity, p.buy_and_hold_equity)
        for p in points
    }
    if len(curve) != len(points):
        raise ValueError("score has two bars for one session")
    return curve


def _measurement(position: PaperPosition, kind: RowKind, session: date) -> Measurement:
    if kind != "unchanged" and session in _curve(position.score):
        return "measured"
    # Production counts a bar as forward only if its stamp is strictly after the freeze.
    if datetime.combine(session, time(), NEW_YORK) <= position.frozen_at:
        return "not_yet_measurable"
    return "not_shown"


def _history(before: ForwardScore | None, missing: list[date]) -> History:
    if before is None or before.forward_bars == 0:
        return "none"
    if not before.forward_equity:
        return "unverified"
    return "lost" if missing else "preserved"


def _weekdays_without_bars(sessions: set[date], last: date) -> list[date]:
    if not sessions:
        return []
    first = min(sessions)
    days = (first + timedelta(days=n) for n in range((last - first).days + 1))
    return [day for day in days if day.weekday() < 5 and day not in sessions]


def compare_books(
    before: list[PaperPosition],
    after: list[PaperPosition],
    session: date,
    source_sessions: Mapping[str, date],
) -> list[ObservedRow]:
    """One row per position that was open before the pass or promoted by it.

    `source_sessions` is the last session each successfully fetched symbol's input contained.
    """
    old, new = _by_key(before), _by_key(after)
    if old.keys() - new.keys():
        raise ValueError("rows were removed from the book")
    rows: list[ObservedRow] = []
    for key, current in new.items():
        prior = old.get(key)
        if prior is not None:
            if prior.status == "closed":
                if current != prior:
                    raise ValueError(f"closed row changed: {key}")
                continue
            if current.model_dump(exclude=_LIFECYCLE_FIELDS) != prior.model_dump(
                exclude=_LIFECYCLE_FIELDS
            ):
                raise ValueError(f"frozen rule changed: {key}")
        prior_score = prior.score if prior is not None else None
        kind = "added" if prior is None else _score_kind(prior_score, current.score)
        known, scored = _curve(prior_score), _curve(current.score)
        missing = sorted(known.keys() - scored.keys())
        rows.append(
            ObservedRow(
                symbol=current.symbol,
                strategy_name=current.strategy_name,
                kind=kind,
                exited=current.status == "closed",
                source_changed=prior_score is not None
                and _source(prior_score) != _source(current.score),
                session_before=_session(prior_score),
                session_after=_session(current.score),
                forward_bars_before=prior_score.forward_bars if prior_score is not None else 0,
                forward_bars_after=current.score.forward_bars if current.score is not None else 0,
                source_reached=source_sessions.get(current.symbol) == session,
                measurement=_measurement(current, kind, session),
                history=_history(prior_score, missing),
                missing_sessions=missing,
                inserted_sessions=sorted(
                    day for day in scored.keys() - known.keys() if known and day < max(known)
                ),
                revised_sessions=sum(
                    not all(
                        isclose(a, b, rel_tol=1e-9)
                        for a, b in zip(known[day], scored[day], strict=True)
                    )
                    for day in known.keys() & scored.keys()
                ),
                weekdays_without_bars=_weekdays_without_bars(set(scored), session),
            )
        )
    return rows


def accrual_shown(rows: list[ObservedRow]) -> bool:
    """Every active row measured the session from a source that reached it, and its dated history
    neither lost nor gained a session. Says nothing about which new sessions should exist or
    whether bars are final."""
    return bool(rows) and all(
        row.source_reached
        and row.measurement == "measured"
        and row.history in ("preserved", "none")
        and not row.inserted_sessions
        for row in rows
    )
