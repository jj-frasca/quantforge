"""Build the monthly filing counts used by the pre-registered filing batch (ADR-503).

Usage: PYTHONPATH=. uv run python scripts/filing_counts.py INDEX_DIR SIC_CSV SIC_DEFINITIONS_ZIP OUT_CSV_GZ

INDEX_DIR holds the SEC's quarterly form indexes as YEAR-QUARTER.gz. SIC_CSV has one
`company number,industry code` line per filer, from the SEC's submissions archive.
"""

import argparse
import gzip
import re
import zipfile
from collections.abc import Iterable, Iterator
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

GROUPS = {
    "quarterly": ("10-Q", "10-QSB", "10QSB", "10-QT"),
    "annual": ("10-K", "10-K405", "10-KSB", "10-KSB40", "10KSB", "10KSB40", "10-KT", "10-K405T"),
    "listing": ("S-1", "SB-1", "SB-2", "S-11", "S-18", "F-1"),
    "shelf": ("S-3", "S-3ASR", "S-3D", "F-3", "F-3ASR"),
    "plan": ("S-8",),
    "merger": ("S-4", "F-4"),
    "target": ("SC 14D9", "DEFM14A"),
    "buyback": ("SC TO-I", "SC 13E4"),
    "contest": ("PREC14A", "DEFC14A"),
    "late": ("NT 10-K", "NT 10-Q"),
    "correction": ("10-K/A", "10-K405/A", "10-KSB/A", "10KSB/A", "10-Q/A", "10-QSB/A", "10QSB/A"),
    "leaving": ("15-12G", "15-12B", "15-15D"),
    "withdrawn": ("RW",),
    "news": ("8-K",),
}
GROUP_OF = {form: group for group, forms in GROUPS.items() for form in forms}
NOT_COMPANIES = (6189, 6770)  # Asset-backed trusts and blank-cheque shells.
QUIET_MONTHS = 9
TAIL = re.compile(r"\s(\d{1,10})\s+(\d{4}-\d{2}-\d{2}|\d{8})\s+\S+\s*$")
Event = tuple[int, str, str]


def read_index(lines: Iterable[str]) -> set[Event]:
    """Company number, group and filing date for each form in GROUPS."""
    events: set[Event] = set()
    width = None
    for line in lines:
        if width is None:
            if line.startswith("Form Type"):
                width = line.index("Company Name")
            continue
        group = GROUP_OF.get(line[:width].strip())
        if group is None:
            continue
        tail = TAIL.search(line)
        if tail is None:
            raise ValueError(f"unreadable index line: {line[:80]!r}")
        events.add((int(tail[1]), group, tail[2].replace("-", "")))
    return events


def _read(path: Path) -> set[Event]:
    with gzip.open(path, "rt", encoding="latin1") as lines:
        return read_index(lines)


def industry_ranges(text: str) -> Iterator[tuple[int, int, str]]:
    """Code ranges of Ken French's 49 industries. The last industry is everything else."""
    name = ""
    for line in text.splitlines():
        if head := re.match(r"\s*\d{1,2}\s+(\S+)\s+\S", line):
            name = head[1]
        elif span := re.match(r"\s+(\d{4})-(\d{4})", line):
            yield int(span[1]), int(span[2]), name


def industry_of(codes: pd.Series, text: str) -> pd.Series:
    ranges = list(industry_ranges(text))
    names = pd.Series("Other", index=codes.index)
    for low, high, name in ranges:
        names[codes.between(low, high)] = name
    return names[~codes.isin(NOT_COMPANIES)]


def decision_month(filed: pd.Series) -> pd.Series:
    """The month whose end may use a filing. One from the last weekday on counts a month later."""
    month = filed.dt.to_period("M")
    last = month.dt.end_time.dt.normalize()
    last_weekday = last - pd.to_timedelta((last.dt.weekday - 4).clip(lower=0), unit="D")
    return month + (filed >= last_weekday).astype(int)


def count(events: pd.DataFrame) -> pd.DataFrame:
    """Rows by month and industry: filings per group, and companies active, new and gone quiet."""
    events = events.assign(month=decision_month(events["filed"]))
    months = pd.period_range(events["month"].min(), events["month"].max(), freq="M")
    names = sorted(events["industry"].unique())
    shape = pd.MultiIndex.from_product([months, names], names=["month", "industry"])
    table = (
        (events.groupby(["month", "industry", "group"]).size().unstack("group").reindex(shape))
        .reindex(columns=list(GROUPS))
        .fillna(0.0)
    )

    quarterly = events[events["group"] == "quarterly"]
    quarter_end = quarterly["filed"].dt.to_period("Q").dt.start_time
    days = (quarterly["filed"] - quarter_end).dt.days + 1.0
    table["days_late"] = days.groupby([quarterly["month"], quarterly["industry"]]).sum()

    position = {month: i for i, month in enumerate(months)}
    reports = quarterly.drop_duplicates(["company", "month"])
    rows, columns = reports["month"].map(position), reports["industry"].map(names.index)
    active, quiet, new = (np.zeros((len(months), len(names))) for _ in range(3))
    frame = pd.DataFrame({"company": reports["company"], "row": rows, "column": columns})
    for _, one in frame.sort_values("row").groupby("company", sort=False):
        when = one["row"].to_numpy()
        column = int(one["column"].iloc[0])
        new[when[0], column] += 1.0
        following = np.append(when[1:], len(months) + QUIET_MONTHS)
        for start, stop in zip(when, following, strict=True):
            active[start : min(start + 12, stop, len(months)), column] += 1.0
            if stop - start > QUIET_MONTHS and start + QUIET_MONTHS < len(months):
                quiet[start + QUIET_MONTHS, column] += 1.0
    for name, values in (("active", active), ("new", new), ("quiet", quiet)):
        table[name] = values.ravel()
    return table.fillna(0.0).astype(int)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("indexes", "codes", "definitions", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    with Pool(3) as pool:
        found = set().union(*pool.imap_unordered(_read, sorted(args.indexes.glob("*.gz"))))
    events = pd.DataFrame(sorted(found), columns=["company", "group", "filed"])
    events["filed"] = pd.to_datetime(events["filed"], format="%Y%m%d")
    codes = pd.read_csv(args.codes, header=None, index_col=0).iloc[:, 0]
    with zipfile.ZipFile(args.definitions) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    events["industry"] = events["company"].map(industry_of(codes, text))
    text = count(events.dropna(subset="industry")).to_csv()
    args.out.write_bytes(gzip.compress(text.encode(), mtime=0))


if __name__ == "__main__":
    main()
