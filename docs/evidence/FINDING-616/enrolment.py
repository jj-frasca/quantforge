"""How much enrolment growth does 4 % sales growth need? (FINDING-616, rule.md)

python3 -I enrolment.py read RELEASES_FOLDER enrolment.csv
python3 -I enrolment.py score enrolment.csv
"""

import csv
import html
import re
import sys
from pathlib import Path
from statistics import median

BASE_GROWTH = 4.0
# September 2026 and 2025: online, campus, everyone else (release of 2026-11-04).
NOW = (115_520, 23_650, 145_270 - 139_170)
BEFORE = (107_815, 24_671, 138_073 - 107_815 - 24_671)
QUARTER = {"02": 4, "04": 1, "05": 1, "07": 2, "08": 2, "10": 3, "11": 3}
SALES = re.compile(r"Service revenue \$ ?([\d,]{6,}) \$ ?([\d,]{6,})")
COUNTS = re.compile(
    r"([\d,]{6,7}) at (?:March|June|September|December) \d\d, 20\d\d,? "
    r"as compared to ([\d,]{6,7}) at"
)
PERCENT = re.compile(
    r"End-of-period enrollment in the programs at our university partners for "
    r"which we provide services increased ([\d.]+)%"
)


def number(text: str) -> float:
    return float(text.replace(",", ""))


def read(folder: Path, out: Path) -> None:
    rows, missed = [], []
    for path in sorted(folder.glob("20*.htm")):
        text = html.unescape(re.sub(r"<[^>]+>", " ", path.read_text(errors="replace")))
        text = re.sub(r"[\s\u200b]+", " ", text)
        sales, counts, percent = (p.search(text) for p in (SALES, COUNTS, PERCENT))
        if path.name < "2020-03" or sales is None or not (counts or percent):
            missed.append(path.name)
            continue
        now, before = (number(g) for g in sales.groups())
        if counts:
            growth = 100 * (number(counts[1]) / number(counts[2]) - 1)
        else:
            assert percent is not None
            growth = number(percent[1])
        quarter = QUARTER[path.name[5:7]]
        year = int(path.name[:4]) - (quarter == 4)
        rows.append([year, quarter, now, before, f"{growth:.2f}", path.stem])
    with open(out, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("year quarter sales sales_before enrolment_pct filed".split())
        writer.writerows(rows)
    print(f"{len(rows)} quarters read; left out: {missed}")


def score(path: Path) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    gaps = []
    for row in rows:
        sales = 100 * (float(row["sales"]) / float(row["sales_before"]) - 1)
        enrolment = float(row["enrolment_pct"])
        gaps.append(sales - enrolment)
        print(
            f"{row['year']} Q{row['quarter']} sales {sales:+5.1f} "
            f"enrolment {enrolment:+5.1f} gap {gaps[-1]:+5.1f}"
        )
    for name, chosen in (("all", gaps), ("last eight", gaps[-8:])):
        gap = median(chosen)
        print(
            f"{name}: n {len(chosen)}, median gap {gap:+.1f}, range "
            f"{min(chosen):+.1f} to {max(chosen):+.1f}, "
            f"enrolment needed {BASE_GROWTH - gap:.1f} %"
        )
    print("Not in the rule, worked out afterwards:")
    total = sum(NOW)
    others = NOW[2] / BEFORE[2] - 1
    recent = median(gaps[-8:])
    for campus in (0.0, NOW[1] / BEFORE[1] - 1):
        rest = NOW[1] * campus + NOW[2] * others
        needed = (total * (BASE_GROWTH - recent) / 100 - rest) / NOW[0]
        at_mark = 100 * (NOW[0] * 0.03 + rest) / total
        print(
            f"campus {campus:+.1%}: online must grow {needed:.1%}; online at 3 % "
            f"gives enrolment {at_mark:+.1f} %, sales {at_mark + recent:+.1f} %"
        )


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        score(Path(sys.argv[2]))
