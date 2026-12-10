"""ADR-455 §1-2: a pinned "List of S&P 500 companies" revision -> membership rows.

Rows are read between the "S&P 500 component stocks" heading and the first "Recent/Selected
changes" heading. The ticker is the ``{{NyseSymbol|X}}`` or ``{{NasdaqSymbol|X}}`` template and
the CIK is any 10-digit number in the row. The company name (the first wiki link after the
ticker) is kept for ADR-455 §5's name check. A page outside 490-510 distinct tickers is refused.
"""

import hashlib
import re
from collections.abc import Mapping

_SECTION_START = re.compile(r"==\s*S&P 500 component stocks\s*==", re.IGNORECASE)
_SECTION_END = re.compile(r"==\s*(Recent|Selected)", re.IGNORECASE)
_TICKER = re.compile(r"\{\{\s*(?:NyseSymbol|NasdaqSymbol)\s*\|\s*([A-Z][A-Z0-9.\-]*)\s*\}\}")
_CIK = re.compile(r"\b(\d{10})\b")
_NAME = re.compile(r"\[\[([^\]|]*)(?:\|([^\]]*))?\]\]")
MIN_TICKERS = 490
MAX_TICKERS = 510


def parse_snapshot(text: str) -> list[dict[str, str | None]]:
    start = _SECTION_START.search(text)
    if start is None:
        raise ValueError("page has no S&P 500 component stocks section")
    end = _SECTION_END.search(text, start.end())
    body = text[start.end() : end.start() if end else len(text)]
    rows: list[dict[str, str | None]] = []
    for row in re.split(r"\n\|-", body):
        ticker = _TICKER.search(row)
        if ticker is None:
            continue
        cik = _CIK.search(row)
        name = _NAME.search(row, ticker.end())
        rows.append(
            {
                "symbol": ticker.group(1),
                "cik": cik.group(1) if cik else None,
                "name": (name.group(2) or name.group(1)).strip() if name else None,
            }
        )
    symbols = [row["symbol"] for row in rows]
    if len(set(symbols)) != len(symbols):
        raise ValueError("snapshot has a duplicate ticker")
    if not MIN_TICKERS <= len(symbols) <= MAX_TICKERS:
        raise ValueError(f"snapshot has {len(symbols)} distinct tickers, outside 490-510")
    return rows


def read_pinned(raw: bytes, sha256: str) -> list[dict[str, str | None]]:
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError("page SHA-256 differs from the pinned value")
    return parse_snapshot(raw.decode("utf-8"))


def _normalise(name: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def resolve_ciks(
    rows: list[dict[str, str | None]],
    rows_2014: list[dict[str, str | None]],
    hand_map: Mapping[str, str],
) -> dict[str, tuple[str | None, str]]:
    """ADR-455 §5: the row's own CIK; else the 2014 snapshot's CIK for the same ticker if the
    names agree after removing case and punctuation; else the hand-recorded EDGAR match."""
    by_symbol_2014 = {row["symbol"]: row for row in rows_2014}
    resolved: dict[str, tuple[str | None, str]] = {}
    for row in rows:
        symbol = str(row["symbol"])
        later = by_symbol_2014.get(symbol)
        if row["cik"]:
            resolved[symbol] = (row["cik"], "row")
        elif later and later["cik"] and _normalise(later["name"]) == _normalise(row["name"]):
            resolved[symbol] = (later["cik"], "2014 snapshot, same name")
        elif symbol in hand_map:
            resolved[symbol] = (hand_map[symbol], "hand map")
        else:
            resolved[symbol] = (None, "unresolved")
    return resolved
