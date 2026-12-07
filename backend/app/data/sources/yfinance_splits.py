"""Split-aware yfinance fetch for the fundamental sweep (ADR-429).

A separate module on purpose: ``yfinance.py`` and ``ohlcv.py`` are hash-pinned by the sealed
ADR-424 evaluator, so the split events ride beside the canonical bars here instead of on
``RawBar``. One download yields both; the vendor-error guard mirrors ``YFinanceAdapter``.
"""

import math
from collections.abc import Callable
from datetime import UTC, date, datetime

from app.data.models import PriceBar, Source
from app.data.normalizers.ohlcv import OHLCVNormalizer, RawBar
from app.data.sources.retry import Retrier, RetryPolicy

SplitEvent = tuple[date, float]
SplitDownloader = Callable[[str, datetime, datetime], tuple[list[RawBar], list[SplitEvent]]]


class SplitAwareYFinanceAdapter:
    """yfinance bars plus vendor split events (ex-date, new/old ratio) from ONE download."""

    source: Source = "yfinance"

    def __init__(
        self,
        normalizer: OHLCVNormalizer | None = None,
        downloader: SplitDownloader | None = None,
        retry: RetryPolicy | None = None,
    ) -> None:
        self._normalizer = normalizer or OHLCVNormalizer()
        self._download = downloader or self._download_yf
        self._retrier = Retrier(retry or RetryPolicy())

    def fetch_bars_and_splits(
        self, symbol: str, start: datetime, end: datetime
    ) -> tuple[list[PriceBar], list[SplitEvent]]:
        return self._retrier.call(lambda: self._fetch_once(symbol, start, end))

    def _fetch_once(
        self, symbol: str, start: datetime, end: datetime
    ) -> tuple[list[PriceBar], list[SplitEvent]]:
        try:
            raw, splits = self._download(symbol, start, end)
            for _, ratio in splits:
                if not math.isfinite(ratio) or ratio <= 0:
                    raise ValueError(f"invalid vendor split ratio {ratio!r}")
            return self._normalizer.normalize(raw, symbol, self.source), splits
        except (ValueError, KeyError, OSError):
            raise  # data verdicts / network errors the sweep already handles
        except Exception as exc:
            raise OSError(
                f"yfinance fetch failed for {symbol!r}: {type(exc).__name__}: {exc}"
            ) from exc

    def _download_yf(
        self, symbol: str, start: datetime, end: datetime
    ) -> tuple[list[RawBar], list[SplitEvent]]:  # pragma: no cover - network glue, live only
        import yfinance as yf  # type: ignore[import-untyped]

        frame = yf.Ticker(symbol).history(start=start, end=end, auto_adjust=False, actions=True)
        raw: list[RawBar] = []
        splits: list[SplitEvent] = []
        for index, row in frame.iterrows():
            ts = index.to_pydatetime()
            ts = ts.replace(tzinfo=UTC) if ts.tzinfo is None else ts.astimezone(UTC)
            raw.append(
                RawBar(
                    timestamp=ts,
                    open=float(row["Open"]),
                    high=float(row["High"]),
                    low=float(row["Low"]),
                    close=float(row["Close"]),
                    adj_close=float(row["Adj Close"]),
                    volume=int(row["Volume"]),
                )
            )
            ratio = float(row.get("Stock Splits", 0.0))
            if ratio != 0.0:
                splits.append((ts.date(), ratio))
        return raw, splits
