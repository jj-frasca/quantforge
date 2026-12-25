"""The finished session that the paper book and its orders must share (ADR-463)."""

from collections.abc import Callable
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.research.dataset import ResearchDataset
from app.research.lab.calendar_batch import closed_on, holidays
from app.research.lab.paper import PaperPosition, bars_sha256

NEW_YORK = ZoneInfo("America/New_York")
CLOSE_BUFFER = time(16, 15)


def completed_session_cutoff(now: datetime) -> datetime:
    """Exclusive end of the bars a launch at `now` may use.

    Daily bars are stamped at New York midnight, so ending there drops today's unfinished bar.
    This does not prove that the provider has finalized the earlier bars.
    """
    if now.utcoffset() is None:
        raise ValueError("a paper run requires an aware clock")
    local = now.astimezone(NEW_YORK)
    if local.time() >= CLOSE_BUFFER:
        return now
    return datetime.combine(local.date(), time(), tzinfo=NEW_YORK).astimezone(UTC)


def expected_session(now: datetime) -> date:
    """The last planned New York session that had finished by `now`.

    An unplanned closure has no bar, so orders stop until the next session is scored.
    """
    last = (completed_session_cutoff(now) - timedelta(microseconds=1)).astimezone(NEW_YORK).date()
    closed = {closed_on(day) for year in (last.year, last.year + 1) for day in holidays(year)}
    while last.weekday() >= 5 or last in closed:
        last -= timedelta(days=1)
    return last


def _digest(position: PaperPosition) -> str | None:
    return position.score.bars_sha256 if position.score is not None else None


def scored_bars_only(
    positions: list[PaperPosition], provider: Callable[[str], ResearchDataset], now: datetime
) -> Callable[[str], ResearchDataset]:
    """`provider`, refusing any bars other than those the current book was scored on.

    Every position must be scored on the last finished session. The bars must then match the
    score's digest, so a changed price cannot turn into an order.
    """
    expected = expected_session(now)
    for position in positions:
        score = position.score
        known = "never" if score is None else str(score.as_of.astimezone(NEW_YORK).date())
        if known != str(expected):
            raise ValueError(f"{position.symbol} was last scored on {known}, not {expected}")

    def checked(symbol: str) -> ResearchDataset:
        dataset = provider(symbol)
        found = bars_sha256(dataset.frame)
        for position in positions:
            if position.symbol == symbol and _digest(position) != found:
                raise ValueError(f"{symbol}: these are not the bars the book was scored on")
        return dataset

    return checked
