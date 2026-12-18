"""Fetch SEC Financial Statement Data Sets quarters for ADR-480's filings and SIC, and pin them.

Usage (from the repo root): python3 -I docs/evidence/ADR-480/fetch_fsds.py <store dir>

Zips go to the store (outside the repository; about 4 GB). The manifest beside this file lists each
quarter's URL, size and SHA-256. Nothing inside a zip is opened: no GP value is read before the run.
An existing zip is re-hashed, never re-downloaded.
"""

import hashlib
import json
import pathlib
import sys
import time
import urllib.request

BASE = "https://www.sec.gov/files/dera/data/financial-statement-data-sets"
AGENT = "QuantForge-research-bot"
QUARTERS = [f"{y}q{q}" for y in range(2009, 2027) for q in range(1, 5)]
QUARTERS = QUARTERS[: QUARTERS.index("2026q2") + 1]
MANIFEST = pathlib.Path(__file__).with_name("fsds-manifest.json")


def fetch(url: str, target: pathlib.Path) -> None:
    partial = target.with_suffix(".part")
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with (
        urllib.request.urlopen(request, timeout=300) as response,
        partial.open("wb") as out,
    ):
        while chunk := response.read(1 << 20):
            out.write(chunk)
    partial.rename(target)


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def main(store: pathlib.Path) -> None:
    store.mkdir(parents=True, exist_ok=True)
    quarters = {}
    for quarter in QUARTERS:
        url = f"{BASE}/{quarter}.zip"
        target = store / f"{quarter}.zip"
        if not target.exists():
            fetch(url, target)
            time.sleep(1.0)
        quarters[quarter] = {
            "url": url,
            "bytes": target.stat().st_size,
            "sha256": sha256(target),
        }
        print(quarter, quarters[quarter]["bytes"], flush=True)
    MANIFEST.write_text(
        json.dumps(
            {
                "adr": "ADR-480 §2.10 and ADR-454 implementation choice 12: FSDS quarters for "
                "filings and SIC, pinned before any GP value is read",
                "retrieved": time.strftime("%Y-%m-%d", time.gmtime()),
                "quarters": quarters,
            },
            indent=1,
        )
        + "\n"
    )


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
