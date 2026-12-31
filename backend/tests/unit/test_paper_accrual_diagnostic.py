"""Offline scheduled-accrual regression using only invented daily bars and books."""

from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import Mock

import pytest
from scripts import paper
from tests.unit.test_paper_close import LABEL, PRIOR, bars

from app.data.quality import engine as quality
from app.data.sources.alpaca import AlpacaDataAdapter
from app.research.dataset import ResearchDataset
from app.research.lab.history import RECENT_HISTORY_START
from app.research.lab.paper import JsonFilePaperPortfolio, PaperPosition, evaluate_forward
from app.research.lab.paper_close import PaperCoverageError, require_bars, require_book, session

START = datetime(2026, 12, 31, 1, 49, 11, tzinfo=UTC)
END = START.replace(second=59)


class _BrokenCoverageError(PaperCoverageError):
    def __str__(self) -> str:
        raise AssertionError("exception formatting is forbidden")

    def __repr__(self) -> str:
        raise AssertionError("exception representation is forbidden")


class _UnsafeCategory(str):
    def __format__(self, spec: str) -> str:
        raise AssertionError("category formatting is forbidden")

    def __hash__(self) -> int:
        raise AssertionError("unvalidated category lookup is forbidden")

    def __bool__(self) -> bool:
        raise AssertionError("unvalidated category truth test is forbidden")


def _fixture() -> PaperPosition:
    return PaperPosition(
        symbol="FICT",
        strategy_name="sma",
        parameters={"fast": 2, "slow": 4},
        frozen_at=datetime(2026, 12, 15, 22, tzinfo=UTC),
    )


@pytest.mark.parametrize("scored", [True, False])
@pytest.mark.parametrize(
    "case,category",
    [
        ("complete", ""),
        ("outage", "adapter I/O"),
        ("empty", "dataset validation"),
        ("malformed", "adapter parsing"),
        ("no_trades", "adapter parsing"),
        ("duplicate", "dataset validation"),
        ("stale", "wrong final session label"),
        ("gap", "missing or unexpected session"),
        ("old_gap", "missing or unexpected session"),
        ("holiday", "missing or unexpected session"),
        ("anchor", "missing history anchor"),
        ("short", "incomplete sma warmup"),
        ("private_exception", "unclassified input failure"),
        ("broken_exception", "unclassified input failure"),
    ],
)
def test_scheduled_accrual_refusal_is_outcome_free_and_keeps_book(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    scored: bool,
    case: str,
    category: str,
) -> None:
    assert session(START) == session(END) == LABEL
    path = tmp_path / "fixture.json"
    store = JsonFilePaperPortfolio(path)
    row = _fixture()
    if scored:
        row = row.model_copy(
            update={"score": evaluate_forward(row, bars(PRIOR, symbol=row.symbol))}
        )
    other = row.model_copy(update={"symbol": "OTHR", "score": None})
    store.save([row, other])
    before = path.read_bytes()
    calls: list[str] = []

    def fake(symbol: str, start: datetime, end: datetime) -> list[dict[str, object]]:
        calls.append(symbol)
        assert start == RECENT_HISTORY_START and end == END
        defect = case if symbol == row.symbol else "complete"
        if defect == "outage":
            raise OSError("PRIVATE_FAKE_RESPONSE")
        if defect == "empty":
            return []
        days = [1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24, 28, 29, 30]
        if defect in ("gap", "old_gap", "stale"):
            days.remove({"gap": 24, "old_gap": 7, "stale": 30}[defect])
        if defect in ("holiday", "duplicate"):
            days.append(25 if defect == "holiday" else 28)
        if defect in ("anchor", "short"):
            days = [d for d in days if d >= (15 if defect == "anchor" else 11)]
        rows: list[dict[str, object]] = [
            {
                "t": f"2026-12-{day:02d}T05:00:00Z",
                "o": 10,
                "h": 11,
                "l": 9,
                "c": 10,
                "n": 2,
                "v": 100,
            }
            for day in days
        ]
        if defect == "malformed":
            rows[-1]["v"] = "PRIVATE_FAKE_RESPONSE"
        if defect == "no_trades":
            rows[-1]["n"] = 0
        return rows

    adapter = AlpacaDataAdapter("fixture", "fixture", fetcher=fake)
    monkeypatch.setattr(paper, "PORTFOLIO", path)
    monkeypatch.setattr(paper, "datetime", Mock(now=Mock(return_value=END)))
    monkeypatch.setattr(quality, "datetime", Mock(now=Mock(return_value=END)))
    monkeypatch.setattr(paper, "get_settings", Mock())
    monkeypatch.setattr(paper, "build_data_adapter", Mock(return_value=adapter))
    monkeypatch.setattr(paper, "current_git_revision", Mock(return_value="a" * 40))
    pool = Mock()
    pool.all.return_value = []
    monkeypatch.setattr(paper, "PartitionedExperimentStore", Mock(return_value=pool))
    if case in ("private_exception", "broken_exception"):
        error = _BrokenCoverageError if case == "broken_exception" else PaperCoverageError

        def reject_first(
            data: ResearchDataset, label: datetime, prior: datetime | None
        ) -> datetime:
            if data.quality_report.symbol == row.symbol:
                raise error("PRIVATE_FAKE_RESPONSE")
            return require_bars(data, label, prior)

        monkeypatch.setattr(paper, "require_bars", reject_first)
    if case == "complete":
        paper.main()
        saved = path.read_bytes()
        assert saved != before
        assert all(
            p.score and p.score.as_of == LABEL and p.score.evidence for p in store.positions()
        )
        paper.main()
        assert path.read_bytes() == saved
    else:
        with pytest.raises(ValueError, match=category) as refused:
            paper.main()
        assert path.read_bytes() == before
        if case != "short":
            assert ("paper score not current" if scored else "paper score absent") in str(
                refused.value
            )
        stdout, stderr = capsys.readouterr()
        assert not stdout and not stderr
        assert "PRIVATE_FAKE_RESPONSE" not in str(refused.value)
    assert calls == ["FICT", "OTHR"]


@pytest.mark.parametrize("hostile", [True, False])
def test_render_rechecks_mutated_category(hostile: bool) -> None:
    row = _fixture()
    failures = {row.symbol: "final_session"}
    failures[row.symbol] = _UnsafeCategory("final_session") if hostile else "PRIVATE_FAKE_RESPONSE"
    with pytest.raises(ValueError, match="unclassified input failure") as refused:
        require_book(
            [row],
            LABEL,
            END,
            requested_start=RECENT_HISTORY_START,
            first_bars={},
            input_failures=failures,
        )
    assert "PRIVATE_FAKE_RESPONSE" not in str(refused.value)


def test_missing_persisted_evidence_is_distinct_from_failed_acquisition() -> None:
    row = _fixture()
    data = bars(END.replace(day=30, hour=22), symbol=row.symbol)
    score = evaluate_forward(row, data).model_copy(update={"evidence": None})
    with pytest.raises(ValueError, match="current paper score lacks source evidence"):
        require_book(
            [row.model_copy(update={"score": score})],
            LABEL,
            END,
            requested_start=RECENT_HISTORY_START,
            first_bars=None,
        )
