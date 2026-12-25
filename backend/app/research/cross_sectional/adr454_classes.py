"""One stable key per share class across the ADR-455 snapshots (ADR-467).

A ``<CIK>:<ticker>`` pair changes when a company renames or reorganises, and it can name two
classes of one issuer (GOOG was Google class A in 2013 and class C in 2014). A position keyed that
way would be sold and bought back without a trade. Reads no price or fundamental.
"""

import json
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

Security = tuple[str, str]  # (CIK, snapshot ticker)


@dataclass(frozen=True)
class ClassLink:
    """The class ``predecessor`` named one snapshot earlier is ``successor`` in ``year``."""

    year: int
    predecessor: Security
    successor: Security
    evidence: str

    def __post_init__(self) -> None:
        if not self.evidence:
            raise ValueError("a class link needs evidence")


@dataclass(frozen=True)
class ClassKeys:
    """Class key per (year, ticker), and every CIK each class has had, in order."""

    by_row: Mapping[tuple[int, str], str]
    ciks: Mapping[str, tuple[str, ...]]

    def key(self, year: int, ticker: str) -> str:
        return self.by_row[year, ticker]


def load_class_links(path: Path) -> list[ClassLink]:
    return [
        ClassLink(
            year=int(item["year"]),
            predecessor=(item["predecessor"][0], item["predecessor"][1]),
            successor=(item["successor"][0], item["successor"][1]),
            evidence=item["evidence"],
        )
        for item in json.loads(path.read_text())["links"]
    ]


def _linked(
    links: Sequence[ClassLink], year: int, before: set[Security], now: set[Security]
) -> dict[Security, Security]:
    chosen = [link for link in links if link.year == year]
    for link in chosen:
        if link.predecessor not in before:
            raise ValueError(f"{year} link has no predecessor row {link.predecessor}")
        if link.successor not in now:
            raise ValueError(f"{year} link has no successor row {link.successor}")
    if len({link.predecessor for link in chosen}) != len(chosen) or len(
        {link.successor for link in chosen}
    ) != len(chosen):
        raise ValueError(f"{year} links use a row twice")
    return {link.successor: link.predecessor for link in chosen}


def class_keys(
    membership: Mapping[int, Sequence[tuple[str, str | None]]], links: Sequence[ClassLink]
) -> ClassKeys:
    """Key every resolved row by its class's first ``<CIK>:<ticker>``.

    A row continues, in this order: the row an evidenced link names; the same CIK and ticker;
    or its issuer's only row, if the issuer has exactly one row in both snapshots. Otherwise it
    starts a class, with ``@<year>`` added if that key is already taken.
    """
    years = sorted(membership)
    if not {link.year for link in links} <= {y for y in years if y - 1 in membership}:
        raise ValueError("a class link must join two consecutive snapshots")
    by_row: dict[tuple[int, str], str] = {}
    ciks: dict[str, tuple[str, ...]] = {}
    previous: dict[Security, str] = {}
    last_year: int | None = None
    for year in years:
        if last_year is not None and year != last_year + 1:
            previous = {}
        rows: list[Security] = [(cik, ticker) for ticker, cik in membership[year] if cik]
        linked = _linked(links, year, set(previous), set(rows))
        free = {s: key for s, key in previous.items() if s not in linked.values()}
        issuer_before = Counter(cik for cik, _ in previous)
        issuer_now = Counter(cik for cik, _ in rows)
        only = {cik: key for (cik, _), key in free.items() if issuer_before[cik] == 1}
        current: dict[Security, str] = {}
        for row in rows:
            cik, ticker = row
            key: str | None
            if row in linked:
                key = previous[linked[row]]
            elif row in free:
                key = free[row]
            elif issuer_now[cik] == 1:
                key = only.get(cik)
            else:
                key = None
            if key is None:
                key = f"{cik}:{ticker}"
                if key in ciks:
                    key = f"{key}@{year}"
                ciks[key] = (cik,)
            elif cik not in ciks[key]:
                ciks[key] = (*ciks[key], cik)
            current[row] = key
            by_row[year, ticker] = key
        previous, last_year = current, year
    return ClassKeys(by_row=by_row, ciks=ciks)
