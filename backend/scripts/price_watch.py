"""Compare each page's target price with the last close.

Research only: no order and no signal. A target is the price that earned 10 % a year in the page's
base case on the page's date, so read new filings before trusting it. From backend/:
    PYTHONPATH=. uv run python scripts/price_watch.py

REACHED  fell to the target since the page was written
below    was already at or under the target on the page's date
moved    rose or fell 15 % or more since the page
CHECK    the page's price is not near any close of the week before it: a split, or a wrong price
NO PRICE no close in the last five days on which others traded
"""

import json
from collections import Counter
from collections.abc import Mapping
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

import pandas as pd

from app.research.equity.shortlist import Entry, read_entries

EQUITY = Path(__file__).resolve().parents[2] / "docs/equity"
ORDER = ("REACHED", "below", "moved", "CHECK", "NO PRICE")
FAR = 0.15
SAME_PRICE = 0.03
WEEK = timedelta(days=7)
# Pages that value another share class than the one in their symbol.
PRICED_AS = {"HEI": "HEI-A"}
RECENT = 5


class Look(NamedTuple):
    status: str
    last: float
    change: float


def price_day(entry: Entry, root: Path = EQUITY) -> date:
    """The day of the page's price, which can be earlier than the page."""
    saved = json.loads((root / entry.folder / "inputs.json").read_text())
    return date.fromisoformat(saved["price_date"])


def look(entry: Entry, priced: date, closes: pd.Series) -> Look:
    if closes.iloc[-RECENT:].dropna().empty:
        return Look("NO PRICE", float("nan"), float("nan"))
    known = closes.dropna()
    last = float(known.iloc[-1])
    change = last / entry.price - 1.0
    day = pd.Timestamp(priced)
    week = known[(known.index > day - WEEK) & (known.index <= day)]
    if not ((week / entry.price - 1.0).abs() <= SAME_PRICE).any():
        return Look("CHECK", last, change)
    if last <= entry.ceiling:
        return Look("REACHED" if entry.price > entry.ceiling else "below", last, change)
    return Look("moved" if abs(change) >= FAR else "", last, change)


def report(priced: Mapping[Entry, date], closes: pd.DataFrame) -> None:
    seen = [
        (entry, look(entry, day, closes.get(entry.symbol, pd.Series())))
        for entry, day in priced.items()
    ]
    count = Counter(found.status for _, found in seen)
    for status in ORDER:
        rows = [(entry, found) for entry, found in seen if found.status == status]
        for entry, found in sorted(rows, key=lambda row: row[1].change):
            print(
                f"{status:8} {entry.symbol:6} last {found.last:9.2f}  target {entry.ceiling:9.2f}  "
                f"page {entry.price:9.2f}  {found.change:+7.1%}  {entry.folder[-10:]}  {entry.view}"
            )
    parts = ", ".join(f"{count[status]} {status}" for status in ORDER)
    print(f"{len(seen)} companies: {parts}")


def download(symbols: list[str], start: date) -> pd.DataFrame:
    import yfinance as yf  # type: ignore[import-untyped]

    names = {symbol: PRICED_AS.get(symbol, symbol.replace(".", "-")) for symbol in symbols}
    closes: pd.DataFrame = yf.download(
        list(names.values()), start=start.isoformat(), auto_adjust=False, progress=False
    )["Close"]
    return closes.rename(columns={yahoo: symbol for symbol, yahoo in names.items()})


def main() -> None:
    priced = {entry: price_day(entry) for entry in read_entries(EQUITY)}
    report(priced, download([entry.symbol for entry in priced], min(priced.values()) - WEEK))


if __name__ == "__main__":
    main()
