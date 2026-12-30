"""Build the issue table of ADR-585 from the SEC's failed-delivery files (public domain).

Usage: python3 -I docs/evidence/ADR-585/build.py FILES_DIR OUT_CSV

FILES_DIR holds every zip from the SEC's failed-delivery page, from the third quarter of 2008 to
November 2026. Rows are matched by security number, which is not written out. No gain is computed.
"""

import collections
import csv
import datetime as dt
import hashlib
import re
import sys
import zipfile
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

KEPT = re.compile(
    r"\bPFDS?\b|PREF|\bDEP\b|DEPOSITARY|NOTES?\b|\bNTS?\b|DEBENT|\bDEBS?\b|\bPERP|PERPET|\bPERP\b|\bBDS?\b|BONDS?\b|\bSUB\b|\bJR\b|\bSR\b|\d%|\b%"
)
LEFT_OUT = re.compile(
    r"\bADR|\bADS\b|AMERICAN DEP|SPONSORED|\bETN|EXCH.*TRAD|\bIPATH|LINKED|INDEX|\bETRACS|\bWT|WARRANT"
)


def rows(file: Path) -> list[tuple[str, ...]]:
    with zipfile.ZipFile(file) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    found = []
    for line in text.splitlines()[1:]:
        cells = line.split("|")
        if len(cells) >= 6 and KEPT.search(cells[4]) and not LEFT_OUT.search(cells[4]):
            found.append((cells[1], cells[0], cells[2], cells[3], cells[4], cells[5]))
    return found


@lru_cache(None)
def day(text: str) -> dt.date:
    return dt.date(int(text[:4]), int(text[4:6]), int(text[6:]))


def price(text: str) -> float | None:
    try:
        value = float(text)
    except ValueError:
        return None
    return value if value > 0 else None


def main() -> None:
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    with Pool(4) as pool:
        every = sorted(
            {
                row
                for part in pool.map(rows, sorted(folder.glob("*.zip")))
                for row in part
            }
        )
    securities = collections.defaultdict(list)
    for number, date, symbol, _, name, close in every:
        securities[number].append((date, symbol, name, close))
    why: collections.Counter[str] = collections.Counter()
    table = []
    for seen in securities.values():
        first, temporary = seen[0][0], seen[0][1]
        if first < "20081101" or not re.fullmatch("[A-Z]{5}", temporary):
            continue
        later = [row for row in seen if row[1] != temporary]
        if not later or (day(later[0][0]) - day(first)).days > 90:
            continue
        if max(row[0] for row in seen if row[1] == temporary) >= later[0][0]:
            continue
        symbol = later[0][1]
        if not re.fullmatch(r"[A-Z.]+PR[A-Z]?|[A-Z]{2,5}", symbol):
            why["odd symbol"] += 1
            continue
        why["switched"] += 1
        buy = next(
            ((r[0], price(r[3])) for r in seen if r[1] == temporary and price(r[3])),
            None,
        )
        if not buy:
            why["no price before listing"] += 1
            continue
        if not 15 <= buy[1] <= 30:
            why["not a $25 issue"] += 1
            continue
        listed = day(later[0][0])
        sales = [
            (r[0], price(r[3]))
            for r in later
            if r[1] == symbol and price(r[3]) and 7 <= (day(r[0]) - listed).days <= 120
        ]
        if not sales:
            why["no price after listing"] += 1
            continue
        dates = (
            day(buy[0]).isoformat(),
            listed.isoformat(),
            day(sales[0][0]).isoformat(),
        )
        name = seen[0][2].strip()
        table.append(
            (dates[0], temporary, dates[1], symbol, dates[2], buy[1], sales[0][1], name)
        )
    table.sort()
    with out.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "bought",
                "temporary",
                "listed",
                "symbol",
                "sold",
                "paid",
                "received",
                "name",
            ]
        )
        writer.writerows(table)
    print(dict(why), len(table), hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
