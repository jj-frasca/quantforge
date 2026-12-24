"""Compare dossier cases with what listed companies did over three years (ADR-492).

SEC filings only; no price, return, order or signal. From backend/:
    PYTHONPATH=. uv run python scripts/dossier_base_rates.py fetch <empty folder>
    PYTHONPATH=. uv run python scripts/dossier_base_rates.py windows <folder> <windows.json.gz>
    PYTHONPATH=. uv run python scripts/dossier_base_rates.py report <windows.json.gz> <report.json>
"""

import gzip
import json
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
from typing import Any

from app.research.equity import base_rates as br
from app.research.equity.scenario import DossierInputs

EQUITY = Path(__file__).resolve().parents[2] / "docs" / "equity"
YEARS = range(2009, 2026)
START_YEARS = range(2010, 2023)
INSTANT = {"RealEstateInvestmentPropertyNet"}
TAGS = (
    *br.REVENUE,
    *br.OPERATING_CASH,
    *br.CAPITAL_SPENDING,
    *br.STOCK_PAY,
    *br.INTEREST,
    *br.EXCLUDED_IF_REPORTED,
)
HEADERS = {"User-Agent": "QuantForge-research-bot"}
DRAWS, SEED = 1000, 492


def _fetch(folder: Path, tag: str, year: int) -> None:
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


def fetch(folder: Path) -> None:
    if any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")
    jobs = [(folder, tag, year) for tag in TAGS for year in YEARS]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: _fetch(*job), jobs))


def build_windows(folder: Path) -> list[br.Window]:
    values: dict[int, dict[int, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    for tag in TAGS:
        for year in YEARS:
            for row in json.loads((folder / f"{tag}_{year}.json").read_text())["data"]:
                values[row["cik"]][year][tag] = float(row["val"])
    windows = []
    for cik, by_year in sorted(values.items()):
        rows = {y: r for y, v in by_year.items() if (r := br.owner_earnings(v)) is not None}
        excluded = {y for y, v in by_year.items() if any(t in v for t in br.EXCLUDED_IF_REPORTED)}
        windows += br.company_windows(cik, rows, excluded, START_YEARS)
    return windows


def _score(windows: list[br.Window], margin: float, ratio: float) -> dict[str, Any]:
    share = br.share_at_least(windows, margin, ratio)
    interval = br.share_interval(windows, margin, ratio, DRAWS, SEED)
    return {"ratio": ratio, **share._asdict(), "interval": interval}


def _stress(folder: Path) -> float | None:
    paths = list(folder.glob("inputs-*.json"))
    ratios = [
        br.case_ratio(inputs, name)
        for inputs in (DossierInputs.model_validate_json(p.read_text()) for p in paths)
        for name in inputs.cases
    ]
    return min(ratios, default=None)


def report(windows: list[br.Window]) -> dict[str, Any]:
    dossiers: dict[str, Any] = {}
    at_price: dict[str, Any] = {}
    left_out: dict[str, str] = {}
    for path in sorted(EQUITY.glob("*/inputs.json")):
        inputs = DossierInputs.model_validate_json(path.read_text())
        name, margin = path.parent.name, inputs.current_margin
        if inputs.years != 3 or not br.BANDS[0][0] <= margin < br.BANDS[-1][1]:
            left_out[name] = f"{inputs.years} years, margin {margin}"
            continue
        ratios = {case: br.case_ratio(inputs, case) for case in inputs.cases}
        stress = _stress(path.parent)
        if stress is not None and stress < ratios["base"]:
            ratios["stress"] = stress
        dossiers[name] = {case: _score(windows, margin, r) for case, r in ratios.items()}
        at_price[name] = {
            label: _score(windows, margin, br.ratio_needed(inputs, "base", hurdle))
            for label, hurdle in (("beats_index", inputs.index_return), ("keeps_money", 0.0))
        }
    summary = {}
    for case in ("bear", "stress", "base", "bull"):
        rows = [d[case] for d in dossiers.values() if case in d]
        summary[case] = {
            "dossiers": len(rows),
            **{
                f"median_{k}": median(r[k] for r in rows) for k in ("ratio", "share", "low", "high")
            },
        }
    by_year = {}
    for year in START_YEARS:
        subset = [w for w in windows if w.year == year]
        by_year[year] = {
            case: median(
                br.share_at_least(
                    subset,
                    DossierInputs.model_validate_json(
                        (EQUITY / name / "inputs.json").read_text()
                    ).current_margin,
                    d[case]["ratio"],
                ).share
                for name, d in dossiers.items()
                if case in d
            )
            for case in ("stress", "base")
        }
    known = [w for w in windows if w.ratio is not None]
    return {
        "windows": len(windows),
        "windows_with_an_end": len(known),
        "companies": len({w.cik for w in windows}),
        "summary": summary,
        "median_share_by_start_year": by_year,
        "left_out": left_out,
        "unplanned_at_todays_price": {
            "median_beats_index": median(d["beats_index"]["share"] for d in at_price.values()),
            "median_keeps_money": median(d["keeps_money"]["share"] for d in at_price.values()),
            "dossiers": at_price,
        },
        "dossiers": dossiers,
    }


def main(argv: list[str]) -> None:
    match argv:
        case ["fetch", folder]:
            fetch(Path(folder))
        case ["windows", folder, target]:
            rows = [list(w) for w in build_windows(Path(folder))]
            Path(target).write_bytes(gzip.compress(json.dumps(rows).encode(), mtime=0))
        case ["report", source, target]:
            rows = json.loads(gzip.decompress(Path(source).read_bytes()))
            result = report([br.Window(*row) for row in rows])
            Path(target).write_text(json.dumps(result, indent=1) + "\n")
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
