"""Offline endpoint diagnostic, never imported by the service. See Finding 061."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from datetime import UTC, datetime
from typing import Any
from unittest.mock import patch

import pandas as pd
from app.api.v1 import backtest, monte_carlo, validation
from app.data.models import PriceBar
from app.data.pipelines.ingestion import DataIngestionPipeline
from app.data.sources.base import DataSourceAdapter
from app.data.storage.memory import InMemoryPriceBarRepository
from app.data.storage.repository import PriceBarRepository
from app.dependencies import get_data_adapter, get_repository
from app.main import app
from app.research.frames import bars_to_frame
from fastapi import HTTPException
from fastapi.testclient import TestClient
from tests.fixtures.synthetic.builders import clean_series

START = datetime(2024, 1, 1, tzinfo=UTC)
END = datetime(2024, 12, 2, tzinfo=UTC)
ROUTES = ("backtest", "validate", "monte-carlo", "benchmark")
CASES = ("hit", "full", "empty", "short")


def series(symbol: str) -> list[PriceBar]:
    return clean_series(symbol=symbol, start=START, n=240)


class Feed(DataSourceAdapter):
    source = "yfinance"
    adapter_version = "invented"

    def __init__(self, mode: str) -> None:
        self.mode = mode
        self.calls: list[str] = []

    def fetch_price_bars(
        self, symbol: str, start: datetime, end: datetime
    ) -> list[PriceBar]:
        assert (start, end) == (START, END)
        self.calls.append(symbol)
        if self.mode == "empty":
            return []
        if self.mode == "short":
            return series(symbol)[40:200]
        return series(symbol)


def request(route: str, case: str) -> tuple[int, dict[str, Any]]:
    feed = Feed(case)
    repo = InMemoryPriceBarRepository()
    target = "SPY" if route == "benchmark" else "TEST"
    for symbol in ("TEST", "SPY"):
        bars = series(symbol)
        if symbol == target and case == "gap":
            bars = bars[:80] + bars[160:]
        elif symbol == target and case != "hit":
            bars = bars[40:200]
        repo.save_bars(bars + clean_series(symbol=symbol, start=END, n=1))
    body: dict[str, Any] = {
        "symbol": "TEST",
        "start_date": START.isoformat(),
        "end_date": END.isoformat(),
        "strategy": {"name": "sma", "fast": 5, "slow": 20},
    }
    if route == "validate":
        body["strategy"] = "sma"
    if route == "monte-carlo":
        body.update(n_paths=100, horizon_days=30, seed=42)
    path = "backtest" if route == "benchmark" else route
    with patch.dict(
        app.dependency_overrides,
        {get_data_adapter: lambda: feed, get_repository: lambda: repo},
    ):
        response = TestClient(app).post(f"/api/v1/{path}", json=body)
    assert feed.calls == ([] if case in ("hit", "gap") else [target])
    assert [r.passed for r in repo.quality_reports] == (
        [] if case in ("hit", "gap") else [case != "empty"]
    )
    return response.status_code, response.json()


def reviewed_load(
    symbol: str,
    start: datetime,
    end: datetime,
    adapter: DataSourceAdapter,
    repository: PriceBarRepository,
) -> pd.DataFrame:
    bars = repository.get_bars(symbol, start, end, source=adapter.source)
    if len(bars) < backtest._MIN_BARS or not backtest._covers_range(bars, start, end):
        result = DataIngestionPipeline(adapter, repository).ingest(symbol, start, end)
        if not result.stored:
            raise HTTPException(status_code=422, detail="refresh failed quality checks")
        bars = repository.get_bars(symbol, start, end, source=adapter.source)
        if len(bars) >= backtest._MIN_BARS and not backtest._covers_range(
            bars, start, end
        ):
            raise HTTPException(status_code=422, detail="incomplete requested range")
    return bars_to_frame(bars)


@contextmanager
def candidate() -> Iterator[None]:
    with ExitStack() as stack:
        for module in (backtest, validation, monte_carlo):
            stack.enter_context(patch.object(module, "_load_frame", reviewed_load))
        yield


def check() -> None:
    original = backtest._load_frame
    for route in ROUTES:
        for case in CASES:
            current, body = request(route, case)
            assert current == 200
            complete = case in ("hit", "full")
            if route in ("backtest", "benchmark"):
                assert body["benchmark_comparison"] is not None
                n = 240 if complete or route == "benchmark" else 160
                assert len(body["equity_curve"]) == n
            with candidate():
                code, data = request(route, case)
            if complete:
                assert code == 200 and body == data
            elif route == "benchmark":
                assert code == 200 and data == {**body, "benchmark_comparison": None}
            else:
                assert code == 422
                assert data == {
                    "detail": "refresh failed quality checks"
                    if case == "empty"
                    else "incomplete requested range"
                }
            print(route, case, current, code)
    with candidate():
        code, data = request("backtest", "gap")
        assert code == 200 and len(data["equity_curve"]) == 160
    for module in (backtest, validation, monte_carlo):
        assert vars(module)["_load_frame"] is original


if __name__ == "__main__":
    check()
