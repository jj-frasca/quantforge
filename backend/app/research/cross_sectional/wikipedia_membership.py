"""ADR-455 §1-2 (parsing per ADR-459): a pinned "List of S&P 500 companies" revision -> rows.

Rows are read between the "S&P 500 component stocks" heading and the first "Recent/Selected
changes" heading, with wikitext comments removed (they do not render). A ticker comes only from the symbol cell's ``NyseSymbol``, ``NasdaqSymbol`` or
``BZX link`` template. Unknown markup or an unrecognised token is kept as an ``UNPARSED:`` row with
a ``problem``. The link CIK and the cell CIK are both kept; a disagreement is a ``cik conflict``.
A page outside 490-510 data rows is refused.
"""

import hashlib
import re
from collections.abc import Mapping, Sequence

_SECTION_START = re.compile(r"==\s*S&P 500 component stocks\s*==", re.IGNORECASE)
_SECTION_END = re.compile(r"==\s*(Recent|Selected)", re.IGNORECASE)
_ROW_SEPARATOR = re.compile(r"\n\|-[^\n]*")
_SYMBOL = re.compile(r"\{\{\s*(NyseSymbol|NasdaqSymbol|BZX link)\s*\|\s*([^{}|]*?)\s*\}\}")
_TICKER = re.compile(r"[A-Z][A-Z0-9.\-]*")
_LINK_CIK = re.compile(r"[?&]CIK=(\d{10})(?=[&\s\]])")
_LINK = re.compile(r"\[https?://\S*browse-edgar\S*[^\]]*\]")
_CELL_SPLIT = re.compile(r"\|\||\n\|")
_DIGITS = re.compile(r"\d{10}")
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_NAME = re.compile(r"\[\[([^\]|]*)(?:\|([^\]]*))?\]\]")
MIN_TICKERS = 490
MAX_TICKERS = 510

Row = dict[str, str | None]


def _data_rows(body: str) -> list[str]:
    rows = []
    for chunk in _ROW_SEPARATOR.split(body):
        text = chunk.lstrip("\n")
        first = text.split("\n", 1)[0].lstrip()
        if first.startswith("|") and not first.startswith(("|}", "|+")):
            rows.append(text.lstrip())
    return rows


def _parse_row(row: str) -> Row:
    first_line, _, later_lines = row[1:].partition("\n")
    cell, _, first_rest = first_line.partition("||")
    cell = cell.strip()
    rest = first_rest + "\n" + later_lines
    match = _SYMBOL.fullmatch(cell)
    token = match.group(2) if match else None
    links = [_LINK_CIK.search(link) for link in _LINK.findall(rest)]
    link_ciks = {found.group(1) for found in links if found}
    cells = [c.strip() for c in _CELL_SPLIT.split(_LINK.sub("", rest))]
    cell_ciks = {c for c in cells if _DIGITS.fullmatch(c)}
    sources = link_ciks | cell_ciks
    if match is None:
        problem: str | None = "unknown symbol markup"
    elif token is None or not _TICKER.fullmatch(token):
        problem = "unrecognised ticker token"
    elif len(sources) > 1:
        problem = "cik conflict"
    else:
        problem = None
    unparsed = problem in ("unknown symbol markup", "unrecognised ticker token")
    name = _NAME.search(rest)
    return {
        "symbol": f"UNPARSED:{token if match else cell}" if unparsed else token,
        "cik": next(iter(sources)) if problem is None and sources else None,
        "name": (name.group(2) or name.group(1)).strip() if name else None,
        "problem": problem,
        "venue": match.group(1) if match else None,
        "token": token,
        "link_cik": ",".join(sorted(link_ciks)) or None,
        "cell_cik": ",".join(sorted(cell_ciks)) or None,
    }


def parse_snapshot(text: str) -> list[Row]:
    start = _SECTION_START.search(text)
    if start is None:
        raise ValueError("page has no S&P 500 component stocks section")
    end = _SECTION_END.search(text, start.end())
    body = text[start.end() : end.start() if end else len(text)]
    rows = [_parse_row(row) for row in _data_rows(_COMMENT.sub("", body))]
    symbols = [row["symbol"] for row in rows]
    if len(set(symbols)) != len(symbols):
        raise ValueError("snapshot has a duplicate ticker")
    if not MIN_TICKERS <= len(rows) <= MAX_TICKERS:
        raise ValueError(f"snapshot has {len(rows)} data rows, outside 490-510")
    return rows


def apply_overrides(
    rows: list[Row], *, revid: int, overrides: Sequence[Mapping[str, str | int]]
) -> list[Row]:
    """ADR-459 §5: each dated override names the year's pinned revision and exactly one row's
    raw symbol-cell token; it sets that row's ticker and CIK."""
    out = [dict(row) for row in rows]
    for override in overrides:
        if override["revid"] != revid:
            raise ValueError(f"override for {override['token']} names another revision")
        hits = [row for row in out if row["token"] == override["token"]]
        if len(hits) != 1:
            raise ValueError(f"override token {override['token']} matches {len(hits)} rows")
        hits[0].update(
            symbol=str(override["symbol"]),
            cik=str(override["cik"]),
            problem=None,
            override="dated override",
        )
    return out


def read_pinned(raw: bytes, sha256: str) -> list[Row]:
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError("page SHA-256 differs from the pinned value")
    return parse_snapshot(raw.decode("utf-8"))


def _normalise(name: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def resolve_ciks(
    rows: Sequence[Row],
    rows_2014: Sequence[Row],
    hand_map: Mapping[str, str],
) -> dict[str, tuple[str | None, str]]:
    """ADR-455 §5: the row's own CIK; else the 2014 snapshot's CIK for the same ticker if the
    names agree after removing case and punctuation; else the hand-recorded EDGAR match."""
    by_symbol_2014 = {row["symbol"]: row for row in rows_2014}
    resolved: dict[str, tuple[str | None, str]] = {}
    for row in rows:
        symbol = str(row["symbol"])
        later = by_symbol_2014.get(symbol)
        if row.get("problem"):
            resolved[symbol] = (None, str(row["problem"]))
        elif row.get("override"):
            resolved[symbol] = (row["cik"], "dated override")
        elif row["cik"]:
            resolved[symbol] = (row["cik"], "row")
        elif later and later["cik"] and _normalise(later["name"]) == _normalise(row["name"]):
            resolved[symbol] = (later["cik"], "2014 snapshot, same name")
        elif symbol in hand_map:
            resolved[symbol] = (hand_map[symbol], "hand map")
        else:
            resolved[symbol] = (None, "unresolved")
    return resolved
