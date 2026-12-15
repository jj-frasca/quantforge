"""Label what one paper-scoring pass did to each active row of the book (ADR-464)."""

from datetime import UTC, date, datetime, time, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict

from app.research.lab.paper import ForwardScore, PaperPosition

NEW_YORK = ZoneInfo("America/New_York")
CLOSE_BUFFER = time(16, 15)

RowKind = Literal["added", "later_session", "revised", "evidence_only", "carried_forward"]
_LIFECYCLE_FIELDS = {"score", "status", "closed_at", "exit_reasons"}


class ObservedRow(BaseModel):
    model_config = ConfigDict(frozen=True)

    symbol: str
    strategy_name: str
    kind: RowKind
    session_before: date | None
    session_after: date | None
    forward_bars_before: int
    forward_bars_after: int
    reached_session: bool
    source_changed: bool
    exited: bool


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
        return "carried_forward"
    if after is None:
        raise ValueError("row lost its score")
    if before is None or after.as_of > before.as_of:
        return "later_session"
    if after.as_of < before.as_of:
        raise ValueError("row moved to an earlier session")
    if after.model_dump(exclude={"evidence"}) != before.model_dump(exclude={"evidence"}):
        return "revised"
    return "evidence_only"


def _source(score: ForwardScore | None) -> str | None:
    return score.evidence.source if score is not None and score.evidence is not None else None


def compare_books(
    before: list[PaperPosition], after: list[PaperPosition], session: date
) -> list[ObservedRow]:
    """One row per position that was open before the pass or promoted by it."""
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
        reached = _session(current.score) == session
        rows.append(
            ObservedRow(
                symbol=current.symbol,
                strategy_name=current.strategy_name,
                kind=kind,
                session_before=_session(prior_score),
                session_after=_session(current.score),
                forward_bars_before=prior_score.forward_bars if prior_score is not None else 0,
                forward_bars_after=current.score.forward_bars if current.score is not None else 0,
                reached_session=reached and kind != "carried_forward",
                source_changed=prior_score is not None
                and _source(prior_score) != _source(current.score),
                exited=current.status == "closed",
            )
        )
    return rows


def is_complete(rows: list[ObservedRow]) -> bool:
    """Every active row reached the session without losing forward history it had before."""
    return bool(rows) and all(
        row.reached_session and row.forward_bars_after >= row.forward_bars_before for row in rows
    )
