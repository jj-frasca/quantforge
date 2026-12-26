"""Exercise the paper command with an injected clock and isolated I/O boundaries."""

from collections.abc import Callable
from contextlib import ExitStack
from datetime import UTC, datetime, time, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts import paper

from app.data.sources.alpaca import AlpacaDataAdapter
from app.research.dataset import ResearchDataset
from app.research.lab.paper_session import completed_session_cutoff

NEW_YORK = ZoneInfo("America/New_York")


@pytest.mark.parametrize(
    ("instant", "end"),
    [
        ("2026-12-11T01:30:00Z", "2026-12-11T01:30:00Z"),  # On-time winter launch.
        ("2026-06-11T01:30:00Z", "2026-06-11T01:30:00Z"),  # On-time summer launch.
        ("2026-12-10T21:15:00Z", "2026-12-10T21:15:00Z"),
        ("2026-06-10T20:15:00Z", "2026-06-10T20:15:00Z"),
        ("2026-12-10T21:14:59.999999Z", "2026-12-10T05:00:00Z"),
        ("2026-06-10T20:14:59.999999Z", "2026-06-10T04:00:00Z"),
        ("2026-12-10T15:44:31.847809Z", "2026-12-10T05:00:00Z"),  # Delayed into the session.
        ("2026-12-11T05:00:00Z", "2026-12-11T05:00:00Z"),  # Delayed to New York midnight.
        ("2026-12-12T15:53:05Z", "2026-12-12T05:00:00Z"),  # Saturday keeps Friday's bar.
        ("2026-11-27T19:00:00Z", "2026-11-27T05:00:00Z"),  # Early-close afternoon.
        ("2026-03-08T15:00:00Z", "2026-03-08T05:00:00Z"),  # Clocks change after midnight.
    ],
)
def test_cutoff_excludes_the_unfinished_session(instant: str, end: str) -> None:
    assert completed_session_cutoff(datetime.fromisoformat(instant)) == (
        datetime.fromisoformat(end)
    )


def test_cutoff_requires_an_aware_clock() -> None:
    with pytest.raises(ValueError, match="aware"):
        completed_session_cutoff(datetime(2026, 12, 10, 22))


@given(st.datetimes(datetime(2015, 1, 1), datetime(2035, 1, 1), timezones=st.just(UTC)))
def test_cutoff_never_admits_the_current_bar_before_the_buffer(now: datetime) -> None:
    cutoff = completed_session_cutoff(now)
    local = now.astimezone(NEW_YORK)
    current_bar = datetime.combine(local.date(), time(), tzinfo=NEW_YORK)
    previous_bar = datetime.combine(local.date() - timedelta(days=1), time(), tzinfo=NEW_YORK)

    assert cutoff <= now
    assert previous_bar < cutoff
    assert (current_bar < cutoff) == (local.time() >= time(16, 15))


@pytest.mark.parametrize(
    ("instant", "last_bar"),
    [
        ("2026-12-11T01:30:00Z", "2026-12-10T05:00:00Z"),
        ("2026-12-11T09:32:49Z", "2026-12-10T05:00:00Z"),
        ("2026-12-11T16:54:04Z", "2026-12-10T05:00:00Z"),
    ],
)
def test_late_launch_scores_the_same_bars_as_an_on_time_launch(instant: str, last_bar: str) -> None:
    """Drive main() through the real Alpaca adapter with a partial bar on offer."""
    days = [datetime(2026, 12, day, 5, tzinfo=UTC) for day in (8, 9, 10, 11)]
    now = datetime.fromisoformat(instant)
    vendor = [
        {"t": day.isoformat(), "o": 10, "h": 12, "l": 9, "c": 11, "v": 100}
        for day in days
        if day <= now
    ]
    adapter = AlpacaDataAdapter("key", "secret", fetcher=lambda *_: vendor)
    seen: list[ResearchDataset] = []

    def manage(
        _positions: object,
        _graduates: object,
        provider: Callable[[str], ResearchDataset],
        **kwargs: object,
    ) -> list[object]:
        assert kwargs["now"] == now
        seen.append(provider("AAA"))
        return []

    with ExitStack() as stack:
        clock = stack.enter_context(patch.object(paper, "datetime", wraps=datetime))
        clock.now.return_value = now
        stack.enter_context(patch.object(paper, "PartitionedExperimentStore"))
        portfolio = stack.enter_context(patch.object(paper, "JsonFilePaperPortfolio"))
        stack.enter_context(patch.object(paper, "get_settings"))
        stack.enter_context(patch.object(paper, "build_data_adapter", return_value=adapter))
        stack.enter_context(patch.object(paper, "current_git_revision", return_value="a" * 40))
        stack.enter_context(
            patch.object(paper, "RECENT_HISTORY_START", datetime(2026, 12, 8, tzinfo=UTC))
        )
        stack.enter_context(patch.object(paper, "manage_portfolio", side_effect=manage))
        paper.main()

    assert seen[0].frame.index[-1] == datetime.fromisoformat(last_bar)
    portfolio.return_value.save.assert_called_once_with([])


@pytest.mark.parametrize("failure", ["naive", "clock failure"])
def test_unusable_clock_stops_before_any_portfolio_or_provider_work(failure: str) -> None:
    with ExitStack() as stack:
        clock = stack.enter_context(patch.object(paper, "datetime"))
        calls = [
            stack.enter_context(patch.object(paper, name))
            for name in (
                "PartitionedExperimentStore",
                "JsonFilePaperPortfolio",
                "get_settings",
                "build_data_adapter",
                "current_git_revision",
                "fetch_research_dataset",
                "manage_portfolio",
            )
        ]
        if failure == "naive":
            clock.now.return_value = datetime(2026, 12, 10, 22)
            with pytest.raises(ValueError, match="aware"):
                paper.main()
        else:
            clock.now.side_effect = OSError("synthetic clock unavailable")
            with pytest.raises(OSError, match="synthetic clock unavailable"):
                paper.main()
        for call in calls:
            call.assert_not_called()
