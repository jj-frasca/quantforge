"""ADR-464: a scoring-only paper observation that has no path to orders."""

import hashlib
import json
import socket
import subprocess
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts import paper_observe

from app.data.normalizers.ohlcv import RawBar
from app.data.sources.yfinance import YFinanceAdapter
from app.research.lab.paper import ForwardScore, JsonFilePaperPortfolio, PaperPosition
from app.research.lab.paper_observation import compare_books, is_complete, session_window

REPO = Path(__file__).resolve().parents[3]
SESSION = date(2026, 12, 14)
LABEL = datetime(2026, 12, 14, 5, tzinfo=UTC)
NOW = datetime(2026, 12, 15, 15, tzinfo=UTC)
FROZEN = datetime(2026, 12, 1, 12, tzinfo=UTC)


def score(as_of: datetime = LABEL, sharpe: float = 1.0, **updates: Any) -> ForwardScore:
    fields: dict[str, Any] = {
        "forward_bars": 5,
        "forward_return": 0.1,
        "forward_sharpe": sharpe,
        "buy_and_hold_return": 0.0,
        "buy_and_hold_sharpe": 0.0,
        "beats_buy_and_hold": True,
        "as_of": as_of,
    }
    return ForwardScore(**fields | updates)


def position(symbol: str = "AAA", **updates: Any) -> PaperPosition:
    fields: dict[str, Any] = {
        "symbol": symbol,
        "strategy_name": "sma",
        "parameters": {"fast": 2, "slow": 5},
        "frozen_at": FROZEN,
    }
    return PaperPosition(**fields | updates)


def closed(symbol: str = "AAA", **updates: Any) -> PaperPosition:
    fields = {"status": "closed", "closed_at": NOW, "exit_reasons": ["decayed"]}
    return position(symbol, **fields | updates)


# --- session window ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("session", "now", "end"),
    [
        (SESSION, "2026-12-14T21:15:00Z", "2026-12-14T21:15:00Z"),
        (SESSION, "2026-12-15T15:00:00Z", "2026-12-15T05:00:00Z"),
        (date(2026, 6, 10), "2026-06-11T09:00:00Z", "2026-06-11T04:00:00Z"),
        (date(2026, 12, 11), "2026-12-13T15:00:00Z", "2026-12-12T05:00:00Z"),
    ],
)
def test_window_ends_by_the_next_new_york_midnight(session: date, now: str, end: str) -> None:
    assert session_window(session, datetime.fromisoformat(now)) == datetime.fromisoformat(end)


@pytest.mark.parametrize(
    ("session", "now", "message"),
    [
        (SESSION, datetime(2026, 12, 14, 21, 14, 59, tzinfo=UTC), "not complete"),
        (date(2026, 12, 12), NOW, "weekend"),
        (SESSION, datetime(2026, 12, 15, 15), "aware"),
    ],
)
def test_window_refuses_unusable_launches(session: date, now: datetime, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        session_window(session, now)


@given(st.dates(date(2015, 1, 1), date(2035, 1, 1)), st.integers(0, 10 * 24 * 60))
def test_window_admits_the_session_and_nothing_later(session: date, minutes: int) -> None:
    if session.weekday() >= 5:
        return
    midnight = datetime.combine(session, datetime.min.time(), paper_observe.NEW_YORK)
    now = midnight.astimezone(UTC) + timedelta(hours=18, minutes=minutes)
    next_bar = datetime.combine(
        session + timedelta(days=1), datetime.min.time(), paper_observe.NEW_YORK
    )

    assert midnight < session_window(session, now) <= min(now, next_bar)


# --- row labels -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("before", "after", "kind", "fresh"),
    [
        (score(LABEL - timedelta(days=3)), score(), "later_session", True),
        (None, score(), "later_session", True),
        (
            score(LABEL - timedelta(days=4)),
            score(LABEL - timedelta(days=3)),
            "later_session",
            False,
        ),
        (score(), score(sharpe=2.0), "revised", True),
        (score(), score(), "carried_forward", False),
        (None, None, "carried_forward", False),
    ],
)
def test_each_active_row_gets_one_label(
    before: ForwardScore | None, after: ForwardScore | None, kind: str, fresh: bool
) -> None:
    [row] = compare_books([position(score=before)], [position(score=after)], SESSION)

    assert (row.kind, row.reached_session) == (kind, fresh)
    assert is_complete([row]) is fresh


def test_promotions_and_exits_are_reported_separately() -> None:
    rows = compare_books(
        [position("AAA"), closed("OLD")],
        [closed("AAA", score=score()), closed("OLD"), position("NEW", score=score())],
        SESSION,
    )

    assert [(r.symbol, r.kind, r.exited) for r in rows] == [
        ("AAA", "later_session", True),
        ("NEW", "added", False),
    ]
    assert is_complete(rows)


def test_one_carried_row_makes_the_baseline_incomplete() -> None:
    rows = compare_books(
        [position("AAA"), position("BBB", score=score())],
        [position("AAA", score=score()), position("BBB", score=score())],
        SESSION,
    )

    assert [r.kind for r in rows] == ["later_session", "carried_forward"]
    assert not is_complete(rows)


@pytest.mark.parametrize(("bars", "complete"), [(4, False), (5, True), (6, True)])
def test_losing_forward_history_is_not_a_clean_baseline(bars: int, complete: bool) -> None:
    before = position(score=score(LABEL - timedelta(days=3)))
    after = position(score=score(forward_bars=bars))
    [row] = compare_books([before], [after], SESSION)

    assert (row.forward_bars_before, row.forward_bars_after) == (5, bars)
    assert row.reached_session
    assert is_complete([row]) is complete


def test_a_book_without_active_rows_is_not_a_baseline() -> None:
    assert not is_complete(compare_books([closed()], [closed()], SESSION))


@pytest.mark.parametrize(
    ("before", "after", "message"),
    [
        ([position()], [], "removed"),
        ([closed()], [closed(exit_reasons=["other"])], "closed"),
        ([position()], [position(parameters={"fast": 3, "slow": 5})], "frozen"),
        ([position(score=score())], [position(score=score(LABEL - timedelta(days=1)))], "earlier"),
        ([position(score=score())], [position()], "lost"),
        ([position(), position()], [position()], "duplicate"),
    ],
)
def test_impossible_transitions_are_errors(
    before: list[PaperPosition], after: list[PaperPosition], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        compare_books(before, after, SESSION)


# --- the command ------------------------------------------------------------------------------


def git(root: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    command = ["git", "-C", str(root), *identity, *args]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    def refuse(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("the offline observation opened a socket")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    root = tmp_path / "checkout"
    (root / "data" / "research_pool").mkdir(parents=True)
    book = JsonFilePaperPortfolio(root / "data" / "paper_portfolio.json")
    book.save([position("AAA"), position("BBB"), closed("OLD")])
    git(root, "init", "-q")
    git(root, "add", ".")
    git(root, "commit", "-qm", "book", "-m", "Paper-Attempt: 12/1")
    return root


def adapter(*failing: str, last: date = date(2026, 12, 15)) -> YFinanceAdapter:
    """Honors `end` like the vendor, and offers a partial bar for the launch day."""

    def download(symbol: str, _start: datetime, end: datetime) -> list[RawBar]:
        if symbol in failing:
            raise OSError("synthetic outage")
        days = [last - timedelta(days=n) for n in range(60, -1, -1)]
        stamps = [datetime(d.year, d.month, d.day, 5, tzinfo=UTC) for d in days if d.weekday() < 5]
        return [
            RawBar(
                timestamp=stamp,
                open=100 + i,
                high=103 + i,
                low=99 + i,
                close=101 + i + i % 2,
                adj_close=101 + i + i % 2,
                volume=1000,
            )
            for i, stamp in enumerate(stamps)
            if stamp < end
        ]

    return YFinanceAdapter(downloader=download)


def observe(root: Path, output: Path, source: YFinanceAdapter, now: datetime = NOW) -> bool:
    return paper_observe.observe(SESSION, output, adapter=source, clock=lambda: now, root=root)


def receipt(output: Path) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads((output / "receipt.json").read_text())
    return loaded


def test_changed_book_is_scored_bound_and_kept_out_of_the_checkout(
    checkout: Path, tmp_path: Path
) -> None:
    book = checkout / "data" / "paper_portfolio.json"
    original = book.read_bytes()
    output = tmp_path / "out"

    assert observe(checkout, output, adapter())

    result = receipt(output)
    assert result["complete"] is True
    assert result["session"] == "2026-12-14"
    assert result["data_end"] == "2026-12-15T05:00:00Z"
    assert result["revision"] == git(checkout, "rev-parse", "HEAD")
    assert result["book_commit"] == result["revision"]
    assert result["book_attempt"] == "12/1"
    assert result["book_sha256"] == hashlib.sha256(original).hexdigest()
    assert (output / "book_before.json").read_bytes() == original
    after = (output / "book_after.json").read_bytes()
    assert result["result_sha256"] == hashlib.sha256(after).hexdigest()
    for item in result["inputs"]:
        assert item["last_session"] == "2026-12-14"
        frame = (output / item["file"]).read_bytes()
        assert item["sha256"] == hashlib.sha256(frame).hexdigest()
    assert book.read_bytes() == original
    assert git(checkout, "status", "--porcelain") == ""


def test_failed_fetch_is_carried_forward_and_incomplete(checkout: Path, tmp_path: Path) -> None:
    assert not observe(checkout, tmp_path / "out", adapter("BBB"))

    result = receipt(tmp_path / "out")
    assert {r["symbol"]: r["kind"] for r in result["rows"]} == {
        "AAA": "later_session",
        "BBB": "carried_forward",
    }
    failed = next(item for item in result["inputs"] if item["symbol"] == "BBB")
    assert failed["error"] == "OSError"
    assert failed["sha256"] is None


def test_unchanged_book_is_incomplete(checkout: Path, tmp_path: Path) -> None:
    assert not observe(checkout, tmp_path / "out", adapter("AAA", "BBB"))
    assert {r["kind"] for r in receipt(tmp_path / "out")["rows"]} == {"carried_forward"}


def test_stale_vendor_history_is_incomplete(checkout: Path, tmp_path: Path) -> None:
    assert not observe(checkout, tmp_path / "out", adapter(last=date(2026, 12, 11)))
    assert not any(r["reached_session"] for r in receipt(tmp_path / "out")["rows"])


def test_a_second_attempt_cannot_reuse_the_directory(checkout: Path, tmp_path: Path) -> None:
    observe(checkout, tmp_path / "out", adapter())
    first = (tmp_path / "out" / "receipt.json").read_bytes()

    with pytest.raises(FileExistsError):
        observe(checkout, tmp_path / "out", adapter())
    assert (tmp_path / "out" / "receipt.json").read_bytes() == first


def test_output_inside_the_checkout_is_refused(checkout: Path) -> None:
    with pytest.raises(ValueError, match="outside"):
        observe(checkout, checkout / "data" / "out", adapter())
    assert not (checkout / "data" / "out").exists()


def test_uncommitted_inputs_are_refused(checkout: Path, tmp_path: Path) -> None:
    (checkout / "data" / "research_pool" / "AAA.json").write_text("[]\n")
    with pytest.raises(ValueError, match="uncommitted"):
        observe(checkout, tmp_path / "out", adapter())
    assert not (tmp_path / "out").exists()


def test_inputs_that_change_during_the_run_leave_no_receipt(
    checkout: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = adapter()
    fetch = source.fetch_price_bars

    def interfere(symbol: str, start: datetime, end: datetime) -> Any:
        (checkout / "data" / "paper_portfolio.json").write_text("[]\n")
        return fetch(symbol, start, end)

    monkeypatch.setattr(source, "fetch_price_bars", interfere)
    with pytest.raises(ValueError, match="changed during"):
        observe(checkout, tmp_path / "out", source)
    assert not (tmp_path / "out" / "receipt.json").exists()


@pytest.mark.parametrize(("complete", "status"), [(True, 0), (False, 3)])
def test_command_exit_status_reports_completeness(
    complete: bool, status: int, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(paper_observe, "observe", lambda *_args, **_kwargs: complete)
    arguments = ["--session", "2026-12-14", "--output", str(tmp_path / "out")]
    assert paper_observe.main(arguments) == status


# --- isolation from orders --------------------------------------------------------------------


def test_command_never_loads_broker_or_credential_code() -> None:
    program = (
        "import sys, scripts.paper_observe\n"
        "bad = ('app.execution', 'app.config', 'app.dependencies', 'app.data.sources.alpaca')\n"
        "print([m for m in sys.modules if m.startswith(bad)])"
    )
    result = subprocess.run(
        [sys.executable, "-c", program],
        cwd=REPO / "backend",
        env={"PYTHONPATH": "."},
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.stdout.strip() == "[]"


def test_no_hosted_workflow_runs_the_observation() -> None:
    workflows = sorted((REPO / ".github" / "workflows").glob("*.y*ml"))
    assert workflows
    for workflow in workflows:
        assert "paper_observe" not in workflow.read_text(encoding="utf-8"), workflow.name
