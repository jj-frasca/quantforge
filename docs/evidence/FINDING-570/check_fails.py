"""Check ADR-474's marks and ADR-478's ending values against the SEC's failed-delivery files.

From backend/: PYTHONPATH=. .venv/bin/python ../docs/evidence/FINDING-570/check_fails.py RAW_DIR
RAW_DIR holds the files of https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data as
YYYYMMa.zip and YYYYMMb.zip: every `a` file from 2011-07 to 2026-06, and the `b` files around the
endings. Each row has the close of the previous day, so the first settlement date of a month has the
close that ends the month before. Prices only: no return, score or portfolio.
"""

import json
import pathlib
import re
import sys
import zipfile
from collections import defaultdict
from datetime import date, timedelta
from functools import cache

import pandas as pd

from app.data.fund_schedules import normalise_issuer
from app.research.cross_sectional.adr454_calendar import load_pinned_calendar
from app.research.cross_sectional.adr454_classes import class_keys, load_class_links

HERE = pathlib.Path(__file__).resolve().parent
EVIDENCE = HERE.parent
RAW = pathlib.Path(sys.argv[1])
CENT = 0.0101


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower().replace("'", "")))


@cache
def flat(ticker: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", ticker.upper())


@cache
def rows(name: str) -> dict[tuple[str, str], list[tuple[str, float]]]:
    """Issuer and close for each settlement date and ticker in one file."""
    found = defaultdict(list)
    path = RAW / f"{name}.zip"
    if path.exists():
        with zipfile.ZipFile(path) as archive:
            text = archive.read(archive.namelist()[0]).decode("latin-1")
        for line in text.splitlines()[1:]:
            cells = line.split("|")
            if len(cells) >= 6:
                close = (
                    float("nan") if cells[5].strip() in ("", ".") else float(cells[5])
                )
                found[cells[0], flat(cells[2])].append((cells[4].strip(), close))
    return found


def load() -> tuple[dict[str, dict[int, str]], list[dict[str, str]]]:
    years = json.loads((EVIDENCE / "ADR-454/membership-2011-2026.json").read_text())[
        "years"
    ]
    members = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in years.items()}
    links = load_class_links(EVIDENCE / "ADR-454/class-links.json")
    tickers: dict[str, dict[int, str]] = defaultdict(dict)
    for (year, ticker), key in class_keys(members, links).by_row.items():
        tickers[key][year] = ticker
    aliases = json.loads((EVIDENCE / "ADR-474/aliases.json").read_text())["aliases"]
    return tickers, aliases


TICKERS, ALIASES = load()
NAMES: dict[str, set[str]] = defaultdict(set)
for alias in ALIASES:
    NAMES[alias["class_key"]] |= words(alias["issuer"])


@cache
def candidates(key: str, month: str) -> list[str]:
    """The ticker in the June list that covers the month, then the one in the next list."""
    held = TICKERS[key]
    june = int(month[:4]) - (int(month[5:7]) < 6)
    now = held[max(y for y in held if y <= june)]
    return [flat(now)] + ([flat(held[june + 1])] if june + 1 in held else [])


def close_of(key: str, ticker: str, day: str) -> tuple[str, float, str]:
    """Status, close and issuer. The issuer must share a word with the class's names."""
    hits = rows(f"{day[:6]}{'a' if day[6:] < '16' else 'b'}")[day, ticker]
    if not hits:
        return "no row", float("nan"), ""
    same = [h for h in hits if words(h[0]) & NAMES[key]]
    if len(same) != 1:
        return "other issuer", float("nan"), hits[0][0]
    return (
        ("compared" if same[0][1] == same[0][1] else "no price"),
        same[0][1],
        same[0][0],
    )


def check_marks() -> None:
    sessions = load_pinned_calendar(EVIDENCE.parents[1]).sessions
    first = {day.strftime("%Y-%m"): day.strftime("%Y%m%d") for day in sessions[::-1]}
    marks = pd.concat(
        pd.read_csv(p) for p in sorted((EVIDENCE / "ADR-474").glob("marks-*.csv.gz"))
    )
    after = {
        month: first[str(pd.Period(month, "M") + 1)]
        for month in set(marks.month) - {"2026-06"}
    }
    found = []
    for mark in marks[marks.month < "2026-06"].itertuples():
        day = after[mark.month]
        for ticker in candidates(mark.class_key, mark.month):
            status, close, issuer = close_of(mark.class_key, ticker, day)
            if status in ("compared", "no price"):
                break
        group = "current" if 2026 in TICKERS[mark.class_key] else "departed"
        found.append(
            (
                mark.class_key,
                mark.month,
                group,
                status,
                mark.price,
                mark.band,
                close,
                issuer,
            )
        )
    columns = [
        "class_key",
        "month",
        "group",
        "status",
        "mark",
        "band",
        "close",
        "issuer",
    ]
    table = pd.DataFrame(found, columns=columns)
    print(pd.crosstab(table.group, table.status))
    seen = table[table.status == "compared"].drop(columns="status")
    apart = (seen.close - seen.mark).abs()
    for group, gap in apart.groupby(seen.group):
        inside = gap <= seen.band[gap.index] + CENT
        print(
            f"{group}: {len(gap)} compared, {seen.class_key[gap.index].nunique()} classes, "
            f"{inside.sum()} within the band and one cent"
        )
    seen[apart > seen.band + CENT].sort_values(["group", "class_key", "month"]).to_csv(
        HERE / "marks-that-differ.csv", index=False, float_format="%.4f"
    )


def ending(entry: dict) -> dict[str, object]:
    """The last day on or before the ending with a close for the class and all it was paid in."""
    end = date.fromisoformat(entry["effective_by"])
    month = entry["effective_by"][:7]
    key = entry["class_key"]
    out = {
        "class_key": key,
        "effective": entry["effective_by"],
        "kind": "shares" if entry["shares"] else "cash",
    }
    own = candidates(key, month)[0]
    legs = []
    for share in entry["shares"]:
        issuer = normalise_issuer(share["receive"])[0]
        keys = {
            a["class_key"]
            for a in ALIASES
            if a["issuer"] == issuer and a["first"] <= month <= a["last"]
        }
        legs.append((float(pd.eval(share["ratio"])), keys))
    seen = False
    for back in range(9):
        day = (end - timedelta(days=back)).strftime("%Y%m%d")
        status, close, _ = close_of(key, own, day)
        if status != "compared":
            continue
        seen = True
        paid = float(entry["cash"])
        for ratio, keys in legs:
            closes = [
                close_of(k, candidates(k, month)[0], day)[1]
                for k in keys
                if candidates(k, month)[0] != own
            ]
            paid += ratio * closes[0] if len(closes) == 1 else float("nan")
        if paid == paid:
            return out | {
                "status": "compared",
                "day": day,
                "close": close,
                "paid": round(paid, 4),
                "gap": round(close / paid - 1.0, 4),
            }
    return out | {"status": "no price for what was paid" if seen else "no row"}


def check_endings() -> None:
    entries = json.loads((EVIDENCE / "ADR-478/terminals.json").read_text())["terminals"]
    table = pd.DataFrame([ending(entry) for entry in entries])
    print(pd.crosstab(table.kind, table.status))
    seen = table[table.status == "compared"]
    for kind, gap in seen.gap.abs().groupby(seen.kind):
        print(
            f"{kind}: {len(gap)} compared, median {gap.median():.2%}, "
            f"{(gap <= 0.01).sum()} within 1 %, {(gap <= 0.03).sum()} within 3 %"
        )
    table.to_csv(HERE / "endings.csv", index=False)


if __name__ == "__main__":
    check_marks()
    check_endings()
