"""Freeze the pages' sales estimates, and compare them once with later filings (ADR-527).

No price, return, order or signal. From backend/:
    PYTHONPATH=. uv run python scripts/sales_forecast.py freeze FOLDER
    PYTHONPATH=. uv run python scripts/sales_forecast.py look FOLDER

`freeze` reads the SEC's file of each company, FOLDER/CIK.json. `look` downloads one revenue item for
each frozen company and nothing else. It runs once, and not before its date.
"""

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from app.research.equity.sales_forecast import (
    PAGES,
    RULE,
    YEAR_DAYS,
    expected,
    filed_growth,
    latest_growth,
    sales_look,
)
from app.research.equity.sec_frames import HEADERS

DOCS = Path(__file__).resolve().parents[2] / "docs"
# The pages' estimates, as frozen for ADR-514.
PAGE_ESTIMATES = DOCS / "evidence/ADR-514/estimates.csv"
PAGE_SHA256 = "1044fefe0cf4045e5d16dbe7972f92d1f2e4b9a277ffbeb9f3eef7ecf2757bae"
EVIDENCE = DOCS / "evidence/ADR-527"
FROZEN = EVIDENCE / "forecasts.csv"
SHA256 = "ca98dc66f6c82d01705baaffcf7eb7fcdcf6ed063f5ab91376db879597ccddb3"
KNOWN_BY = date(2026, 12, 26)
YEAR_ENDS = (date(2027, 9, 15), date(2028, 2, 5))
LAST_ENDS = (date(2025, 9, 15), date(2026, 12, 26))
OPENS = date(2028, 5, 1)


def _in_season(end: date) -> bool:
    """Whether the company's year ends between 15 September and 5 February."""
    return (end.month, end.day) >= (9, 15) or (end.month, end.day) <= (2, 5)


def table(folder: Path) -> pd.DataFrame:
    """The companies whose next full year can be judged, with the page's and the rule's forecast."""
    pages = _unchanged(PAGE_ESTIMATES, PAGE_SHA256)
    rows = []
    for symbol, page in pages.iterrows():
        body = json.loads((folder / f"{page['cik']}.json").read_text())["facts"].get("us-gaap", {})
        facts = {tag: item["units"].get("USD", []) for tag, item in body.items()}
        found = latest_growth(facts, KNOWN_BY)
        if found is None or not LAST_ENDS[0] <= found[0].end <= LAST_ENDS[1]:
            continue
        year, trend = found
        if _in_season(year.end):
            rows.append(
                {
                    "symbol": symbol,
                    "cik": page["cik"],
                    "industry": page["industry"],
                    "tag": year.tag,
                    "last_year_end": year.end.isoformat(),
                    "last_report": year.filing,
                    "trend": trend,
                    "page": page["growth"],
                }
            )
    result = pd.DataFrame(rows).set_index("symbol").sort_index()
    result["rule"] = expected(result["trend"], RULE)
    result["lean"] = result["page"] - expected(result["trend"], PAGES)
    return result


def _unchanged(path: Path, sha256: str) -> pd.DataFrame:
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise SystemExit(f"{path.name} has changed since it was frozen")
    # Without this, a company whose symbol is NA would be read as missing.
    return pd.read_csv(path, index_col="symbol", keep_default_na=False, na_values=[""])


def frozen() -> pd.DataFrame:
    return _unchanged(FROZEN, SHA256)


def _fetch(folder: Path, cik: int, tag: str) -> None:
    target = folder / f"{cik}.json"
    if target.exists():
        return
    url = f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/{tag}.json"
    time.sleep(0.5)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
            target.write_bytes(r.read())
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        target.write_text('{"units": {}}')


def year_growth(tag: str, rows: list[dict[str, Any]]) -> float | None:
    """The judged year's growth, from the first yearly report that shows it."""
    found = [
        g
        for g in filed_growth(tag, rows, "10-K", YEAR_DAYS, OPENS)
        if YEAR_ENDS[0] <= g.end <= YEAR_ENDS[1]
    ]
    return min(found, key=lambda g: (g.filed, g.filing)).growth if found else None


def _look(folder: Path) -> None:
    today = datetime.now(UTC).date()
    if today < OPENS:
        raise SystemExit(f"this look opens on {OPENS}")
    target = EVIDENCE / "look.json"
    if target.exists():
        raise SystemExit("this look has already been taken")
    companies = frozen()
    folder.mkdir(parents=True, exist_ok=True)
    jobs = list(zip(companies["cik"].astype(int), companies["tag"], strict=True))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: _fetch(folder, *job), jobs))
    found = {}
    for symbol, (cik, tag) in zip(companies.index, jobs, strict=True):
        body = json.loads((folder / f"{cik}.json").read_text())
        found[symbol] = year_growth(tag, body["units"].get("USD", []))
    outcome = pd.Series(found, dtype=float)
    files = {
        f"{cik}": hashlib.sha256((folder / f"{cik}.json").read_bytes()).hexdigest()
        for cik, _ in jobs
    }
    receipt = {"taken": today.isoformat(), "outcome": outcome.dropna().to_dict(), "files": files}
    try:
        receipt["result"] = sales_look(companies, outcome).model_dump()
    except ValueError as error:
        receipt["no_verdict"] = str(error)
    target.write_text(json.dumps(receipt, indent=1) + "\n")


def _freeze(folder: Path) -> None:
    if FROZEN.exists():
        raise SystemExit("the forecasts are already frozen")
    result = table(folder)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    result.to_csv(FROZEN, float_format="%.6g")
    print(len(result), "companies, sha256", hashlib.sha256(FROZEN.read_bytes()).hexdigest())


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["freeze", "look"])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    (_freeze if args.command == "freeze" else _look)(args.folder)


if __name__ == "__main__":
    main()
