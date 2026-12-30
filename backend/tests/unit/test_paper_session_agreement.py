"""The book moves only with a new finished session, and orders use exactly that session (ADR-463)."""

import json
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from scripts import paper, paper_broker
from tests.unit.test_portfolio_manager import _graduate_exp

from app.data.models import PriceBar
from app.execution.alpaca_broker import AlpacaBroker
from app.research.dataset import ResearchDataset, prepare_research_dataset
from app.research.lab.paper import JsonFilePaperPortfolio, PaperPosition
from app.research.lab.paper_session import expected_session
from app.research.lab.portfolio_manager import manage_portfolio

MIDNIGHT = timedelta(hours=5)
Prices = dict[int, float]


def _utc(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=UTC)


def _dataset(symbol: str, end: datetime, prices: Prices | None = None) -> ResearchDataset:
    """Rising weekday bars in the Alpaca convention, stamped at New York midnight in winter."""
    first = _utc("2025-11-10T05:00:00")
    days = [first + timedelta(days=n) for n in range(300)]
    bars = []
    for number, day in enumerate(d for d in days if d.weekday() < 5):
        if day >= end:
            break
        price = Decimal(str((prices or {}).get(number, 100 + number)))
        bars.append(
            PriceBar(
                symbol=symbol,
                timestamp_utc=day,
                open=price,
                high=price,
                low=price,
                close=price,
                volume=100,
                adj_factor=Decimal(1),
                source="alpaca",
            )
        )
    return prepare_research_dataset(
        bars,
        symbol=symbol,
        source="alpaca",
        adapter_version="synthetic-v1",
        start=first,
        end=end,
        git_commit_hash="a" * 40,
    )


def _book(path: Path, *symbols: str) -> Path:
    JsonFilePaperPortfolio(path).save(
        [
            PaperPosition(
                symbol=symbol,
                strategy_name="sma",
                parameters={"fast": 2, "slow": 5},
                frozen_at=_utc("2025-12-29T00:00:00"),
            )
            for symbol in symbols
        ]
    )
    return path


def _accrue(path: Path, now: datetime, prices: Prices | None = None) -> None:
    def fetch(_a: object, symbol: str, _s: datetime, end: datetime, **_k: str) -> ResearchDataset:
        return _dataset(symbol, end, prices)

    with ExitStack() as stack:
        clock = stack.enter_context(patch.object(paper, "datetime", wraps=datetime))
        clock.now.return_value = now
        pool = stack.enter_context(patch.object(paper, "PartitionedExperimentStore"))
        pool.return_value.all.return_value = []
        stack.enter_context(patch.object(paper, "PORTFOLIO", path))
        for name in ("get_settings", "build_data_adapter"):
            stack.enter_context(patch.object(paper, name))
        stack.enter_context(patch.object(paper, "current_git_revision", return_value="a" * 40))
        stack.enter_context(patch.object(paper, "fetch_research_dataset", side_effect=fetch))
        paper.main()


def _send(path: Path, now: datetime, prices: Prices | None = None) -> Mock:
    """Run the broker command with a fake account; nothing leaves this process."""

    def fetch(_a: object, symbol: str, _s: datetime, end: datetime, **_k: str) -> ResearchDataset:
        return _dataset(symbol, end, prices)

    broker = Mock(spec=AlpacaBroker)
    broker.account.return_value = Mock(equity="10000")
    with ExitStack() as stack:
        clock = stack.enter_context(patch.object(paper_broker, "datetime", wraps=datetime))
        clock.now.return_value = now
        stack.enter_context(patch.object(paper_broker, "PORTFOLIO", path))
        for name in ("get_settings", "build_data_adapter", "append_equity_point"):
            stack.enter_context(patch.object(paper_broker, name))
        curve = stack.enter_context(patch.object(paper_broker, "JsonFileEquityCurve"))
        curve.return_value.all.side_effect = [
            [],
            [Mock(alpha_since_start=None, equity=10000.0, return_since_start=0.0)],
        ]
        stack.enter_context(patch.object(paper_broker, "AlpacaBroker", return_value=broker))
        stack.enter_context(
            patch.object(paper_broker, "current_git_revision", return_value="a" * 40)
        )
        stack.enter_context(patch.object(paper_broker, "fetch_research_dataset", side_effect=fetch))
        reconcile = stack.enter_context(patch.object(paper_broker, "reconcile", return_value=[]))
        paper_broker.main()
    return reconcile


ON_TIME = _utc("2025-12-31T01:30:00")
LATE = _utc("2025-12-31T16:00:00")
NEXT = _utc("2026-01-01T01:30:00")


@pytest.mark.parametrize("prices", [None, {5: 90.0}], ids=["duplicate", "correction"])
def test_a_repeat_without_a_new_session_leaves_the_stored_book_alone(
    tmp_path: Path, prices: Prices | None
) -> None:
    path = _book(tmp_path / "book.json", "AAA")
    _accrue(path, ON_TIME)
    before = path.read_bytes()
    _accrue(path, LATE, prices)
    assert path.read_bytes() == before
    _accrue(path, NEXT, prices)
    (position,) = JsonFilePaperPortfolio(path).positions()
    assert position.score is not None
    assert position.score.as_of == _utc("2025-12-31T05:00:00")


def test_an_unfinished_bar_never_reaches_the_order_size(tmp_path: Path) -> None:
    path = _book(tmp_path / "book.json", "AAA")
    _accrue(path, LATE)
    crash = dict.fromkeys(range(37, 60), 50.0)
    assert _dataset("AAA", LATE, crash).frame["close"].iloc[-1] == 50.0
    (target,) = _send(path, LATE, crash).call_args.args[1]
    assert target.target_qty == 10_000 // 136


def test_orders_are_refused_when_prices_and_book_are_from_different_sessions(
    tmp_path: Path,
) -> None:
    path = _book(tmp_path / "book.json", "AAA")
    with pytest.raises(ValueError, match="last scored on never"):
        _send(path, ON_TIME)
    _accrue(path, ON_TIME)
    with pytest.raises(ValueError, match="2025-12-30, not 2025-12-31"):
        _send(path, NEXT)


def test_one_stale_row_stops_the_whole_batch(tmp_path: Path) -> None:
    path = _book(tmp_path / "book.json", "AAA", "BBB")
    _accrue(path, ON_TIME)
    book = JsonFilePaperPortfolio(path)
    old = book.positions()
    _accrue(path, NEXT)
    book.save([book.positions()[0], old[1]])
    with pytest.raises(ValueError, match="BBB"):
        _send(path, NEXT)


def test_a_book_that_is_stale_as_a_whole_is_refused(tmp_path: Path) -> None:
    path = _book(tmp_path / "book.json", "AAA", "BBB")
    _accrue(path, ON_TIME)
    old = _dataset
    with (
        patch(f"{__name__}._dataset", lambda s, _end, p=None: old(s, ON_TIME, p)),
        pytest.raises(ValueError, match="2025-12-30, not 2026-01-02"),
    ):
        _send(path, _utc("2026-01-03T01:30:00"))


@pytest.mark.parametrize("changed", [36, 3], ids=["last close", "older close"])
def test_a_price_revised_after_scoring_stops_the_batch(tmp_path: Path, changed: int) -> None:
    path = _book(tmp_path / "book.json", "AAA", "BBB")
    _accrue(path, ON_TIME)
    assert len(_send(path, LATE).call_args.args[1]) == 2
    with pytest.raises(ValueError, match="not the bars the book was scored on"):
        _send(path, LATE, {changed: 50.0})


def _close_all(path: Path) -> None:
    book = JsonFilePaperPortfolio(path)
    book.save(
        [
            position.model_copy(
                update={"status": "closed", "closed_at": ON_TIME, "exit_reasons": ["fixture"]}
            )
            for position in book.positions()
        ]
    )


def test_everything_is_sold_only_on_the_session_that_closed_it(tmp_path: Path) -> None:
    path = _book(tmp_path / "book.json", "AAA", "BBB")
    _accrue(path, ON_TIME)
    _close_all(path)
    assert _send(path, LATE).call_args.args[1] == []
    with pytest.raises(ValueError, match="not the bars the book was scored on"):
        _send(path, LATE, {36: 50.0})
    with pytest.raises(ValueError, match="none was closed on 2025-12-31"):
        _send(path, NEXT)


def test_an_empty_book_never_sells_the_account(tmp_path: Path) -> None:
    path = _book(tmp_path / "book.json")
    with pytest.raises(ValueError, match="no position is open"):
        _send(path, LATE)


def test_a_score_from_before_the_digest_cannot_send_orders(tmp_path: Path) -> None:
    path = _book(tmp_path / "book.json", "AAA")
    _accrue(path, ON_TIME)
    entries = json.loads(path.read_text())
    del entries[0]["score"]["bars_sha256"]
    path.write_text(json.dumps(entries))
    with pytest.raises(ValueError, match="not the bars"):
        _send(path, LATE)


@pytest.mark.parametrize(
    ("now", "session"),
    [
        ("2026-04-03T22:00:00", "2026-04-02"),
        ("2026-07-03T22:00:00", "2026-07-02"),
        ("2026-11-27T19:00:00", "2026-11-25"),
        ("2026-11-28T01:30:00", "2026-11-27"),
        ("2027-01-01T22:00:00", "2026-12-31"),
        ("2028-01-01T18:00:00", "2027-12-31"),
        ("2026-06-10T20:14:00", "2026-06-09"),
        ("2026-06-10T20:15:00", "2026-06-10"),
    ],
    ids=[
        "Good Friday",
        "Saturday holiday",
        "early close, still today",
        "early close, evening",
        "New Year",
        "Saturday New Year",
        "before the buffer",
        "at the buffer",
    ],
)
def test_the_expected_session_follows_the_exchange_calendar(now: str, session: str) -> None:
    assert str(expected_session(_utc(now))) == session


def test_a_graduate_without_data_is_not_admitted_yet() -> None:
    experiment = _graduate_exp("AAA")
    now = _utc("2025-12-31T01:30:00")

    def fails(_symbol: str) -> ResearchDataset:
        raise OSError("synthetic outage")

    assert manage_portfolio([], [experiment], fails, now=now) == []
    provider: Callable[[str], ResearchDataset] = lambda s: _dataset(s, now)  # noqa: E731
    (admitted,) = manage_portfolio([], [experiment], provider, now=now)
    assert admitted.score is not None


@pytest.mark.parametrize(
    ("launch", "session"),
    [
        ("2025-12-25T21:30:00", "2025-12-24"),
        ("2025-12-26T01:43:00", "2025-12-24"),
        ("2025-12-27T18:00:00", "2025-12-26"),
    ],
    ids=["holiday afternoon", "holiday night", "weekend"],
)
def test_a_closed_day_adds_no_session(tmp_path: Path, launch: str, session: str) -> None:
    holiday = _utc("2025-12-25T05:00:00")
    full = _dataset

    def closed(symbol: str, end: datetime, prices: Prices | None = None) -> ResearchDataset:
        data = full(symbol, end, prices)
        if data.frame.index[-1] < holiday:
            return data
        return replace(data, frame=data.frame.drop(holiday))

    path = _book(tmp_path / "book.json", "AAA")
    with patch(f"{__name__}._dataset", closed):
        _accrue(path, _utc(f"{session}T23:00:00"))
        before = path.read_bytes()
        _accrue(path, _utc(launch))
        assert path.read_bytes() == before
        _send(path, _utc(launch)).assert_called_once()
    (position,) = JsonFilePaperPortfolio(path).positions()
    assert position.score is not None
    assert str(position.score.as_of.date()) == session
