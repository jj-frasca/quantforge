"""End a Yahoo series at its last settled session (ADR-468, ADR-471).

A separate module on purpose: ``yfinance.py`` and ``ohlcv.py`` are hash-pinned by the sealed
ADR-424 evaluator.
"""

import math
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.data.models import PriceBar
from app.data.normalizers.ohlcv import OHLCVNormalizer, RawBar
from app.data.sources.retry import RetryPolicy
from app.data.sources.yfinance import Downloader, YFinanceAdapter

# Covers a holiday weekend. Older than this, a null close is a defect rather than a delay.
MAX_PENDING_AGE = timedelta(days=5)
NEW_YORK = ZoneInfo("America/New_York")
# The same cutoff the paper lane uses: 15 minutes after the regular close.
SETTLED = time(16, 15)


def is_unfinished(session: date, now: datetime) -> bool:
    """Whether ``session`` is today in New York and its closing price cannot be final yet."""
    local = now.astimezone(NEW_YORK)
    return session == local.date() and local.time() < SETTLED


def drop_unfinished_session(raw: list[RawBar], end: datetime) -> list[RawBar]:
    """Remove the last of several rows if the request was made before that session settled."""
    if len(raw) > 1 and is_unfinished(raw[-1].timestamp.astimezone(NEW_YORK).date(), end):
        return raw[:-1]
    return raw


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
    """YFinanceAdapter whose series ends at the newest session with a final, published close."""

    def __init__(
        self,
        normalizer: OHLCVNormalizer | None = None,
        downloader: Downloader | None = None,
        retry: RetryPolicy | None = None,
    ) -> None:
        super().__init__(normalizer, downloader, retry)
        self.pending_symbols: set[str] = set()
        self.unfinished_symbols: set[str] = set()

    def _fetch_once(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        download = self._download

        def settled_only(symbol: str, start: datetime, end: datetime) -> list[RawBar]:
            raw = download(symbol, start, end)
            finished = drop_unfinished_session(raw, end)
            if len(finished) < len(raw):
                self.unfinished_symbols.add(symbol)
            kept = drop_pending_close(finished, end)
            if len(kept) < len(finished):
                self.pending_symbols.add(symbol)
            return kept

        self._download = settled_only
        try:
            return super()._fetch_once(symbol, start, end)
        finally:
            self._download = download
