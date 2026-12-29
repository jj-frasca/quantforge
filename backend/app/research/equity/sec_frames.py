"""Download one SEC filing item for all companies in one year, or one quarter such as "2026Q3" (ADR-492, ADR-496)."""

import time
import urllib.error
import urllib.request
from pathlib import Path

INSTANT = {"RealEstateInvestmentPropertyNet"}
HEADERS = {"User-Agent": "QuantForge-research-bot"}


def fetch_frame(folder: Path, tag: str, year: int | str) -> None:
    period = f"CY{year}Q4I" if tag in INSTANT else f"CY{year}"
    url = f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/{period}.json"
    time.sleep(0.5)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
            body = r.read()
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        body = b'{"data": []}'  # no filer used this tag in this year
    (folder / f"{tag}_{year}.json").write_bytes(body)
