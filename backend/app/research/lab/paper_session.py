"""The finished session that the paper book and its orders must share (ADR-463)."""

from collections.abc import Callable
from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo

from app.research.dataset import ResearchDataset
from app.research.lab.paper import PaperPosition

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


def scored_session_only(
    positions: list[PaperPosition], provider: Callable[[str], ResearchDataset]
) -> Callable[[str], ResearchDataset]:
    """`provider`, refusing any dataset that does not end on the session the book was scored on."""
    sessions = {(p.symbol, p.score.as_of if p.score is not None else None) for p in positions}

    def checked(symbol: str) -> ResearchDataset:
        dataset = provider(symbol)
        if dataset.frame.empty:
            return dataset
        last = dataset.frame.index[-1].to_pydatetime()
        for name, scored in sessions:
            if name == symbol and scored != last:
                known = "not scored" if scored is None else f"scored on {scored.date()}"
                raise ValueError(f"{symbol} is {known}, but its prices end on {last.date()}")
        return dataset

    return checked
