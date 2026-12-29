"""List what the page companies filed since a date, without routine forms.

SEC filing lists only: no price, order or signal. From backend/:
    PYTHONPATH=. uv run python scripts/new_filings.py 2026-12-28

A filing counts from the time the SEC accepted it, in UTC. About a minute for 400 companies.
It ends with a count of the companies checked. Without that line the list is not complete.
"""

import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.research.equity.sec_frames import HEADERS
from app.research.equity.shortlist import read_entries

EQUITY = Path(__file__).resolve().parents[2] / "docs/equity"
ROUTINE = ("3", "4", "5", "144", "424B", "FWP", "S-8", "ARS", "DEFA14A", "SCHEDULE 13G", "SC 13G")


def is_routine(form: str) -> bool:
    base = form.removesuffix("/A")
    return base in ROUTINE or base.startswith(("424B", "SCHEDULE 13G", "SC 13G"))


def since(submissions: dict[str, Any], start: datetime) -> list[tuple[str, str, str, str]]:
    """(accepted, form, items, accession number) for each filing that is not routine, oldest first."""
    for older in submissions["filings"]["files"]:
        if older["filingTo"] >= start.date().isoformat():
            raise ValueError(f"the recent list starts too late, also read {older['name']}")
    recent = submissions["filings"]["recent"]
    columns = ("acceptanceDateTime", "form", "items", "accessionNumber")
    rows = zip(*(recent[name] for name in columns), strict=True)
    return sorted(
        (accepted, form, items, number)
        for accepted, form, items, number in rows
        if not is_routine(form) and datetime.fromisoformat(accepted) >= start
    )


def _submissions(cik: int) -> dict[str, Any]:
    time.sleep(1)  # nine at a time, so under the SEC's ten requests a second
    url = f"https://data.sec.gov/submissions/CIK{cik:010d}.json"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as answer:
        body: dict[str, Any] = json.loads(answer.read())
    return body


def companies(root: Path) -> dict[str, int]:
    return {
        entry.symbol: int(json.loads((root / entry.folder / "margins.json").read_text())["cik"])
        for entry in read_entries(root)
    }


def main(argv: list[str]) -> None:
    start = datetime.fromisoformat(argv[0]).replace(tzinfo=UTC)
    found = companies(EQUITY)
    with ThreadPoolExecutor(9) as pool:
        lists = pool.map(lambda cik: since(_submissions(cik), start), found.values())
        checked = total = 0
        for symbol, filings in zip(found, lists, strict=True):
            checked, total = checked + 1, total + len(filings)
            for filing in filings:
                print(symbol, *filing)
    noun = "filing" if total == 1 else "filings"
    print(f"checked {checked} of {len(found)} companies, {total} {noun}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
