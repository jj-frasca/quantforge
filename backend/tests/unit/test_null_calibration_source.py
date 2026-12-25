"""The bootstrap null's source must not depend on Yahoo's newest, possibly unpublished, close."""

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pandas as pd
import pytest
from scripts import null_calibration

from app.data.normalizers.ohlcv import RawBar
from app.data.sources.yfinance import YFinanceAdapter

NAN = float("nan")
PENDING_SESSION = datetime(2026, 12, 31, 5, tzinfo=UTC)


def _source(now: datetime, *, published: bool) -> pd.DataFrame:
    def vendor(symbol: str, start: datetime, end: datetime) -> list[RawBar]:
        rows = []
        for age in range(40, -1, -1):
            stamp = PENDING_SESSION - timedelta(days=age)
            if stamp.weekday() >= 5 or not start <= stamp < end:
                continue
            close = 100.0 + age if age or published else NAN
            rows.append(RawBar(stamp, 100.0 + age, 102.0 + age, 98.0 + age, close, close, 1000))
        return rows

    with (
        patch.object(
            null_calibration,
            "YFinanceAdapter",
            lambda **_: YFinanceAdapter(downloader=vendor),
        ),
        patch.object(null_calibration, "datetime", wraps=datetime) as clock,
    ):
        clock.now.return_value = now
        return null_calibration._source_frame("SPY")


def test_unpublished_newest_close_does_not_stop_the_calibration() -> None:
    frame = _source(datetime(2027, 1, 1, 5, tzinfo=UTC), published=False)
    assert frame.index[-1] < pd.Timestamp(PENDING_SESSION)


@pytest.mark.parametrize("hour", [5, 14, 23])
def test_shards_started_either_side_of_publication_share_one_source(hour: int) -> None:
    first = _source(datetime(2027, 1, 1, 5, tzinfo=UTC), published=False)
    later = _source(datetime(2027, 1, 1, hour, tzinfo=UTC), published=True)
    pd.testing.assert_frame_equal(first, later)
