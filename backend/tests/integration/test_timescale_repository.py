"""TimescaleDBPriceBarRepository (integration, needs Docker): round-trip, symbol+range
filtering, idempotent upsert, and quality-report persistence against real TimescaleDB."""

from datetime import UTC, datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker
from tests.fixtures.synthetic import builders

from app.data.models import DataQualityReport, PriceBar
from app.data.pipelines.ingestion import DataIngestionPipeline
from app.data.sources.base import DataSourceAdapter
from app.data.storage.orm import DataQualityReportORM
from app.data.storage.timescale import TimescaleDBPriceBarRepository

pytestmark = pytest.mark.integration

_START = datetime(2024, 1, 1, tzinfo=UTC)
_END = datetime(2024, 3, 1, tzinfo=UTC)


def test_save_and_get_bars_round_trip(session_factory: sessionmaker[Session]) -> None:
    repo = TimescaleDBPriceBarRepository(session_factory)
    bars = builders.clean_series(n=20)

    assert repo.save_bars(bars) == 20
    fetched = repo.get_bars("AAPL", _START, _END, source="yfinance")

    assert len(fetched) == 20
    assert [b.timestamp_utc for b in fetched] == sorted(b.timestamp_utc for b in fetched)
    assert fetched[0].close == bars[0].close  # Decimal preserved through NUMERIC


def test_get_bars_filters_by_symbol_and_half_open_range(
    session_factory: sessionmaker[Session],
) -> None:
    repo = TimescaleDBPriceBarRepository(session_factory)
    bars = builders.clean_series(n=10)
    repo.save_bars(bars)

    assert repo.get_bars("MSFT", _START, _END, source="yfinance") == []  # wrong symbol
    # range ending exactly at the first bar excludes it (half-open)
    assert (
        repo.get_bars(
            "AAPL",
            datetime(2023, 1, 1, tzinfo=UTC),
            bars[0].timestamp_utc,
            source="yfinance",
        )
        == []
    )


def test_get_bars_treats_equivalent_timezone_offsets_as_the_same_range(
    session_factory: sessionmaker[Session],
) -> None:
    repo = TimescaleDBPriceBarRepository(session_factory)
    bars = builders.clean_series(n=10)
    repo.save_bars(bars)
    offset = timezone(timedelta(hours=-5))

    utc = repo.get_bars("AAPL", bars[2].timestamp_utc, bars[7].timestamp_utc, source="yfinance")
    shifted = repo.get_bars(
        "AAPL",
        bars[2].timestamp_utc.astimezone(offset),
        bars[7].timestamp_utc.astimezone(offset),
        source="yfinance",
    )

    assert shifted == utc == bars[2:7]


def test_get_bars_filters_by_source(session_factory: sessionmaker[Session]) -> None:
    repo = TimescaleDBPriceBarRepository(session_factory)
    yfinance = builders.clean_series(n=5)
    alpaca = [bar.model_copy(update={"source": "alpaca"}) for bar in yfinance]
    repo.save_bars([*yfinance, *alpaca])

    out = repo.get_bars("AAPL", _START, _END, source="alpaca")

    assert out == alpaca


def test_save_bars_is_idempotent(session_factory: sessionmaker[Session]) -> None:
    repo = TimescaleDBPriceBarRepository(session_factory)
    bars = builders.clean_series(n=10)
    repo.save_bars(bars)
    repo.save_bars(bars)  # merge upserts on (symbol, timestamp_utc, source)
    assert len(repo.get_bars("AAPL", _START, _END, source="yfinance")) == 10


def test_save_quality_report_persists(session_factory: sessionmaker[Session]) -> None:
    repo = TimescaleDBPriceBarRepository(session_factory)
    report = DataQualityReport(
        symbol="AAPL", source="alpaca", checked_at=datetime(2024, 1, 2, tzinfo=UTC)
    )
    repo.save_quality_report(report)
    with session_factory() as session:
        row = session.execute(select(DataQualityReportORM)).scalar_one()
        count = session.execute(select(func.count()).select_from(DataQualityReportORM)).scalar_one()
    assert count == 1
    assert row.id == report.id
    assert row.source == "alpaca"


def test_a_later_ingest_fetches_the_stored_days_again(
    session_factory: sessionmaker[Session],
) -> None:
    # ADR-602, against the real store: the search for stored days uses very wide dates.
    class _Vendor(DataSourceAdapter):
        source = "yfinance"
        adapter_version = "test-1"

        def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
            return [b for b in builders.clean_series(n=300) if start <= b.timestamp_utc < end]

    repo = TimescaleDBPriceBarRepository(session_factory)
    pipeline = DataIngestionPipeline(_Vendor(), repo)
    pipeline.ingest("AAPL", _START, _END)
    pipeline.ingest("AAPL", datetime(2024, 9, 2, tzinfo=UTC), datetime(2024, 11, 1, tzinfo=UTC))

    stored = repo.get_bars("AAPL", _START, datetime(2024, 11, 1, tzinfo=UTC), source="yfinance")
    assert [bar.timestamp_utc for bar in stored] == [
        bar.timestamp_utc
        for bar in builders.clean_series(n=300)
        if bar.timestamp_utc < datetime(2024, 11, 1, tzinfo=UTC)
    ]
