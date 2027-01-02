"""DataIngestionPipeline (integration): a clean series ingests end-to-end and is queryable back; a failing quality gate blocks storage but still persists the report."""

from datetime import UTC, datetime

import pytest
from tests.fixtures.synthetic import builders

from app.data.models import PriceBar
from app.data.pipelines.ingestion import DataIngestionPipeline
from app.data.sources.base import DataSourceAdapter
from app.data.storage.memory import InMemoryPriceBarRepository

_START = datetime(2024, 1, 1, tzinfo=UTC)
_END = datetime(2024, 3, 1, tzinfo=UTC)


class _SeriesAdapter(DataSourceAdapter):
    source = "yfinance"
    adapter_version = "test-1"

    def __init__(self, bars: list[PriceBar]) -> None:
        self._bars = bars

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        return self._bars


class _FailIfCalledAdapter(DataSourceAdapter):
    source = "yfinance"
    adapter_version = "test-1"

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        raise AssertionError("invalid range reached the adapter")


def test_pipeline_ingests_clean_series_end_to_end() -> None:
    repo = InMemoryPriceBarRepository()
    pipeline = DataIngestionPipeline(_SeriesAdapter(builders.clean_series(n=30)), repo)

    result = pipeline.ingest("AAPL", _START, _END)

    assert result.stored is True
    assert result.bars_ingested == 30
    assert result.quality_report.passed is True
    # query back via the mandatory (symbol + range) pattern
    assert len(repo.get_bars("AAPL", _START, _END, source="yfinance")) == 30
    assert len(repo.quality_reports) == 1


def test_pipeline_result_symbol_matches_the_normalized_quality_report_symbol() -> None:
    # FINDING-054/ADR-126: DataQualityEngine.check() normalizes (strip+upper) internally and
    # stamps that onto DataQualityReport.symbol, but IngestionResult.symbol carried the raw,
    # unnormalized input — for a lowercase/whitespace request, the two symbol fields on one
    # response disagreed in case, and neither matched what GET /bars (which normalizes its own
    # response) would echo back for the same symbol.
    repo = InMemoryPriceBarRepository()
    pipeline = DataIngestionPipeline(_SeriesAdapter(builders.clean_series(n=30)), repo)

    result = pipeline.ingest("  aapl  ", _START, _END)

    assert result.symbol == "AAPL"
    assert result.symbol == result.quality_report.symbol


def test_pipeline_blocks_storage_when_quality_gate_fails() -> None:
    repo = InMemoryPriceBarRepository()
    pipeline = DataIngestionPipeline(_SeriesAdapter([]), repo)  # empty -> insufficient_data error

    result = pipeline.ingest("AAPL", _START, _END)

    assert result.stored is False
    assert result.quality_report.passed is False
    assert repo.get_bars("AAPL", _START, _END, source="yfinance") == []
    # the report is still persisted even though the bars are not
    assert len(repo.quality_reports) == 1


def test_pipeline_blocks_mislabeled_adapter_series() -> None:
    repo = InMemoryPriceBarRepository()
    pipeline = DataIngestionPipeline(_SeriesAdapter(builders.clean_series(symbol="AAPL")), repo)

    result = pipeline.ingest("MSFT", _START, _END)

    assert result.stored is False
    assert result.quality_report.passed is False
    assert {issue.check for issue in result.quality_report.issues} == {"symbol_mismatch"}
    assert repo.get_bars("AAPL", _START, _END, source="yfinance") == []
    assert len(repo.quality_reports) == 1


def test_pipeline_blocks_duplicate_calendar_rows() -> None:
    bars = builders.clean_series(symbol="AAPL")
    bars[1] = bars[1].model_copy(update={"timestamp_utc": bars[0].timestamp_utc})
    repo = InMemoryPriceBarRepository()
    pipeline = DataIngestionPipeline(_SeriesAdapter(bars), repo)

    result = pipeline.ingest("AAPL", _START, _END)

    assert result.stored is False
    assert {issue.check for issue in result.quality_report.issues} == {"duplicate_timestamp"}
    assert repo.get_bars("AAPL", _START, _END, source="yfinance") == []
    assert len(repo.quality_reports) == 1


def test_pipeline_blocks_bars_from_a_different_source_than_adapter() -> None:
    bars = [
        bar.model_copy(update={"source": "alpaca"}) for bar in builders.clean_series(symbol="AAPL")
    ]
    repo = InMemoryPriceBarRepository()
    pipeline = DataIngestionPipeline(_SeriesAdapter(bars), repo)

    result = pipeline.ingest("AAPL", _START, _END)

    assert result.stored is False
    assert {issue.check for issue in result.quality_report.issues} == {"source_mismatch"}
    assert repo.get_bars("AAPL", _START, _END, source="yfinance") == []
    assert len(repo.quality_reports) == 1


def test_pipeline_blocks_bars_outside_requested_half_open_range() -> None:
    bars = builders.clean_series(symbol="AAPL")
    bars[0] = bars[0].model_copy(update={"timestamp_utc": datetime(2023, 12, 31, tzinfo=UTC)})
    bars[-1] = bars[-1].model_copy(update={"timestamp_utc": _END})
    repo = InMemoryPriceBarRepository()
    pipeline = DataIngestionPipeline(_SeriesAdapter(bars), repo)

    result = pipeline.ingest("AAPL", _START, _END)

    assert result.stored is False
    assert {issue.check for issue in result.quality_report.issues} == {"range_mismatch"}
    assert repo.get_bars("AAPL", datetime(2023, 1, 1, tzinfo=UTC), _END, source="yfinance") == []
    assert len(repo.quality_reports) == 1


@pytest.mark.parametrize(
    ("start", "end", "message"),
    [
        (datetime(2024, 1, 1), _END, "timezone-aware"),
        (_START, datetime(2024, 3, 1), "timezone-aware"),
        (_START, _START, "start must be before end"),
        (_END, _START, "start must be before end"),
    ],
)
def test_pipeline_rejects_invalid_request_range_before_adapter_access(
    start: datetime, end: datetime, message: str
) -> None:
    repo = InMemoryPriceBarRepository()
    pipeline = DataIngestionPipeline(_FailIfCalledAdapter(), repo)

    with pytest.raises(ValueError, match=message):
        pipeline.ingest("AAPL", start, end)

    assert repo.quality_reports == []


class _VendorAdapter(DataSourceAdapter):
    """A vendor whose whole history moves to a new basis when a split is announced."""

    source = "yfinance"
    adapter_version = "test-1"

    def __init__(self, bars: list[PriceBar]) -> None:
        self._bars = bars
        self.divisor = 1
        self.requests: list[tuple[datetime, datetime]] = []

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        self.requests.append((start, end))
        return [
            bar.model_copy(
                update={
                    field: getattr(bar, field) / self.divisor
                    for field in ("open", "high", "low", "close")
                }
            )
            for bar in self._bars
            if start <= bar.timestamp_utc < end
        ]


def _vendor() -> _VendorAdapter:
    return _VendorAdapter(builders.clean_series(n=300, start=_START))


def _stored(repo: InMemoryPriceBarRepository) -> list[PriceBar]:
    return repo.get_bars("AAPL", _START, datetime(2026, 1, 1, tzinfo=UTC), source="yfinance")


@pytest.mark.parametrize("later_first", [False, True])
def test_two_separate_ingests_leave_no_hole_between_them(later_first: bool) -> None:
    # ADR-602: a hole passes the loader's first-and-last-bar check, and a backtest then reads
    # the months between its two edges as the return of one day.
    repo, vendor = InMemoryPriceBarRepository(), _vendor()
    pipeline = DataIngestionPipeline(vendor, repo)
    ranges = [
        (_START, _END),
        (datetime(2024, 9, 2, tzinfo=UTC), datetime(2024, 11, 1, tzinfo=UTC)),
    ]

    for start, end in reversed(ranges) if later_first else ranges:
        pipeline.ingest("AAPL", start, end)

    expected = [
        bar.timestamp_utc
        for bar in vendor._bars
        if bar.timestamp_utc < datetime(2024, 11, 1, tzinfo=UTC)
    ]
    assert [bar.timestamp_utc for bar in _stored(repo)] == expected


def test_an_ingest_after_a_split_moves_the_stored_prices_to_the_new_basis() -> None:
    repo, vendor = InMemoryPriceBarRepository(), _vendor()
    pipeline = DataIngestionPipeline(vendor, repo)
    pipeline.ingest("AAPL", _START, _END)
    vendor.divisor = 4

    pipeline.ingest("AAPL", _END, datetime(2024, 6, 3, tzinfo=UTC))

    by_day = {bar.timestamp_utc: bar.close for bar in vendor._bars}
    assert all(bar.close == by_day[bar.timestamp_utc] / 4 for bar in _stored(repo))


def test_an_ingest_does_not_widen_to_another_source_or_symbol() -> None:
    repo, vendor = InMemoryPriceBarRepository(), _vendor()
    older = builders.clean_series(n=30, start=datetime(2020, 1, 1, tzinfo=UTC))
    repo.save_bars([bar.model_copy(update={"source": "alpaca"}) for bar in older])
    repo.save_bars([bar.model_copy(update={"symbol": "MSFT"}) for bar in older])

    DataIngestionPipeline(vendor, repo).ingest("AAPL", _START, _END)

    assert vendor.requests == [(_START, _END)]


def test_an_ingest_that_already_covers_the_stored_prices_is_not_widened() -> None:
    repo, vendor = InMemoryPriceBarRepository(), _vendor()
    pipeline = DataIngestionPipeline(vendor, repo)
    wide_end = datetime(2024, 12, 2, tzinfo=UTC)
    pipeline.ingest("AAPL", datetime(2024, 2, 1, tzinfo=UTC), _END)

    pipeline.ingest("  aapl ", _START, wide_end)

    assert vendor.requests[-1] == (_START, wide_end)
