"""Is Yahoo serving a given session's close yet? (ADR-468)

Usage: PYTHONPATH=. uv run python scripts/vendor_close_ready.py YYYY-MM-DD

Run before any one-shot evaluation whose last session is YYYY-MM-DD. Exit 0 means every probe has
a close and adjusted close for that session. It never says READY before 09:30 New York the next
day, because Yahoo can serve a close that evening and then withdraw it (ADR-472). It probes ETFs
only and prints no prices, so it reveals nothing about a sealed cohort. READY is evidence about the
probes, not a guarantee for every cohort member.
"""

import math
import sys
from datetime import UTC, date, datetime, time, timedelta

from app.data.normalizers.ohlcv import RawBar
from app.data.sources.yfinance import Downloader, YFinanceAdapter
from app.data.sources.yfinance_pending_close import NEW_YORK, is_unfinished

PROBES = ("SPY", "QQQ", "IWM", "DIA", "XLF", "XLE")
NEXT_MORNING = time(9, 30)


def is_overnight(session: date, now: datetime) -> bool:
    """Whether it is still before 09:30 New York on the day after ``session``."""
    return now < datetime.combine(session + timedelta(days=1), NEXT_MORNING, NEW_YORK)


def close_state(rows: list[RawBar], session: date) -> str:
    row = next((r for r in rows if r.timestamp.date() == session), None)
    if row is None:
        return "absent"
    usable = all(math.isfinite(p) and p > 0 for p in (row.close, row.adj_close))
    return "published" if usable else "pending"


def main(argv: list[str], download: Downloader | None = None, now: datetime | None = None) -> int:
    session = date.fromisoformat(argv[0])
    fetch = download or YFinanceAdapter()._download_yf
    start = datetime.combine(session - timedelta(days=7), time(), UTC)
    end = datetime.combine(session + timedelta(days=1), time(), UTC)
    now = now or datetime.now(UTC)
    ready = not is_overnight(session, now)
    print(f"session {session} checked at {now:%Y-%m-%dT%H:%M}Z")
    if is_unfinished(session, now):
        print("session still open")
    if not ready:
        print("a close served before 09:30 New York the next day may still be withdrawn")
    for symbol in PROBES:
        try:
            state = close_state(fetch(symbol, start, end), session)
        except Exception as exc:
            state = f"error {type(exc).__name__}"
        ready = ready and state == "published"
        print(f"{symbol} {state}")
    print("READY" if ready else "NOT READY")
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
