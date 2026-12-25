"""Find every split between consecutive ADR-474 marks from the share counts in the same filings.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/ADR-475/build_splits.py <dir>``

``<dir>`` is the directory ADR-474's fetch_filings.py wrote. Writes splits.json beside this file.
Share counts and prices only: it computes no return and reads no fundamental.
"""

import csv
import gzip
import json
import pathlib
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from statistics import median

from app.data.fund_mark_panel import Alias
from app.data.fund_schedules import implied_prices, normalise_issuer, parse_schedule
from app.data.fund_splits import find_split, share_factors

HERE = pathlib.Path(__file__).resolve().parent
ADR474 = HERE.parent / "ADR-474"
MAX_MONTHS_APART = 6
SAME_PRICE = 0.01
LARGE_FALL, LARGE_RISE = 0.7, 1.5

Row = tuple[str, str, float, float]


def month_number(month: str) -> int:
    return int(month[:4]) * 12 + int(month[5:7])


def read_shares(path: pathlib.Path) -> tuple[str, str, str, list[Row]]:
    """(family, series, month, rows of issuer, class letter, shares, price)."""
    family, reported = path.name.split("_")[:2]
    rows: list[Row] = []
    series = ""
    if path.suffix == ".xml":
        root = ET.fromstring(path.read_bytes())
        reported = root.findtext(".//{*}repPdDate") or reported
        series = (root.findtext(".//{*}seriesName") or "").strip()
        for item in root.iterfind(".//{*}invstOrSec"):
            if (
                item.findtext("{*}assetCat") != "EC"
                or item.findtext("{*}units") != "NS"
            ):
                continue
            shares = float(item.findtext("{*}balance") or 0)
            value = float(item.findtext("{*}valUSD") or 0)
            if shares > 0 and value > 0:
                issuer, letter = normalise_issuer(item.findtext("{*}name") or "")
                letter = normalise_issuer(item.findtext("{*}title") or "")[1] or letter
                rows.append((issuer, letter, shares, value / shares))
    else:
        holdings = parse_schedule(path.read_text(encoding="utf-8", errors="replace"))
        for holding, implied in zip(holdings, implied_prices(holdings), strict=True):
            if implied is not None:
                rows.append(
                    (*normalise_issuer(holding.name), holding.shares, implied.price)
                )
    return family, series, reported[:7], rows


def load_marks() -> dict[str, dict[str, float]]:
    marks: dict[str, dict[str, float]] = defaultdict(dict)
    for path in sorted(ADR474.glob("marks-*.csv.gz")):
        with gzip.open(path, "rt") as handle:
            for row in csv.DictReader(handle):
                marks[row["class_key"]][row["month"]] = float(row["price"])
    return marks


def resolver(aliases: list[Alias], month: str) -> dict[tuple[str, str], str]:
    active = [a for a in aliases if a.first <= month <= a.last]
    names = {(a.issuer, a.share_class): a.class_key for a in active}
    keys = defaultdict(set)
    for a in active:
        keys[a.issuer].add(a.class_key)
    return names | {(i, ""): next(iter(k)) for i, k in keys.items() if len(k) == 1}


def main(corpus: pathlib.Path) -> None:
    marks = load_marks()
    aliases = [
        Alias(**a) for a in json.loads((ADR474 / "aliases.json").read_text())["aliases"]
    ]
    held: dict[tuple[str, str], dict[str, dict[str, set[float]]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(set))
    )
    names: dict[str, dict[tuple[str, str], str]] = {}
    with ProcessPoolExecutor() as pool:
        for family, series, month, rows in pool.map(
            read_shares, sorted(corpus.iterdir()), chunksize=4
        ):
            known = names.setdefault(month, resolver(aliases, month))
            for issuer, letter, shares, price in rows:
                key = known.get((issuer, letter)) or known.get((issuer, ""))
                mark = marks.get(key or "", {}).get(month)
                # The admitted price proves the row is this class.
                if key and mark and abs(price / mark - 1) < SAME_PRICE:
                    held[family, series][month][key].add(shares)

    factors: dict[str, list[tuple[str, str, str, float]]] = defaultdict(list)
    for (family, _), by_month in sorted(held.items()):
        months = sorted(by_month)
        for a, b in pairwise(months):
            if month_number(b) - month_number(a) <= MAX_MONTHS_APART:
                pair = [{k: sorted(v) for k, v in by_month[m].items()} for m in (a, b)]
                for key, factor in share_factors(*pair).items():
                    factors[key].append((a, b, family, factor))

    out: dict[str, list[dict[str, object]]] = {"accepted": [], "review": []}
    large: list[list[object]] = []
    steps = 0
    for key, path in sorted(marks.items()):
        months = sorted(path)
        for a, b in pairwise(months):
            # A class can leave the index and return years later.
            if month_number(b) - month_number(a) > MAX_MONTHS_APART:
                continue
            steps += 1
            votes: dict[str, list[float]] = defaultdict(list)
            for first, last, family, factor in factors[key]:
                if first <= a and last >= b:
                    votes[family].append(factor)
            change = path[b] / path[a]
            split = find_split({f: median(v) for f, v in votes.items()}, change)
            if split is None:
                if not LARGE_FALL < change < LARGE_RISE:
                    large.append([key, a, b, round(change, 4)])
            else:
                out[split.status].append(
                    {
                        "class_key": key,
                        "after": a,
                        "by": b,
                        "ratio": round(split.ratio, 6),
                        "price_change": round(change, 4),
                        "families": list(split.families),
                    }
                )
    text = {"adr": "ADR-475", "steps_examined": steps, **out}
    text["large_moves_without_a_ratio"] = large
    (HERE / "splits.json").write_text(json.dumps(text, indent=1) + "\n")
    print(steps, {k: len(v) for k, v in out.items()}, len(large))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
