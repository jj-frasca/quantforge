"""Month-end marks from registered funds' schedules of investments (ADR-474).

Value / shares is the price a fund used on its report date. A filing can hold a schedule for another
date and can print values in dollars or thousands, so a mark is admitted only when two independent
fund families agree within their rounding bands.
"""

import re
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from html import unescape
from html.parser import HTMLParser
from itertools import combinations
from statistics import median
from typing import Literal

MAX_RELATIVE_BAND = 0.005
# Funds may use the official or the consolidated close, which can differ by a cent.
TICK = 0.01
SAME_CLOSE = 0.0002
_NEIGHBOURS = 25
# Disjoint on purpose: a bond's value / par is near 1 (dollars) or 0.001 (thousands), in neither.
_DOLLARS = (3.0, 500.0)
_THOUSANDS = (0.003, 0.5)

_NUMBER = re.compile(r"^\$?\s*(\d[\d,]*(?:\.\d+)?)$")
_NAME = re.compile(r"[A-Za-z]{2}")
_CLASS = re.compile(
    r"\b(?:class|cl)\b\.?\s*['\"]?([a-z])\b['\"]?"  # Class B, Cl. B, CLASS'B'
    r"|['\"]([a-z])['\"]"  # "B"
    r"|-\s*([a-z])$"  # CORP-B
    r"|,\s+([a-z]) shares\b"  # , B Shares
)
_FOOTNOTE = re.compile(r"\((?!\s*class\b)[^)]*\)|[*\u2020\u2021]")
_PLACE = re.compile(r"/[a-z ]+$")
_DESCRIPTION = re.compile(r"\s(?:com|cap|non vtg|npv)\b(?!\s*,).*$")
_LEGAL = {
    "and",
    "inc",
    "incorporated",
    "corp",
    "corporation",
    "co",
    "company",
    "ltd",
    "limited",
    "plc",
}


@dataclass(frozen=True)
class Holding:
    name: str
    shares: float
    value: float


@dataclass(frozen=True)
class ImpliedPrice:
    price: float
    band: float


@dataclass(frozen=True)
class NportHolding:
    """``isin`` embeds a licensed CUSIP: use it to match rows in memory and never commit it."""

    name: str
    title: str
    isin: str | None
    implied: ImpliedPrice


@dataclass(frozen=True)
class NportReport:
    period: date
    series: str
    holdings: list[NportHolding]


MarkStatus = Literal["admitted", "single_family", "conflict", "missing"]


@dataclass(frozen=True)
class Mark:
    status: MarkStatus
    price: float | None = None
    band: float | None = None
    families: tuple[str, ...] = ()


class _Rows(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.rows: list[list[str]] = []
        self._open_rows: list[list[str]] = []
        self._open_cells: list[list[str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "tr":
            self._open_rows.append([])
        elif tag in ("td", "th"):
            self._open_cells.append([])
        elif tag == "br" and self._open_cells:
            self._open_cells[-1].append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self._open_cells:
            text = " ".join("".join(self._open_cells.pop()).split())
            if self._open_rows and text:
                self._open_rows[-1].append(text)
        elif tag == "tr" and self._open_rows:
            self.rows.append(self._open_rows.pop())

    def handle_data(self, data: str) -> None:
        if self._open_cells:
            self._open_cells[-1].append(data)


def parse_schedule(html: str) -> list[Holding]:
    """Every table row with one name and at least two positive numbers: first shares, last value."""
    parser = _Rows()
    parser.feed(html)
    holdings = []
    for row in parser.rows:
        names = [cell for cell in row if _NAME.search(cell)]
        numbers = [float(m[1].replace(",", "")) for cell in row if (m := _NUMBER.match(cell))]
        if len(names) == 1 and len(numbers) >= 2 and numbers[0] > 0 and numbers[-1] > 0:
            holdings.append(Holding(names[0], numbers[0], numbers[-1]))
    return holdings


def _nport_holding(item: ET.Element) -> NportHolding | None:
    def text(tag: str) -> str:
        return (item.findtext(f"{{*}}{tag}") or "").strip()

    wanted = {"assetCat": "EC", "payoffProfile": "Long", "units": "NS", "curCd": "USD"}
    if any(text(tag) != value for tag, value in wanted.items()):
        return None
    shares, value = float(text("balance")), float(text("valUSD"))
    if shares <= 0 or value <= 0:
        return None
    isin = item.find("{*}identifiers/{*}isin")
    return NportHolding(
        name=text("name"),
        title=text("title"),
        isin=None if isin is None else isin.get("value"),
        implied=ImpliedPrice(value / shares, 0.005 / shares),
    )


def parse_nport(raw: bytes) -> NportReport:
    """Long US-dollar common stock in one Form N-PORT-P document, with its own report date."""
    root = ET.fromstring(raw)
    reported = root.findtext(".//{*}repPdDate")
    if not reported:
        raise ValueError("N-PORT document has no report date")
    parsed = (_nport_holding(item) for item in root.iterfind(".//{*}invstOrSec"))
    return NportReport(
        period=date.fromisoformat(reported),
        series=(root.findtext(".//{*}seriesName") or "").strip(),
        holdings=[h for h in parsed if h is not None],
    )


def _unit(neighbourhood: Sequence[float]) -> float | None:
    middle = median(neighbourhood)
    if _DOLLARS[0] <= middle <= _DOLLARS[1]:
        return 1.0
    if _THOUSANDS[0] <= middle <= _THOUSANDS[1]:
        return 1000.0
    return None


def implied_prices(holdings: Sequence[Holding]) -> list[ImpliedPrice | None]:
    """Price and rounding band per holding, or None where the neighbouring rows fit no unit."""
    ratios = [h.value / h.shares for h in holdings]
    out: list[ImpliedPrice | None] = []
    for i, holding in enumerate(holdings):
        unit = _unit(ratios[max(0, i - _NEIGHBOURS) : i + _NEIGHBOURS + 1])
        if unit is None:
            out.append(None)
            continue
        price = ratios[i] * unit
        out.append(ImpliedPrice(price, (0.5 * unit + 0.5 * price) / holding.shares))
    return out


def values_agree(a: ImpliedPrice, b: ImpliedPrice) -> bool:
    return abs(a.price - b.price) <= (a.band + b.band + TICK) * (1 + 1e-9)


def _same_close(a: ImpliedPrice, b: ImpliedPrice) -> bool:
    # Filers that truncate stray just past the rounding band. That is not a second price.
    return values_agree(a, b) or abs(a.price - b.price) <= SAME_CLOSE * min(a.price, b.price)


def admit_mark(candidates: Sequence[tuple[str, ImpliedPrice]]) -> Mark:
    """The narrowest value that two fund families support, unless two such values disagree."""
    usable = [(f, p) for f, p in candidates if p.band <= MAX_RELATIVE_BAND * p.price]
    if not usable:
        return Mark("missing")
    supported = [(f, p) for f, p in usable if any(g != f and values_agree(p, q) for g, q in usable)]
    if not supported:
        return Mark("single_family", families=tuple(sorted({f for f, _ in usable})))
    families = tuple(sorted({f for f, _ in supported}))
    best = min((p for _, p in supported), key=lambda p: p.band)
    if not all(_same_close(p, q) for (_, p), (_, q) in combinations(supported, 2)):
        return Mark("conflict", families=families)
    return Mark("admitted", best.price, best.band, families)


def normalise_issuer(printed: str) -> tuple[str, str]:
    """(issuer, share class letter or "") without footnotes, descriptions or legal suffixes."""
    text = unescape(printed).lower().translate(str.maketrans("\u201c\u201d\u2019", '""\''))
    text = _FOOTNOTE.sub(" ", text).strip()
    found = _CLASS.search(text)
    letter = next((g for g in found.groups() if g), "") if found else ""
    text = _DESCRIPTION.sub("", _CLASS.sub(" ", text).rstrip())
    text = _PLACE.sub("", text).replace("&", " and ")
    words = re.sub(r"[^a-z0-9]+", " ", re.sub(r"[.']", "", text)).split()
    if words[:1] == ["the"]:
        words = words[1:]
    while len(words) > 1 and words[-1] in _LEGAL:
        words.pop()
    return " ".join(words), letter
