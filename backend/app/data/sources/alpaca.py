import re
from collections.abc import Callable
from datetime import UTC, datetime, time
from math import isfinite
from typing import Any, ClassVar
from zoneinfo import ZoneInfo

from app.data.models.price_bar import PriceBar
from app.data.models.types import Source
from app.data.normalizers.ohlcv import OHLCVNormalizer, RawBar
from app.data.sources.base import DataSourceAdapter

BarFetcher = Callable[[str, datetime, datetime], list[dict[str, Any]]]

_DATA_URL = "https://data.alpaca.markets/v2/stocks/{symbol}/bars"


class AlpacaDataAdapter(DataSourceAdapter):
    """Alpaca daily-bar data adapter (ADR-019). Chosen for cloud reliability — yfinance is flaky
    from cloud IPs, and Alpaca's free tier is designed for programmatic access.

    Bars are requested split/dividend-adjusted (``adjustment=all``); we set ``close == adj_close``
    since Alpaca returns the already-adjusted series (returns-based backtests want adjusted prices).
    The network/pagination glue is isolated in ``_fetch_bars`` (injectable) so mapping +
    normalization are unit-testable without the network — same pattern as YFinanceAdapter.
    """

    source: ClassVar[Source] = "alpaca"
    adapter_version: ClassVar[str] = "alpaca-data-v2"

    def __init__(
        self,
        api_key: str,
        secret_key: str,
        normalizer: OHLCVNormalizer | None = None,
        fetcher: BarFetcher | None = None,
    ) -> None:
        self._api_key = api_key
        self._secret_key = secret_key
        self._normalizer = normalizer or OHLCVNormalizer()
        self._fetch = fetcher or self._fetch_bars

    def fetch_price_bars(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        try:
            raw_bars = self._fetch(symbol, start, end)
            raw = [_daily_bar(bar) for bar in raw_bars]
            bars = self._normalizer.normalize(raw, symbol, self.source)
        except (ValueError, KeyError, OSError):
            raise  # already the kinds the resilient hunt handles
        except Exception as exc:
            # Normalize ANY vendor-specific fetch OR parse error into OSError, same guard as
            # YFinanceAdapter._fetch_once (FINDING-056/ADR-128) — this adapter's own docstring
            # already claimed this pattern but never actually implemented it.
            raise OSError(
                f"Alpaca fetch failed for {symbol!r}: {type(exc).__name__}: {exc}"
            ) from exc
        # Alpaca's `end` query param is documented as inclusive (unlike yfinance's), and
        # `_fetch_bars` sends only the date portion, so a real response can include a bar dated ON
        # `end` (FINDING-055/ADR-127). Enforce the half-open [start, end) contract this method
        # promises (base.py) here, regardless of what the vendor actually returns.
        return [b for b in bars if start <= b.timestamp_utc < end]

    def _fetch_bars(  # pragma: no cover - network/pagination glue, exercised by the live test
        self, symbol: str, start: datetime, end: datetime
    ) -> list[dict[str, Any]]:
        import json
        import urllib.parse
        import urllib.request

        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args: Any, **kwargs: Any) -> None:
                return None

        opener = urllib.request.build_opener(NoRedirect())
        headers = {"APCA-API-KEY-ID": self._api_key, "APCA-API-SECRET-KEY": self._secret_key}
        bars: list[dict[str, Any]] = []
        page_token: str | None = None
        while True:
            params = {
                "timeframe": "1Day",
                "start": start.date().isoformat(),
                "end": end.date().isoformat(),
                "adjustment": "all",
                "feed": "iex",  # free-tier feed; the default (sip) is paid -> 403 on a free account
                "limit": "10000",
            }
            if page_token:
                params["page_token"] = page_token
            url = _DATA_URL.format(symbol=symbol) + "?" + urllib.parse.urlencode(params)
            request = urllib.request.Request(url, headers=headers)
            with opener.open(request, timeout=30) as response:
                payload: dict[str, Any] = json.load(response)
            if payload.get("symbol") != symbol:
                raise ValueError("Alpaca response symbol mismatch")
            batch = payload.get("bars")
            if not isinstance(batch, list):
                raise ValueError("Invalid Alpaca bar page")
            bars.extend(batch)
            page_token = payload.get("next_page_token")
            if not page_token:
                return bars


def _daily_bar(bar: dict[str, Any]) -> RawBar:
    """Reject malformed vendor data before lossy coercion or OHLC repair."""
    prices = [bar[k] for k in ("o", "h", "l", "c")]
    if any(type(p) not in (int, float) or not isfinite(p) or p <= 0 for p in prices):
        raise ValueError("Invalid Alpaca price")
    opening, high, low, close = prices
    if not (low <= opening <= high and low <= close <= high):
        raise ValueError("Inconsistent Alpaca high/low")
    for key in ("v", "n"):
        if type(bar[key]) is not int or bar[key] <= 0:
            raise ValueError("Alpaca daily bar requires positive integer volume and trades")
    return RawBar(
        timestamp=_parse_ts(bar["t"]),
        open=opening,
        high=high,
        low=low,
        close=close,
        adj_close=close,
        volume=bar["v"],
    )


def _parse_ts(raw: str) -> datetime:
    # datetime.fromisoformat otherwise truncates fractional digits past microseconds.
    if not isinstance(raw, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.0+)?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)", raw
    ):
        raise ValueError("Alpaca daily timestamp requires an explicit timezone and whole seconds")
    stamp = datetime.fromisoformat(raw).astimezone(UTC)
    if stamp.astimezone(ZoneInfo("America/New_York")).time() != time():
        raise ValueError("Alpaca daily timestamp must label New York midnight")
    return stamp
