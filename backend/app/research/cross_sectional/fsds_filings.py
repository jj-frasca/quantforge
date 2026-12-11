"""SEC Financial Statement Data Sets -> ADR-454 ``AnnualFiling`` rows (as first filed).

Reads one quarterly ``sub.txt``/``num.txt`` pair. Keeps original 10-Ks only, the parent entity
(no co-registrant, no segment), the standard us-gaap taxonomy, USD, and the fiscal-year context:
a 4-quarter duration ending on the balance-sheet date for flows, the instant at that date for
assets. Tag fallbacks are the
project's existing ordered tuples (ADR-017/438/440). Conflicting duplicate values leave a field
missing rather than choosing one. No financial figure is ranked or combined here.
"""

import csv
import io
import re
import zipfile
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from app.data.fundamentals import (
    _COGS_TAGS,
    _GROSS_PROFIT_TAGS,
    _REVENUE_TAGS,
    _TOTAL_ASSETS_TAGS,
)
from app.research.cross_sectional.preregistered_formation import AnnualFiling, lag_satisfied

_SUB_COLUMNS = {"adsh", "cik", "form", "period", "filed"}
_NUM_COLUMNS = {"adsh", "tag", "version", "coreg", "ddate", "qtrs", "uom", "value"}
# Filer extensions carry the accession as ``version`` and can reuse a standard local name.
_STANDARD_TAXONOMY = re.compile(r"us-gaap/\d{4}")
_FLOW_TAGS = frozenset(_GROSS_PROFIT_TAGS + _REVENUE_TAGS + _COGS_TAGS)
_INSTANT_TAGS = frozenset(_TOTAL_ASSETS_TAGS)


def _rows(text: str, required: set[str]) -> list[dict[str, str]]:
    reader = csv.DictReader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE)
    missing = required - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"FSDS file is missing columns: {sorted(missing)}")
    return list(reader)


def _ymd(value: str) -> date:
    return datetime.strptime(value, "%Y%m%d").date()


def _first(values: dict[str, float | None], tags: tuple[str, ...]) -> float | None:
    for tag in tags:
        if tag in values:
            return values[tag]
    return None


def parse_fsds_quarter(sub_text: str, num_text: str) -> list[AnnualFiling]:
    subs = {row["adsh"]: row for row in _rows(sub_text, _SUB_COLUMNS) if row["form"] == "10-K"}
    seen: dict[str, dict[str, set[float]]] = defaultdict(lambda: defaultdict(set))
    for row in _rows(num_text, _NUM_COLUMNS):
        sub = subs.get(row["adsh"])
        if sub is None or row["coreg"] or row.get("segments") or row["uom"] != "USD":
            continue
        if row["ddate"] != sub["period"] or not row["value"]:
            continue
        if not _STANDARD_TAXONOMY.fullmatch(row["version"]):
            continue
        tag = row["tag"]
        if (tag in _FLOW_TAGS and row["qtrs"] == "4") or (
            tag in _INSTANT_TAGS and row["qtrs"] == "0"
        ):
            seen[row["adsh"]][tag].add(float(row["value"]))
    filings: list[AnnualFiling] = []
    for adsh, sub in subs.items():
        values = {
            tag: (next(iter(found)) if len(found) == 1 else None)
            for tag, found in seen.get(adsh, {}).items()
        }
        filings.append(
            AnnualFiling(
                cik=sub["cik"].zfill(10),
                form="10-K",
                filed=_ymd(sub["filed"]),
                fiscal_year_end=_ymd(sub["period"]),
                gross_profit=_first(values, _GROSS_PROFIT_TAGS),
                revenues=_first(values, _REVENUE_TAGS),
                cost_of_revenue=_first(values, _COGS_TAGS),
                total_assets=_first(values, _TOTAL_ASSETS_TAGS),
            )
        )
    return filings


@dataclass(frozen=True)
class SicRecord:
    adsh: str
    cik: str
    filed: date
    sic: int


@dataclass(frozen=True)
class SicLookup:
    sic: dict[str, int]
    unknown: dict[str, str]


def sic_records(sub_text: str) -> list[SicRecord]:
    """Every submission's SIC (any form) with its filing date; rows without a SIC are skipped."""
    rows = _rows(sub_text, _SUB_COLUMNS | {"sic"})
    return [
        SicRecord(row["adsh"], row["cik"].zfill(10), _ymd(row["filed"]), int(row["sic"]))
        for row in rows
        if row["sic"]
    ]


def sic_as_of(
    records: Iterable[SicRecord], formation: pd.Timestamp, sessions: pd.DatetimeIndex
) -> SicLookup:
    """ADR-458: SIC from the latest filing date with the five-session lag; conflicts are unknown.

    No intraday clock is read. Records inside the lag never displace an admissible one, and
    distinct codes on the latest admissible date are a conflict, never resolved by order.
    """
    by_adsh: dict[str, SicRecord] = {}
    for record in records:
        kept = by_adsh.setdefault(record.adsh, record)
        if kept != record:
            raise ValueError(f"accession {record.adsh} carries inconsistent SIC records")
    latest: dict[str, date] = {}
    codes: dict[tuple[str, date], set[int]] = defaultdict(set)
    seen: set[str] = set()
    for record in by_adsh.values():
        seen.add(record.cik)
        if not lag_satisfied(record.filed, formation, sessions):
            continue
        codes[(record.cik, record.filed)].add(record.sic)
        if record.filed > latest.get(record.cik, date.min):
            latest[record.cik] = record.filed
    sic: dict[str, int] = {}
    unknown: dict[str, str] = {}
    for cik in sorted(seen):
        if cik not in latest:
            unknown[cik] = "lag_only"
            continue
        found = codes[(cik, latest[cik])]
        if len(found) == 1:
            sic[cik] = next(iter(found))
        else:
            unknown[cik] = "conflict"
    return SicLookup(sic=sic, unknown=unknown)


def read_fsds_zip(path: Path) -> list[AnnualFiling]:
    with zipfile.ZipFile(path) as archive:
        sub = archive.read("sub.txt").decode("utf-8", errors="replace")
        num = archive.read("num.txt").decode("utf-8", errors="replace")
    return parse_fsds_quarter(sub, num)
