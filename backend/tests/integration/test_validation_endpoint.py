"""POST /api/v1/validate (integration, cache-aside): cache miss → ingest pipeline runs;
cache hit → adapter is NOT called; 422 on unknown strategy or insufficient data."""

from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from tests.fixtures.synthetic import builders

from app.data.models import PriceBar
from app.data.sources.base import DataSourceAdapter
from app.data.storage.memory import InMemoryPriceBarRepository
from app.data.storage.repository import PriceBarRepository
from app.dependencies import get_data_adapter, get_repository
from app.main import app

_BODY = {
    "symbol": "AAPL",
    "strategy": "sma",
    "start_date": "2024-01-01T00:00:00Z",
    "end_date": "2024-12-01T00:00:00Z",
}


class _FakeAdapter(DataSourceAdapter):
    source = "yfinance"
    adapter_version = "fake-1"

    def __init__(self, n: int = 300) -> None:
        self._n = n
        self.calls = 0

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        self.calls += 1
        return [
            bar
            for bar in builders.clean_series(symbol=symbol, n=self._n, start=start)
            if bar.timestamp_utc < end
        ]


class _BoomAdapter(DataSourceAdapter):
    """Adapter that fails if called — proves the cache-hit path doesn't hit the network."""

    source = "yfinance"
    adapter_version = "fake-boom"

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        raise AssertionError("adapter should not be called on cache hit")


def _client(adapter: DataSourceAdapter, repo: PriceBarRepository) -> TestClient:
    app.dependency_overrides[get_data_adapter] = lambda: adapter
    app.dependency_overrides[get_repository] = lambda: repo
    return TestClient(app)


@pytest.mark.parametrize(
    "strategy",
    [
        # Every catalog strategy must validate end-to-end via the catalog-driven grid
        # (ADR-010 §Consequences). The list of catalog names lives in catalog.py; if a
        # new one lands without the auto-generated grid producing enough valid configs,
        # this parametrize will surface it explicitly.
        "sma",
        "momentum",
        "mean_reversion",
        "rsi_mean_reversion",
        "donchian_breakout",
        "bollinger_bands",
        "macd_crossover",
        "vol_targeted_sma",
        "keltner_channel",
        "trend_filtered_mean_reversion",
        "triple_ma_alignment",
    ],
)
def test_validate_endpoint_on_cache_miss_ingests_then_validates(strategy: str) -> None:
    try:
        adapter, repo = _FakeAdapter(), InMemoryPriceBarRepository()
        response = _client(adapter, repo).post(
            "/api/v1/validate", json={**_BODY, "strategy": strategy}
        )
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["strategy_name"] == strategy
        assert 0.0 <= body["pbo"] <= 1.0
        assert "passed" in body
        assert "parameter_stability_score" in body
        # cache miss invoked the ingestion pipeline exactly once
        assert adapter.calls == 1
    finally:
        app.dependency_overrides.clear()


def test_validate_endpoint_on_cache_hit_does_not_call_adapter() -> None:
    try:
        repo = InMemoryPriceBarRepository()
        repo.save_bars(builders.clean_series(n=300))  # pre-warm the cache
        response = _client(_BoomAdapter(), repo).post("/api/v1/validate", json=_BODY)
        assert response.status_code == 200, response.text
    finally:
        app.dependency_overrides.clear()


def test_validate_endpoint_rejects_unknown_strategy() -> None:
    response = TestClient(app).post("/api/v1/validate", json={**_BODY, "strategy": "bogus"})
    assert response.status_code == 422


def test_validate_endpoint_rejects_insufficient_data() -> None:
    # Cache miss + adapter returns too few bars → quality gate fails OR frame too small;
    # either way the endpoint must reject with 422 (frame check is the backstop).
    try:
        response = _client(_FakeAdapter(n=10), InMemoryPriceBarRepository()).post(
            "/api/v1/validate", json=_BODY
        )
        assert response.status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_validate_endpoint_widens_a_narrower_cached_range() -> None:
    # FINDING-061: shares backtest.py's `_load_frame` cache-aside helper, which was fixed
    # to check range coverage, not just bar count, against exactly this scenario — an
    # earlier narrower ingest leaving > _MIN_BARS bars sitting inside a later, wider request.
    try:
        adapter = _FakeAdapter()
        repo = InMemoryPriceBarRepository()
        repo.save_bars(
            builders.clean_series(symbol="AAPL", n=60, start=datetime(2024, 9, 1, tzinfo=UTC))
        )
        response = _client(adapter, repo).post("/api/v1/validate", json=_BODY)
        assert response.status_code == 200, response.text
        # The narrower cached slice alone would have made the adapter unnecessary (>
        # _MIN_BARS already); a second call means the wider range was actually fetched.
        assert adapter.calls == 1
    finally:
        app.dependency_overrides.clear()


class _LateListingAdapter(_FakeAdapter):
    """A company listed on 2024-03-01, after the requested start."""

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        return super().fetch_price_bars(symbol, datetime(2024, 3, 1, tzinfo=UTC), end)


def test_the_answer_names_the_first_and_last_day_validated() -> None:
    repo = InMemoryPriceBarRepository()
    client = _client(_LateListingAdapter(), repo)
    try:
        response = client.post("/api/v1/validate", json=_BODY)
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    start, end = datetime(2024, 1, 1, tzinfo=UTC), datetime(2024, 12, 1, tzinfo=UTC)
    bars = repo.get_bars("AAPL", start, end, source="yfinance")
    answer = response.json()
    assert datetime.fromisoformat(answer["first_bar_utc"]) == bars[0].timestamp_utc
    assert datetime.fromisoformat(answer["last_bar_utc"]) == bars[-1].timestamp_utc
    assert answer["first_bar_utc"].startswith("2024-03-01")
    assert "passed" in answer
