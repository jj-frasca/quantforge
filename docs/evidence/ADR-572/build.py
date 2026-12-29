"""Average share of each industry's stock left undelivered, by month (ADR-572).

Usage: python -I build.py FAILS_DIR SUB_DIR SHARES_DIR SICCODES_ZIP OUT_DIR

Reads no price and no return.
FAILS_DIR     the SEC's failed-delivery files for the first half of each month, YYYYMM.zip
SUB_DIR       sub.txt of each quarterly SEC financial data set, as YYYYqN.txt
SHARES_DIR    XBRL frames of dei:EntityCommonStockSharesOutstanding, as YYYYQN.json: [cik, end, shares]
SICCODES_ZIP  Kenneth French's Siccodes49.zip
"""

import json
import re
import sys
import zipfile
from collections import Counter, deque
from pathlib import Path

import numpy as np
import pandas as pd

CAP = 0.005
REPORTS = ["10-K", "10-Q", "10-K/A", "10-Q/A", "10-KT", "20-F", "40-F"]


def first_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin-1")


def industries(path: Path) -> dict[int, str]:
    found: dict[int, str] = {}
    name = ""
    for line in first_text(path).splitlines():
        codes = re.match(r"\s+(\d{4})-(\d{4})", line)
        title = re.match(r"\s*(\d+)\s+(\S+)\s+[A-Za-z]", line)
        if codes:
            for code in range(int(codes[1]), int(codes[2]) + 1):
                found.setdefault(code, name)
        elif title:
            name = title[2]
    return found


def reports(folder: Path, industry: dict[int, str]) -> pd.DataFrame:
    """One row for each report: company, ticker from its file name, industry and filing day."""
    columns = ["cik", "sic", "form", "filed", "instance"]
    parts = []
    for path in sorted(folder.glob("*.txt")):
        part = pd.read_csv(
            path, sep="\t", usecols=columns, dtype=str, encoding="latin-1", quoting=3
        )
        parts.append(part[part.form.isin(REPORTS)])
    table = pd.concat(parts).dropna(subset=["sic", "instance"])
    table["ticker"] = table.instance.str.extract(r"^([A-Za-z]{1,5})-?\d{8}")[
        0
    ].str.upper()
    table = table.dropna(subset=["ticker"])
    table["filed"] = pd.to_datetime(table.filed)
    table["cik"] = table.cik.astype(int)
    table["industry"] = table.sic.astype(int).map(industry)
    return table.sort_values("filed", kind="stable")


def fails(path: Path) -> tuple[Counter[str], int]:
    """Undelivered shares for each ticker, added over the days in the file, and those days."""
    total: Counter[str] = Counter()
    days = set()
    for line in first_text(path).splitlines()[1:]:
        cells = line.split("|")
        if len(cells) >= 6 and cells[3].isdigit():
            days.add(cells[0])
            total[re.sub(r"[^A-Z0-9]", "", cells[2])] += int(cells[3])
    return total, len(days)


def main(
    fails_dir: Path, sub_dir: Path, shares_dir: Path, codes: Path, out: Path
) -> None:
    known = reports(sub_dir, industries(codes))
    shares = {
        pd.Period(path.stem, "Q"): {
            cik: n for cik, _, n in json.loads(path.read_text()) if n > 0
        }
        for path in shares_dir.glob("*.json")
    }
    recent: deque[set[str]] = deque(maxlen=12)
    averages, counts = [], []
    for path in sorted(fails_dir.glob("*.zip")):
        month = pd.Period(path.stem, "M")
        total, days = fails(path)
        recent.append(set(total))
        start = month.start_time
        window = (known.filed < start) & (known.filed >= start - pd.Timedelta(days=456))
        now = known[window].drop_duplicates("cik", keep="last")
        now = now.drop_duplicates("ticker", keep="last")
        # A ticker that never fails in a year is probably not listed.
        now = now[now.ticker.isin(set().union(*recent)) & now.industry.notna()]
        old = month - 4
        quarter = pd.Period(old, "Q") if old.month % 3 == 0 else pd.Period(old, "Q") - 1
        held = [
            next(
                (
                    shares[quarter - k][c]
                    for k in range(5)
                    if c in shares.get(quarter - k, {})
                ),
                np.nan,
            )
            for c in now.cik
        ]
        part = now.ticker.map(total).fillna(0) / days / np.array(held)
        usable = part.notna()
        groups = part[usable].clip(upper=CAP).groupby(now.industry[usable])
        averages.append(groups.mean().rename(month))
        counts.append(groups.size().rename(month))
    pd.DataFrame(averages).to_csv(
        out / "undelivered.csv", float_format="%.8f", index_label="month"
    )
    pd.DataFrame(counts).fillna(0).astype(int).to_csv(
        out / "companies.csv", index_label="month"
    )


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:6]))
