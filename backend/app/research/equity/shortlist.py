"""A short list of dossiers that pass in the base case and one added stress test (ADR-495)."""

import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple

MIN_BASE = 0.10
MIN_STRESS = -0.10
_FOLDER = re.compile(r"(?P<symbol>[A-Z.]+)-(?P<day>\d{4}-\d{2}-\d{2})")
_ROW = re.compile(
    r"^\| \[(?P<name>[^\]]+)\]\((?P<folder>[^/)]+)/README\.md\) \|(?:[^|]*\|){4} (?P<view>[^|]*?) \|",
    re.MULTILINE,
)


class Entry(NamedTuple):
    symbol: str
    folder: str
    name: str
    price: float
    base: float
    stress: float | None  # the lowest return in any stress file
    bear: float
    ceiling: float  # the highest price that earns the required return in the base case
    view: str

    @property
    def worst(self) -> float:
        cases = [self.base, self.bear]
        return min(cases if self.stress is None else [*cases, self.stress])


def read_entries(root: Path) -> list[Entry]:
    """The latest dossier of each company, with its view from the index."""
    index = {m["folder"]: m for m in _ROW.finditer((root / "README.md").read_text())}
    latest: dict[str, str] = {}
    for path in sorted(root.iterdir()):
        if (match := _FOLDER.fullmatch(path.name)) and (path / "result.json").is_file():
            latest[match["symbol"]] = path.name
    entries = []
    for symbol, folder in latest.items():
        if folder not in index:
            raise ValueError(f"{folder} has no row in the index")
        result = json.loads((root / folder / "result.json").read_text())
        stressed = [
            case["annual_return"]
            for path in (root / folder).glob("result-*.json")
            for case in json.loads(path.read_text()).values()
        ]
        entries.append(
            Entry(
                symbol=symbol,
                folder=folder,
                name=index[folder]["name"],
                price=json.loads((root / folder / "inputs.json").read_text())["price"],
                base=result["base"]["annual_return"],
                stress=min(stressed, default=None),
                bear=result["bear"]["annual_return"],
                ceiling=result["base"]["price_for_required_return"],
                view=index[folder]["view"],
            )
        )
    return entries


def shortlisted(entries: Iterable[Entry]) -> list[Entry]:
    kept = [
        e for e in entries if e.stress is not None and e.base >= MIN_BASE and e.stress >= MIN_STRESS
    ]
    return sorted(kept, key=lambda e: (-e.worst, e.symbol))


def _percent(value: float) -> str:
    return f"{value * 100:+.1f} %".replace("-", "\N{MINUS SIGN}")


def render(entries: list[Entry]) -> str:
    kept = shortlisted(entries)
    untested = sum(e.stress is None for e in entries)
    has = "has" if untested == 1 else "have"
    sturdy = sum(e.worst >= MIN_STRESS for e in kept)
    stays = "stays" if sturdy == 1 else "stay"
    rows = [
        f"| [{e.name}]({e.folder}/README.md) | ${e.price:,.2f} | {_percent(e.base)} "
        f"| {_percent(e.stress or 0.0)} | {_percent(e.worst)} | ${e.ceiling:,.0f} | {e.view} |"
        for e in kept
    ]
    return _PAGE.format(
        kept=len(kept),
        total=len(entries),
        untested=untested,
        has=has,
        sturdy=sturdy,
        stays=stays,
        rows="\n".join(rows),
    )


_PAGE = """# Shortlist

**{kept} of {total} companies pass both tests.** This page is made by a program from the
[dossiers](README.md). Do not edit it by hand.

A company is listed when:

1. its base case returns at least 10 % a year, and
2. the worst return in its stress file is a loss of no more than 10 % a year, which is about a quarter of
   the money over three years.

**The stress file does not include the bear case.** It holds one trend that could break the base case. The bear
case is usually worse, and for a company with debt it can be a total loss. Only {sturdy} of the {kept} {stays} above
\N{MINUS SIGN}10 % a year in every case, bear included. The last return column shows the worst of all cases.

{untested} {has} no stress case, so the second test cannot be done.

**This is a reading order, not a list to buy.** Every figure is my own assumption worked through, not a forecast
with odds. The best-looking results are also the ones where I am most likely to have been too hopeful, and
some stress cases are harsher than others.
Among listed companies with similar margins, about one in three did as badly over three years as a typical
stress case ([FINDING-414](../findings/FINDING-414-dossier-case-base-rates.md)). Read the dossier, and check
the price and the next review date, before anything else.

Prices are those on each dossier's date. The smallest loss in any case comes first.

| Company | Price | Base return a year | Worst return in the stress file | Worst return in any case | Price that earns 10 % | View |
|---|---|---|---|---|---|---|
{rows}
"""
