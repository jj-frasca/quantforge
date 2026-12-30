"""Scheduled paper-broker step (ADR-021): wire the OPEN managed book into real Alpaca paper orders.

The pure orchestration — open positions + a frame-provider + equity → signed whole-share targets —
is network-free and unit-tested at 100% over synthetic frames. The real HTTP round-trip (account +
reconcile against the free paper account) is a @pytest.mark.live smoke that SKIPS without keys.
Paper only (rule 7)."""

import json
import os
from contextlib import ExitStack
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd
import pytest
from scripts import paper_broker
from scripts.paper_broker import PAPER_URL, compute_targets

from app.data.models import DataQualityReport
from app.execution.alpaca_broker import AlpacaBroker, reconcile
from app.execution.sizing import TargetPosition
from app.research.dataset import ResearchDataset
from app.research.lab.paper import PaperPosition


def test_shared_account_guard_precedes_settings_book_or_network() -> None:
    with (
        patch.object(paper_broker, "get_settings") as settings,
        patch.object(paper_broker, "_read_required_book") as read,
        patch.object(paper_broker, "AlpacaBroker") as broker,
    ):
        with pytest.raises(SystemExit, match="MANUAL_PAPER_ONLY"):
            paper_broker.main()
        settings.assert_not_called()
        read.assert_not_called()
        broker.assert_not_called()


def _position(symbol: str) -> PaperPosition:
    return PaperPosition(
        symbol=symbol,
        strategy_name="sma",
        parameters={"fast": 2, "slow": 4},
        frozen_at=datetime(2024, 1, 1, tzinfo=UTC),
    )


def _uptrend_frame() -> pd.DataFrame:
    # SMA(2,4): trailing fast mean > slow mean on the last bar → long (+1).
    idx = pd.date_range("2024-01-01", periods=8, freq="D")
    return pd.DataFrame({"close": [1.0, 2, 3, 4, 5, 6, 7, 8]}, index=idx)


def _downtrend_frame() -> pd.DataFrame:
    idx = pd.date_range("2024-01-01", periods=8, freq="D")
    return pd.DataFrame({"close": [8.0, 7, 6, 5, 4, 3, 2, 1]}, index=idx)


def _empty_frame() -> pd.DataFrame:
    return pd.DataFrame({"close": pd.Series(dtype="float64")}, index=pd.DatetimeIndex([], tz="UTC"))


def _dataset(symbol: str, frame: pd.DataFrame) -> ResearchDataset:
    aware = frame.copy()
    if aware.index.tz is None:
        aware.index = aware.index.tz_localize("UTC")
    return ResearchDataset(
        frame=aware,
        quality_report=DataQualityReport(
            symbol=symbol, source="yfinance", checked_at=datetime(2024, 1, 9, tzinfo=UTC)
        ),
        source="yfinance",
        adapter_version="test-1",
        start=datetime(2024, 1, 1, tzinfo=UTC),
        end=datetime(2024, 1, 9, tzinfo=UTC),
        git_commit_hash="a" * 40,
    )


def test_compute_targets_equal_weights_open_positions() -> None:
    frames = {"AAPL": _uptrend_frame(), "MSFT": _uptrend_frame()}
    targets = compute_targets(
        [_position("AAPL"), _position("MSFT")],
        lambda s: _dataset(s, frames[s]),
        equity=100_000.0,
    )
    # Two active longs, last close 8.0 each: 50k slice / 8 = 6250 shares apiece.
    assert {t.symbol: t.target_qty for t in targets} == {"AAPL": 6250, "MSFT": 6250}


def test_compute_targets_signs_short_positions() -> None:
    targets = compute_targets(
        [_position("AAPL")],
        lambda s: _dataset(s, _downtrend_frame()),
        equity=100_000.0,
    )
    # Single short at last close 1.0: full equity slice * -1 / 1.0 = -100000 shares.
    assert targets[0].symbol == "AAPL"
    assert targets[0].target_qty == -100_000


def test_compute_targets_requires_bars_for_every_entry() -> None:
    def provider(symbol: str) -> ResearchDataset:
        if symbol == "MSFT":
            raise ValueError("quality report failed for MSFT: insufficient_data")
        return _dataset(symbol, _uptrend_frame())

    with pytest.raises(ValueError, match="Paper quote unavailable for MSFT"):
        compute_targets([_position("AAPL"), _position("MSFT")], provider, equity=100_000.0)


def test_compute_targets_empty_book_is_no_targets() -> None:
    assert compute_targets([], lambda _s: _uptrend_frame(), equity=100_000.0) == []


def test_compute_targets_uses_provider_per_symbol() -> None:
    seen: list[str] = []

    def provider(symbol: str) -> ResearchDataset:
        seen.append(symbol)
        return _dataset(symbol, _uptrend_frame())

    compute_targets([_position("AAPL"), _position("MSFT")], provider, equity=1_000.0)
    assert seen == ["AAPL", "MSFT"]


def test_compute_targets_accepts_only_quality_checked_datasets() -> None:
    with pytest.raises(TypeError, match="ResearchDataset"):
        compute_targets([_position("AAPL")], lambda _symbol: _uptrend_frame(), equity=1_000.0)


def test_compute_targets_sizes_from_quality_checked_dataset_frame() -> None:
    targets = compute_targets(
        [_position("AAPL")],
        lambda symbol: _dataset(symbol, _uptrend_frame()),
        equity=1_000.0,
    )

    assert targets[0].symbol == "AAPL"
    assert targets[0].target_qty == 125


def test_compute_targets_rejects_dataset_for_a_different_symbol() -> None:
    with pytest.raises(ValueError, match="Paper quote identity mismatch for AAPL"):
        compute_targets(
            [_position("AAPL")], lambda _symbol: _dataset("MSFT", _uptrend_frame()), equity=1_000.0
        )


def test_paper_url_is_the_paper_host() -> None:
    assert PAPER_URL == "https://paper-api.alpaca.markets"


@pytest.mark.parametrize(
    "case",
    [
        "complete",
        "missing one",
        "missing all",
        "wrong identity",
        "empty frame",
        "invalid close",
        "flat",
        "closed",
        "empty book",
        "second entry missing",
        "absent file",
        "mapping",
        "string",
        "malformed",
        "bad entry",
        "null",
    ],
)
def test_main_reconciles_only_complete_quote_batches(case: str, tmp_path: Path) -> None:
    entries = [_position("AAA"), _position("BBB")]
    if case == "empty book":
        entries = []
    elif case == "closed":
        entries = [
            p.model_copy(
                update={
                    "status": "closed",
                    "closed_at": datetime(2024, 1, 9, tzinfo=UTC),
                    "exit_reasons": ["fixture"],
                }
            )
            for p in entries
        ]
    elif case == "second entry missing":
        entries[1] = entries[0].model_copy(update={"parameters": {"fast": 2, "slow": 5}})

    fetched: list[str] = []

    def fetch(adapter: object, symbol: str, *args: object, **kwargs: object) -> ResearchDataset:
        fetched.append(symbol)
        if (
            case == "missing all"
            or (case == "missing one" and symbol == "BBB")
            or (case == "second entry missing" and len(fetched) == 2)
        ):
            raise OSError("synthetic missing quote")
        frame = _uptrend_frame() + 92  # Last close $100, signal +1.
        if symbol == "BBB":
            if case == "wrong identity":
                symbol = "OTHER"
            elif case == "flat":
                frame["close"] = 100.0  # Dated, fully warmed SMA with equal averages.
            elif case == "empty frame":
                frame = _empty_frame()
            elif case == "invalid close":
                frame.iloc[-1, 0] = float("nan")
        return _dataset(symbol, frame)

    fake = Mock()
    fake.account.return_value.equity = 10_000
    fake.positions.return_value = [Mock(symbol=s, qty=50) for s in ("AAA", "BBB")]
    blocked = case not in {"complete", "flat", "closed", "empty book"}
    with ExitStack() as stack:
        for name in (
            "get_settings",
            "build_data_adapter",
            "current_git_revision",
            "JsonFileEquityCurve",
            "append_equity_point",
            "_print_summary",
        ):
            stub = stack.enter_context(patch.object(paper_broker, name))
            if name == "build_data_adapter":
                adapter_factory = stub
            if name == "JsonFileEquityCurve":
                stub.return_value.all.side_effect = [
                    [],
                    [Mock(equity=10_000, return_since_start=0, alpha_since_start=None)],
                ]
        path = tmp_path / "book.json"
        invalid_books = {
            "mapping": "{}",
            "string": '""',
            "malformed": "[",
            "bad entry": "[{}]",
            "null": "null",
        }
        if case != "absent file":
            path.write_text(
                invalid_books.get(case, json.dumps([p.model_dump(mode="json") for p in entries]))
            )
        stack.enter_context(patch.object(paper_broker, "PORTFOLIO", path))
        stack.enter_context(patch.object(paper_broker, "fetch_research_dataset", side_effect=fetch))
        reconcile_call = stack.enter_context(
            patch.object(paper_broker, "reconcile", wraps=reconcile)
        )
        try:
            paper_broker._legacy_exclusive_main(fake)
        except (ValueError, FileNotFoundError):
            if not blocked:
                raise
        orders = [c.args for c in fake.submit_order.call_args_list]
        if blocked:
            assert not reconcile_call.called, (case, orders)
            if case in invalid_books or case == "absent file":
                fake.account.assert_not_called()
                adapter_factory.assert_not_called()
            fake.positions.assert_not_called()
            fake.submit_order.assert_not_called()
            return
        reconcile_call.assert_called_once()
        expected = {
            "complete": [],
            "flat": [("AAA", 50, "buy"), ("BBB", 50, "sell")],
            "closed": [("AAA", 50, "sell"), ("BBB", 50, "sell")],
            "empty book": [("AAA", 50, "sell"), ("BBB", 50, "sell")],
        }
        assert orders == expected[case]


@pytest.mark.live
def test_live_reconcile_places_paper_orders() -> None:
    key, secret = os.environ.get("ALPACA_API_KEY"), os.environ.get("ALPACA_SECRET_KEY")
    if not key or not secret:
        pytest.skip("ALPACA_API_KEY / ALPACA_SECRET_KEY not set")
    broker = AlpacaBroker(PAPER_URL, key, secret)
    equity = float(broker.account().equity)
    assert equity > 0
    # Idempotent: reconcile to the currently-held book places no orders on a repeat run.
    targets = [TargetPosition(symbol=p.symbol, target_qty=int(p.qty)) for p in broker.positions()]
    assert reconcile(broker, targets) == []
