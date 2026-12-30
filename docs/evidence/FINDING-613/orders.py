"""Do First American's opened commercial orders lead its commercial revenue? (FINDING-613, rule.md)

python3 -I orders.py read RELEASES_FOLDER orders.csv
python3 -I orders.py score orders.csv
"""

import csv
import html
import re
import sys
from pathlib import Path

ROW = re.compile(
    r"Commercial\s?(?:\*+|\(\d\))? Total revenues?:? \$ ?([\d.,]+) \$ ?([\d.,]+) "
    r"Open(?:ed)? orders\*? ([\d,]+) ([\d,]+)"
)
QUARTER = {"01": 4, "02": 4, "04": 1, "05": 1, "07": 2, "08": 2, "10": 3, "11": 3}


def read(folder: Path, out: Path) -> None:
    rows, missed = [], []
    for path in sorted(folder.glob("20*.htm")):
        text = html.unescape(re.sub(r"<[^>]+>", " ", path.read_text(errors="replace")))
        found = ROW.search(re.sub(r"\s+", " ", text))
        year, month = path.name[:4], path.name[5:7]
        quarter = QUARTER.get(month)
        if found is None or quarter is None:
            missed.append(path.name)
            continue
        numbers = [float(g.replace(",", "")) for g in found.groups()]
        rows.append([int(year) - (quarter == 4), quarter, *numbers, path.stem])
    with open(out, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            "year quarter revenue revenue_before opened opened_before filed".split()
        )
        writer.writerows(rows)
    print(f"{len(rows)} quarters read; not read: {missed}")


def score(path: Path) -> None:
    with open(path) as f:
        rows = {(int(r["year"]), int(r["quarter"])): r for r in csv.DictReader(f)}

    def change(key: tuple[int, int], what: str) -> float:
        return float(rows[key][what]) / float(rows[key][f"{what}_before"]) - 1

    def later(key: tuple[int, int], steps: int) -> tuple[int, int]:
        place = key[0] * 4 + key[1] - 1 + steps
        return place // 4, place % 4 + 1

    for steps in (2, 1):
        pairs = [(k, later(k, steps)) for k in sorted(rows) if later(k, steps) in rows]
        for label, keep in (
            ("all", pairs),
            ("without 2020-21", [p for p in pairs if p[1][0] not in (2020, 2021)]),
        ):
            errors = {"A goes on": 0.0, "B orders": 0.0, "C no change": 0.0}
            sides = {"A goes on": 0, "B orders": 0}
            for origin, target in keep:
                truth = change(target, "revenue")
                a, b = change(origin, "revenue"), change(origin, "opened")
                errors["A goes on"] += abs(a - truth)
                errors["B orders"] += abs(b - truth)
                errors["C no change"] += abs(truth)
                sides["A goes on"] += (a > 0) == (truth > 0)
                sides["B orders"] += (b > 0) == (truth > 0)
            n = len(keep)
            shown = {k: f"{100 * v / n:.1f}" for k, v in errors.items()}
            print(
                f"{steps} quarters ahead, {label}, {n} cases: {shown}, direction {sides}"
            )
    if "list" in sys.argv:
        for key in sorted(rows):
            print(key, f"{change(key, 'revenue'):+.0%} {change(key, 'opened'):+.0%}")


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        score(Path(sys.argv[2]))
