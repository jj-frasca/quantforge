"""The idea ledger shows every registered idea, and matches the saved results."""

from typing import Any

import pytest
from scripts import idea_ledger as script

from app.research.lab.idea_ledger import Batch, ledger, lines, render


def _batch(**kwargs: Any) -> Batch:
    results = [
        {"name": "a_1", "family": "a", "p": 0.2},
        {"name": "a_2", "family": "a", "p": 0.001},
        {"name": "b", "family": "b", "p": 0.009},
        {"name": "c", "family": "c", "p": 0.5},
    ]
    values: dict[str, Any] = {
        "title": "T",
        "protocol": "p.md",
        "reasons": {"a": "Why a.", "b": "Why b.", "c": "Why c."},
        "screen": {
            "results": results,
            "survivors": ["a_2"],
            "deflated_ratio": {"a_2": 0.1},
            "overfitting_probability": 0.1,
            "years": 68.5,
            "required_years": {"a_2": 20.0},
        },
        "confirm": {"leads": [], "adjusted_p": {"a_2": 0.15}},
    }
    return Batch(**(values | kwargs))


def test_each_idea_has_one_line_with_its_best_setting() -> None:
    first, second, third = lines(_batch())
    assert (first.idea, first.settings, first.screen_p) == ("a", 2, 0.001)
    assert (first.outcome, first.confirm_p) == ("Failed on later data", 0.15)
    assert (second.idea, second.outcome) == ("b", "Met the limit, no place left")
    assert (third.idea, third.outcome) == ("c", "Rejected")


def test_leads_and_waiting_ideas_are_marked() -> None:
    lead = _batch(confirm={"leads": ["a_2"], "adjusted_p": {"a_2": 0.01}})
    assert lines(lead)[0].outcome == "**Lead**"
    assert lines(_batch(confirm=None))[0].outcome == "Waiting for its one test on later data"
    assert "| 3 | 4 | 2 | not tested yet |" in render([_batch(confirm=None)])
    hopeless = _batch(confirm=None, screen={**_batch().screen, "deflated_ratio": {"a_2": -0.1}})
    assert lines(hopeless)[0].outcome.startswith("Passed the screen, but not")
    assert "| 3 | 4 | 2 | 0 |" in render([hopeless])
    skipped = _batch(confirm={"leads": [], "adjusted_p": {}})
    assert lines(skipped)[0].outcome.startswith("Passed the screen, but not")
    nobody = _batch(confirm=None, screen={**_batch().screen, "survivors": []})
    assert "| 3 | 4 | 2 | 0 |" in render([nobody])


def test_a_supported_idea_is_not_called_a_lead() -> None:
    once = _batch(confirm=None, screen={**_batch().screen, "survivors": [], "supported": ["a_2"]})
    assert [line.outcome for line in lines(once)] == [
        "**Supported**, not yet a lead",
        "Rejected, though its p-value met the limit",
        "Rejected",
    ]
    assert "| 3 | 4 | 2 | 0 |" in render([once])


def test_an_idea_whose_one_test_counted_all_ideas_can_lead() -> None:
    screen = {**_batch().screen, "survivors": [], "supported": ["a_2"], "leads": ["a_2"]}
    once = _batch(confirm=None, screen=screen)
    assert lines(once)[0].outcome == "**Lead**, still to be repeated on new data"
    assert "| 3 | 4 | 2 | 1 |" in render([once])


def test_a_saved_lead_is_counted(monkeypatch: pytest.MonkeyPatch) -> None:
    # Reproduce the raw receipt before the separate source review. The
    # published ledger with that review applied is checked below.
    monkeypatch.setattr(script, "DISPUTES", {})
    ledger = script.build().splitlines()
    (split_offs,) = [line for line in ledger if line.startswith("| split offs |")]
    (batch,) = [line for line in ledger if "ADR-581" in line]
    assert "**Lead**" in split_offs
    assert batch.endswith("| 1 | 1 | 1 | 1 |")


def test_a_supported_idea_that_failed_its_follow_up_says_so() -> None:
    screen = {**_batch().screen, "survivors": [], "supported": ["a_2"], "overturned": ["a_2"]}
    line = lines(_batch(confirm=None, screen=screen))[0]
    assert line.outcome == "Supported once, then failed a stricter test"


def test_a_supported_idea_that_passed_its_follow_up_says_so() -> None:
    screen = {**_batch().screen, "survivors": [], "supported": ["a_2"], "held_up": ["a_2"]}
    line = lines(_batch(confirm=None, screen=screen))[0]
    assert line.outcome == "**Supported twice**, not yet a lead"


def test_a_saved_follow_up_decides_the_line() -> None:
    ledger = script.build().splitlines()
    (overturned,) = [line for line in ledger if line.startswith("| partners year |")]
    (held_up,) = [line for line in ledger if line.startswith("| bonds in trend |")]
    (again,) = [line for line in ledger if line.startswith("| month end abroad |")]
    assert "Supported once, then failed a stricter test" in overturned
    assert "**Supported twice**, not yet a lead" in held_up
    assert "**Supported twice**, not yet a lead" in again


def test_a_missing_idea_is_refused() -> None:
    with pytest.raises(ValueError, match="differ"):
        lines(_batch(reasons={"a": "", "b": ""}))


def test_the_published_ledger_matches_the_saved_results() -> None:
    assert (script.DOCS / "findings" / "IDEA-LEDGER.md").read_text() == script.build()


def test_quarantine_counts_the_attempt_without_loading_its_receipt(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from pathlib import Path

    read = Path.read_text

    def checked(path: Path, *args: Any, **kwargs: Any) -> str:
        assert "FINDING-446" not in path.parts
        return read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", checked)
    ledger = script.build()
    assert ledger.count("| rate sensitivity |") == 1
    assert "| 1 | withheld | withheld | Quarantined |" in ledger
    assert "230 ideas in 270 settings" in ledger
    assert "one executed trial" in ledger


def test_an_idea_with_two_comparisons_shows_the_weaker_one() -> None:
    assert "| fed day |" in script.build()
    (line,) = [row for row in script.build().splitlines() if row.startswith("| fed day |")]
    assert "| 0.3396 |" in line


def test_split_off_attempt_stays_counted_but_the_ratio_error_is_visible() -> None:
    ledger = script.build().splitlines()
    (summary,) = [row for row in ledger if "../adr/ADR-581-" in row]
    (detail,) = [row for row in ledger if row.startswith("| split offs |")]
    assert summary.endswith("| 1 | 1 | disputed | disputed |")
    assert "| 1 | withheld |  |" in detail
    assert "FINDING-581-split-offs.md" in detail
    assert "Cummins" in detail
    assert "**Lead**" not in detail


def test_the_dashboard_gets_one_verdict_for_each_outcome() -> None:
    def verdict(**kwargs: Any) -> str:
        return ledger([_batch(**kwargs)]).batches[0].ideas[0].verdict

    once = {**_batch().screen, "survivors": []}
    assert verdict() == "rejected"
    assert verdict(confirm=None) == "waiting"
    assert verdict(confirm={"leads": ["a_2"], "adjusted_p": {"a_2": 0.01}}) == "lead"
    assert verdict(confirm=None, screen={**once, "supported": ["a_2"]}) == "supported"
    held_up = {**once, "supported": ["a_2"], "held_up": ["a_2"]}
    assert verdict(confirm=None, screen=held_up) == "supported"
    overturned = {**once, "supported": ["a_2"], "overturned": ["a_2"]}
    assert verdict(confirm=None, screen=overturned) == "rejected"
    assert verdict(dispute="Disputed [ratio](x.md)") == "disputed"
