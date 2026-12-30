"""Exercise the paper command with an injected clock and isolated I/O boundaries."""

from contextlib import ExitStack
from datetime import datetime
from unittest.mock import patch

import pytest
from scripts import paper


@pytest.mark.parametrize(
    ("instant", "allowed"),
    [
        ("2026-12-10T15:44:31.847809Z", False),
        ("2026-12-10T21:14:59.999999Z", False),
        ("2026-12-10T21:15:00Z", True),
        ("2026-06-10T20:14:59.999999Z", False),
        ("2026-06-10T20:15:00Z", True),
        ("2026-11-27T19:00:00Z", False),  # Early-close afternoon.
        ("2026-12-11T01:30:00Z", True),  # Scheduled winter launch.
        ("2026-06-11T01:30:00Z", True),  # Scheduled summer launch.
        ("2026-12-11T05:00:00Z", False),  # Delayed into the next local morning.
        ("2026-12-31T04:59:00Z", True),  # Delayed within the intended evening.
        ("2026-12-30T08:17:00Z", False),  # Actual delayed launch, before the local open.
        ("2026-12-25T22:00:00Z", False),
        ("2026-12-26T22:00:00Z", False),
        ("2026-07-03T22:00:00Z", False),  # Observed holiday.
        ("2027-03-26T21:00:00Z", False),  # Good Friday.
        ("2027-12-31T22:00:00Z", True),  # Saturday New Year.
        ("naive", False),
        ("clock failure", False),
    ],
)
def test_paper_launch(instant: str, allowed: bool, capsys: pytest.CaptureFixture[str]) -> None:
    with ExitStack() as stack:
        clock = stack.enter_context(patch.object(paper, "datetime"))
        names = (
            "PartitionedExperimentStore",
            "JsonFilePaperPortfolio",
            "get_settings",
            "build_data_adapter",
            "current_git_revision",
            "fetch_research_dataset",
            "manage_portfolio",
        )
        calls = {name: stack.enter_context(patch.object(paper, name)) for name in names}
        stack.enter_context(patch.object(paper, "starting_book", return_value=[]))
        stack.enter_context(patch.object(paper, "identities", return_value=set()))
        calls["manage_portfolio"].return_value = []
        calls["build_data_adapter"].return_value.source = "alpaca"
        stack.enter_context(patch.object(paper, "require_book"))
        if instant == "clock failure":
            clock.now.side_effect = OSError("synthetic clock unavailable")
            with pytest.raises(OSError, match="synthetic clock unavailable"):
                paper.main()
        elif instant == "naive":
            clock.now.return_value = datetime(2026, 12, 10, 22)
            with pytest.raises(ValueError, match="aware"):
                paper.main()
        else:
            clock.now.return_value = datetime.fromisoformat(instant)
            paper.main()
        if allowed:
            calls["build_data_adapter"].assert_called_once()
            calls["manage_portfolio"].assert_called_once()
            calls["JsonFilePaperPortfolio"].return_value.save.assert_called_once_with([])
        else:
            for call in calls.values():
                call.assert_not_called()
            calls["JsonFilePaperPortfolio"].return_value.save.assert_not_called()
            if instant not in {"naive", "clock failure"}:
                assert "16:15" in capsys.readouterr().out
