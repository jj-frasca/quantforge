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
from app.research.lab.paper import (
    ForwardEquityPoint,
    ForwardScore,
    JsonFilePaperPortfolio,
    PaperPosition,
)
from app.research.lab.paper_observation import (
    ObservedRow,
    accrual_shown,
    compare_books,
    session_window,
)

REPO = Path(__file__).resolve().parents[3]
SESSION = date(2026, 12, 14)
LABEL = datetime(2026, 12, 14, 5, tzinfo=UTC)
NOW = datetime(2026, 12, 15, 15, tzinfo=UTC)
FROZEN = datetime(2026, 12, 1, 12, tzinfo=UTC)


def stamp(day: int) -> datetime:
    return datetime(2026, 12, day, 5, tzinfo=UTC)


def score(*days: int, sharpe: float = 1.0, step: float = 0.01, **updates: Any) -> ForwardScore:
    """A score whose curve holds exactly these December sessions."""
    curve = [
        ForwardEquityPoint(
            timestamp=stamp(day), strategy_equity=1 + step * i, buy_and_hold_equity=1.0
        )
        for i, day in enumerate(days, 1)
    ]
    fields: dict[str, Any] = {
        "forward_bars": len(days),
        "forward_return": step * len(days),
        "forward_sharpe": sharpe,
        "buy_and_hold_return": 0.0,
        "buy_and_hold_sharpe": 0.0,
        "beats_buy_and_hold": True,
        "as_of": stamp(days[-1]) if days else LABEL,
        "forward_equity": curve,
    }
    return ForwardScore(**fields | updates)


def legacy(bars: int = 3) -> ForwardScore:
    """A score saved before ADR-023: a bar count with no dates."""
    return score(
        9, 10, 11, forward_bars=bars, forward_equity=[], forward_return=0.03, as_of=stamp(11)
    )


def compare(
    before: list[PaperPosition], after: list[PaperPosition], source: date | None = SESSION
) -> list[ObservedRow]:
    return compare_books(before, after, SESSION, {p.symbol: source for p in after if source})


def compare_one(
    before: ForwardScore | None,
    after: ForwardScore | None,
    source: date | None = SESSION,
    **updates: Any,
) -> ObservedRow:
    [row] = compare([position(score=before, **updates)], [position(score=after, **updates)], source)
    return row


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


# --- row labels and claims ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("before", "after", "source", "kind", "measured", "shown"),
    [
        (score(9, 10, 11), score(9, 10, 11, 14), 14, "later_session", "measured", True),
        (None, score(14), 14, "later_session", "measured", True),
        (score(9, 10), score(9, 10, 11), 11, "later_session", "not_shown", False),
        (score(11, 14), score(11, 14, sharpe=2.0), 14, "revised", "measured", True),
        (score(11, 14), score(11, 14), 14, "unchanged", "not_shown", False),
        (None, None, None, "unchanged", "not_shown", False),
    ],
)
def test_each_active_row_gets_one_label(
    before: ForwardScore | None,
    after: ForwardScore | None,
    source: int | None,
    kind: str,
    measured: str,
    shown: bool,
) -> None:
    row = compare_one(before, after, date(2026, 12, source) if source else None)

    assert (row.kind, row.measurement) == (kind, measured)
    assert row.source_reached is (source == 14)
    assert accrual_shown([row]) is shown


def test_replacing_a_known_session_is_lost_history_despite_an_equal_count() -> None:
    row = compare_one(score(9, 10, 11), score(9, 11, 14))

    assert (row.forward_bars_before, row.forward_bars_after) == (3, 3)
    assert (row.source_reached, row.measurement) == (True, "measured")
    assert row.history == "lost"
    assert row.missing_sessions == [date(2026, 12, 10)]
    assert not accrual_shown([row])


def test_a_preserved_prefix_is_preserved_history() -> None:
    row = compare_one(score(9, 10, 11), score(9, 10, 11, 14))

    assert (row.history, row.missing_sessions, row.revised_sessions) == ("preserved", [], 0)
    assert accrual_shown([row])


@pytest.mark.parametrize("status", ["open", "closed"])
def test_a_row_frozen_after_the_session_is_not_yet_measurable(status: str) -> None:
    after = {"status": status}
    if status == "closed":
        after |= {"closed_at": NOW, "exit_reasons": ["decayed"]}
    [row] = compare([position(frozen_at=NOW)], [position(frozen_at=NOW, score=score(), **after)])

    assert row.session_after == SESSION
    assert (row.source_reached, row.measurement) == (True, "not_yet_measurable")
    assert row.history == "none"
    assert not accrual_shown([row])


def test_a_bar_stamped_at_the_freeze_is_not_forward() -> None:
    at_freeze = compare_one(None, score(), frozen_at=LABEL)
    just_before = compare_one(None, score(), frozen_at=LABEL - timedelta(seconds=1))

    assert at_freeze.measurement == "not_yet_measurable"
    assert just_before.measurement == "not_shown"


def test_revised_values_are_reported_apart_from_lost_dates() -> None:
    row = compare_one(score(9, 10, 11), score(9, 10, 11, 14, step=0.02))

    assert (row.history, row.revised_sessions) == ("preserved", 3)
    assert accrual_shown([row])


def test_sessions_inserted_into_known_history_block_accrual() -> None:
    row = compare_one(score(9, 11), score(8, 9, 10, 11, 14))

    assert row.history == "preserved"
    assert row.inserted_sessions == [date(2026, 12, 8), date(2026, 12, 10)]
    assert not accrual_shown([row])


def test_weekdays_without_a_bar_are_listed_not_judged() -> None:
    row = compare_one(score(8), score(8, 10, 14))

    assert row.weekdays_without_bars == [date(2026, 12, 9), date(2026, 12, 11)]
    assert accrual_shown([row])


def test_a_score_without_dates_leaves_preservation_unverified() -> None:
    row = compare_one(legacy(), score(9, 10, 11, 14))

    assert (row.history, row.missing_sessions) == ("unverified", [])
    assert not accrual_shown([row])


def test_losing_every_forward_bar_is_lost_history() -> None:
    row = compare_one(score(10, 11), score())

    assert row.history == "lost"
    assert row.missing_sessions == [date(2026, 12, 10), date(2026, 12, 11)]


def test_an_unchanged_score_says_nothing_about_the_source() -> None:
    fetched = compare_one(score(11, 14), score(11, 14))
    failed = compare_one(score(11, 14), score(11, 14), None)

    assert (fetched.kind, failed.kind) == ("unchanged", "unchanged")
    assert (fetched.source_reached, failed.source_reached) == (True, False)


@given(
    st.sets(st.sampled_from([2, 3, 4, 7, 8, 9, 10, 11]), min_size=1),
    st.sets(st.sampled_from([2, 3, 4, 7, 8, 9, 10, 11])),
)
def test_history_is_preserved_exactly_when_every_known_date_survives(
    old: set[int], new: set[int]
) -> None:
    row = compare_one(score(*sorted(old)), score(*sorted(new), 14))

    assert (row.history == "preserved") is (old <= new)
    assert {d.day for d in row.missing_sessions} == old - new
    assert {d.day for d in row.inserted_sessions} == {d for d in new - old if d < max(old)}


def test_promotions_and_exits_are_reported_separately() -> None:
    rows = compare(
        [position("AAA"), closed("OLD")],
        [closed("AAA", score=score(14)), closed("OLD"), position("NEW", score=score(14))],
    )

    assert [(r.symbol, r.kind, r.exited) for r in rows] == [
        ("AAA", "later_session", True),
        ("NEW", "added", False),
    ]
    assert accrual_shown(rows)


def test_one_unchanged_row_means_accrual_is_not_shown() -> None:
    rows = compare(
        [position("AAA"), position("BBB", score=score(14))],
        [position("AAA", score=score(14)), position("BBB", score=score(14))],
    )

    assert [r.kind for r in rows] == ["later_session", "unchanged"]
    assert not accrual_shown(rows)


def test_a_book_without_active_rows_shows_nothing() -> None:
    assert not accrual_shown(compare([closed()], [closed()]))


@pytest.mark.parametrize(
    ("before", "after", "message"),
    [
        ([position()], [], "removed"),
        ([closed()], [closed(exit_reasons=["other"])], "closed"),
        ([position()], [position(parameters={"fast": 3, "slow": 5})], "frozen"),
        ([position(score=score(14))], [position(score=score(11))], "earlier"),
        ([position(score=score(14))], [position()], "lost"),
        ([position(), position()], [position()], "duplicate"),
    ],
)
def test_impossible_transitions_are_errors(
    before: list[PaperPosition], after: list[PaperPosition], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        compare(before, after)


def test_two_bars_for_one_session_are_an_error() -> None:
    twice = score(11, 14)
    later = twice.forward_equity[-1].model_copy(update={"timestamp": stamp(14).replace(hour=15)})
    bad = score(
        11,
        14,
        14,
        as_of=later.timestamp,
        forward_return=0.02,
        forward_equity=[*twice.forward_equity, later],
    )
    with pytest.raises(ValueError, match="two bars"):
        compare_one(None, bad)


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
    assert result["accrual_shown"] is True
    assert result["session_sequence"] == "unknown"
    assert result["vendor_finality"] == "unknown"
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


def test_failed_fetch_leaves_the_row_unchanged_and_accrual_not_shown(
    checkout: Path, tmp_path: Path
) -> None:
    assert not observe(checkout, tmp_path / "out", adapter("BBB"))

    result = receipt(tmp_path / "out")
    assert {r["symbol"]: r["kind"] for r in result["rows"]} == {
        "AAA": "later_session",
        "BBB": "unchanged",
    }
    failed = next(item for item in result["inputs"] if item["symbol"] == "BBB")
    assert failed["error"] == "OSError"
    assert failed["sha256"] is None


def test_unchanged_book_does_not_show_accrual(checkout: Path, tmp_path: Path) -> None:
    assert not observe(checkout, tmp_path / "out", adapter("AAA", "BBB"))
    assert {r["kind"] for r in receipt(tmp_path / "out")["rows"]} == {"unchanged"}


def test_stale_vendor_history_does_not_show_accrual(checkout: Path, tmp_path: Path) -> None:
    assert not observe(checkout, tmp_path / "out", adapter(last=date(2026, 12, 11)))
    assert not any(r["source_reached"] for r in receipt(tmp_path / "out")["rows"])


def test_a_position_frozen_after_the_session_is_not_yet_measurable(
    checkout: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    book = JsonFilePaperPortfolio(checkout / "data" / "paper_portfolio.json")
    book.save([position("AAA"), position("NEW", frozen_at=NOW - timedelta(hours=1))])
    git(checkout, "commit", "-qam", "promotion")

    assert not observe(checkout, tmp_path / "out", adapter())

    rows = {r["symbol"]: r for r in receipt(tmp_path / "out")["rows"]}
    assert rows["AAA"]["measurement"] == "measured"
    assert rows["NEW"]["measurement"] == "not_yet_measurable"
    assert rows["NEW"]["source_reached"] is True
    assert "1 not_yet_measurable" in capsys.readouterr().out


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


@pytest.mark.parametrize(("shown", "status"), [(True, 0), (False, 3)])
def test_command_exit_status_reports_whether_accrual_was_shown(
    shown: bool, status: int, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(paper_observe, "observe", lambda *_args, **_kwargs: shown)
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
