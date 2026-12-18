"""Check every entry in terminals.json against its own source filing (ADR-478).

Usage: ``python3 -I check_sources.py terminals.json``. Fetches each source from sec.gov and
prints entries whose cash or ratio is not in the filing, or whose date is not one the filing
gives next to closing wording. A printed line needs a person to read the filing.
"""

import html
import json
import pathlib
import re
import sys
import time
import urllib.request
from datetime import datetime

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE = re.compile(rf"({MONTHS})\s+(\d{{1,2}}),\s+(20\d\d)")
CLOSING = re.compile(
    r"(?i)effective time|completed|consummat|closing date|became effective"
    r"|effective as of|earliest event reported|converted into the right to receive"
)


def text(url: str) -> str:
    time.sleep(0.2)
    request = urllib.request.Request(
        url, headers={"User-Agent": "QuantForge-research-bot"}
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        raw = response.read().decode("utf-8", "replace")
    return " ".join(html.unescape(re.sub("<[^>]+>", " ", raw)).split())


def printed(value: str, page: str) -> bool:
    short = value.rstrip("0").rstrip(".") if "." in value else value
    forms = {value, short, f"{short}0"}
    return any(re.search(rf"(?<![\d.]){re.escape(f)}(?!\d)", page) for f in forms)


def closing_dates(page: str) -> set[str]:
    found = set()
    for match in DATE.finditer(page):
        if CLOSING.search(page[max(0, match.start() - 200) : match.end() + 200]):
            found.add(
                f"{datetime.strptime(' '.join(match.groups()), '%B %d %Y'):%Y-%m-%d}"
            )
    return found


def main(table: pathlib.Path) -> None:
    for entry in json.loads(table.read_text())["terminals"]:
        page = text(entry["source"])
        terms = [entry["cash"]] if float(entry["cash"]) else []
        terms += [s["ratio"] for s in entry["shares"] if s["ratio"] != "1"]
        terms += [s["less"] for s in entry["shares"] if "less" in s]
        missing = [t for t in terms if not printed(t, page)]
        if missing:
            print(entry["class_key"], "terms not in source:", missing)
        dated = text(entry["date_source"]) if "date_source" in entry else page
        if entry["date_basis"] != "filing" and entry[
            "effective_by"
        ] not in closing_dates(dated):
            print(
                entry["class_key"],
                "date not next to closing wording:",
                entry["effective_by"],
            )


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
