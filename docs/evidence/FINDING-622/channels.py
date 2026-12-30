"""Do Crocs' direct sales foretell the brand's sales? (FINDING-622, rule.md)

python3 -I channels.py read RELEASES_FOLDER channels.csv
python3 -I channels.py score channels.csv
"""

import csv
import html
import re
import sys
from pathlib import Path

PAIR = r"\$? ?([\d,]{5,}) \$? ?([\d,]{5,})"
BRAND = re.compile(
    r"Crocs Brand: (?:Total )?Wholesale "
    + PAIR
    + r"[^A-Za-z]*(?:Total )?Direct-to-consumer (?:\(\d\) )?"
    + PAIR
)
WHOLESALE = re.compile(r"Total [Ww]holesale:? " + PAIR)
TOTAL = re.compile(r"Total (?:consolidated )?revenues:? " + PAIR)
HEYDUDE = re.compile(
    r"HEYDUDE Brand: (?:Total )?Wholesale "
    + PAIR
    + r"[^A-Za-z]*(?:Total )?Direct-to-consumer (?:\(\d\) )?"
    + PAIR
)
QUARTER = {2: 4, 4: 1, 5: 1, 7: 2, 8: 2, 10: 3, 11: 3}
FIELDS = ["year", "quarter", "wholesale", "wholesale_before", "direct"]
FIELDS += ["direct_before", "heydude_wholesale", "heydude_wholesale_before"]
FIELDS += ["heydude_direct", "heydude_direct_before", "filed"]


def pair(found: re.Match[str], first: int) -> tuple[int, int]:
    return tuple(int(found[i].replace(",", "")) for i in (first, first + 1))


def read(folder: Path, out: Path) -> None:
    rows, missed = [], []
    for path in sorted(folder.glob("20*.htm")):
        text = html.unescape(re.sub(r"<[^>]+>", " ", path.read_text(errors="replace")))
        text = re.sub(r"[\s\u200b]+", " ", text)
        year, month = int(path.name[:4]), int(path.name[5:7])
        if month == 3:
            month = 2
        brand = BRAND.search(text)
        wholesale, total = WHOLESALE.search(text), TOTAL.search(text)
        if month not in QUARTER or not (brand or (wholesale and total)):
            missed.append(path.stem)
            continue
        if brand:
            sold, direct = pair(brand, 1), pair(brand, 3)
        else:
            sold, whole = pair(wholesale, 1), pair(total, 1)
            direct = (whole[0] - sold[0], whole[1] - sold[1])
        other = HEYDUDE.search(text)
        extra = [*pair(other, 1), *pair(other, 3)] if other else [""] * 4
        quarter = QUARTER[month]
        rows.append([year - (quarter == 4), quarter, *sold, *direct, *extra, path.stem])
    with open(out, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(f"{len(rows)} quarters read; not read: {missed}")


def growth(now: float, before: float) -> float:
    return 100 * (now / before - 1)


def errors(
    series: dict[int, dict[str, float]], ahead: int, calm: bool
) -> tuple[int, dict[str, float]]:
    found: dict[str, list[float]] = {"total": [], "direct": [], "wholesale": []}
    for at, seen in series.items():
        target = series.get(at + ahead)
        if target is None or (calm and (at + ahead) // 4 in (2020, 2021)):
            continue
        for name in found:
            found[name].append(abs(target["total"] - seen[name]))
    return len(found["total"]), {k: sum(v) / len(v) for k, v in found.items()}


def score(path: Path) -> None:
    brand, heydude = {}, {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            at = 4 * int(row["year"]) + int(row["quarter"]) - 1
            for prefix, series in (("", brand), ("heydude_", heydude)):
                if not row[f"{prefix}wholesale_before"]:
                    continue
                w, wb = (
                    float(row[f"{prefix}wholesale{end}"]) for end in ("", "_before")
                )
                d, db = (float(row[f"{prefix}direct{end}"]) for end in ("", "_before"))
                series[at] = {
                    "total": growth(w + d, wb + db),
                    "direct": growth(d, db),
                    "wholesale": growth(w, wb),
                }
    for name, series in (("Crocs", brand), ("HEYDUDE", heydude)):
        for ahead in (2, 1):
            for calm in (False, True):
                n, mean = errors(series, ahead, calm)
                shown = ", ".join(f"{k} {v:.1f}" for k, v in mean.items())
                label = "without 2020-21" if calm else "all"
                print(f"{name}, {ahead} ahead, {label}: n {n}, {shown}")
    for at in sorted(brand)[-8:]:
        shown = ", ".join(f"{k} {v:+.1f}" for k, v in brand[at].items())
        print(f"{at // 4} Q{at % 4 + 1} {shown}")


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        score(Path(sys.argv[2]))
