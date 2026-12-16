"""Tolerate Yahoo's not-yet-published newest close (ADR-468).

A separate module on purpose: ``yfinance.py`` and ``ohlcv.py`` are hash-pinned by the sealed
ADR-424 evaluator.
"""

import math
from datetime import datetime, timedelta

from app.data.models import PriceBar
from app.data.normalizers.ohlcv import OHLCVNormalizer, RawBar
from app.data.sources.retry import RetryPolicy
from app.data.sources.yfinance import Downloader, YFinanceAdapter

# Covers a holiday weekend. Older than this, a null close is a defect rather than a delay.
MAX_PENDING_AGE = timedelta(days=5)


def drop_pending_close(raw: list[RawBar], end: datetime) -> list[RawBar]:
    """Remove the last row only if it is recent and lacks nothing but its two closes."""
    if len(raw) < 2:
        return raw
    last = raw[-1]
    pending = (
        math.isnan(last.close)
        and math.isnan(last.adj_close)
        and all(math.isfinite(price) and price > 0 for price in (last.open, last.high, last.low))
        and end - last.timestamp <= MAX_PENDING_AGE
    )
    return raw[:-1] if pending else raw


class PendingCloseYFinanceAdapter(YFinanceAdapter):
    """YFinanceAdapter whose series ends one session earlier while the newest close is null."""

    def __init__(
        self,
        normalizer: OHLCVNormalizer | None = None,
        downloader: Downloader | None = None,
        retry: RetryPolicy | None = None,
    ) -> None:
        super().__init__(normalizer, downloader, retry)
        self.pending_symbols: set[str] = set()

    def _fetch_once(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        download = self._download

        def without_pending(symbol: str, start: datetime, end: datetime) -> list[RawBar]:
            raw = download(symbol, start, end)
            kept = drop_pending_close(raw, end)
            if len(kept) < len(raw):
                self.pending_symbols.add(symbol)
            return kept

        self._download = without_pending
        try:
            return super()._fetch_once(symbol, start, end)
        finally:
            self._download = download
