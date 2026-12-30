"""FINDING-603: what became of the past companies without an end figure, and does it change FINDING-601?

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-603/missing_ends.py REVENUE DEALS LISTS``

REVENUE and DEALS are FINDING-601's folders. LISTS is filled with the SEC's filing list of each company that
lacks an end figure. Only form names, item numbers and dates are read. No price or return is looked up.
"""

import gzip
import json
import runpy
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from app.research.equity import base_rates as br  # noqa: E402
from app.research.equity.sec_frames import HEADERS  # noqa: E402

BEFORE = runpy.run_path(
    str(HERE.parent / "FINDING-601" / "cases_without_deals.py"), run_name="before"
)
deals, yearly_sales, pages = BEFORE["deals"], BEFORE["yearly_sales"], BEFORE["pages"]
ANNUAL = {"10-K", "10-K405", "10-KT", "20-F", "40-F"}
MERGER = {"DEFM14A", "PREM14A", "DEFM14C", "PREM14C", "SC 14D9", "SC 13E3"}
COST = 0.08


def filings(folder: Path, cik: int) -> pd.DataFrame:
    path = folder / f"CIK{cik:010d}.json"
    if not path.exists():
        time.sleep(0.15)
        request = urllib.request.Request(
            f"https://data.sec.gov/submissions/{path.name}", headers=HEADERS
        )
        with urllib.request.urlopen(request, timeout=60) as reply:
            path.write_bytes(reply.read())
    recent = json.loads(path.read_text())["filings"]["recent"]
    return pd.DataFrame(
        {k: recent[k] for k in ("filingDate", "reportDate", "form", "items")}
    )


def became(table: pd.DataFrame, year: int) -> str:
    """Why a stretch starting in `year` has no figure for its second and third year after."""
    annual = table[table["form"].isin(ANNUAL)]
    ends = annual["reportDate"].where(annual["reportDate"] != "", annual["filingDate"])
    if len(ends) and ends.max() >= f"{year + 3}-06-01":
        return "kept filing"
    near = table[table["filingDate"].between(f"{year}-06-01", f"{year + 5}-01-01")]
    items = {item for row in near["items"].fillna("") for item in row.split(",")}
    if "1.03" in items:
        return "bankrupt"
    if "5.01" in items or near["form"].isin(MERGER).any():
        return "bought"
    return "not seen"


def shares(
    known: dict[int, list[float]],
    lost: dict[int, Counter[str]],
    asked: dict[str, tuple[float, dict[str, float]]],
    met: set[str],
    missed: set[str],
) -> dict[str, float]:
    """Typical share that did as well, with some fates counted as having met or missed every case."""
    rows = []
    for margin, ratios in asked.values():
        band = br._band(margin)
        assert band is not None
        up = sum(lost[band][k] for k in met)
        size = len(known[band]) + up + sum(lost[band][k] for k in missed)
        ends = np.array(known[band])
        rows.append(
            {k: (int((ends >= r).sum()) + up) / size for k, r in ratios.items()}
        )
    return pd.DataFrame(rows).median().round(3).to_dict()


def main(revenue_folder: Path, deal_folder: Path, lists: Path) -> None:
    source = HERE.parent / "ADR-492" / "windows.json.gz"
    windows = [
        br.Window(*row) for row in json.loads(gzip.decompress(source.read_bytes()))
    ]
    sales = yearly_sales(revenue_folder)
    paid = pd.DataFrame({y: deals(deal_folder, y) for y in range(2010, 2026)}).fillna(
        0.0
    )
    spent = {
        y: paid[list(range(y, y + 4))].sum(axis=1).to_dict()
        for y in {w.year for w in windows}
    }
    size = {y: sales[y].to_dict() for y in sales}
    known: dict[int, list[float]] = defaultdict(list)
    lost: dict[int, Counter[str]] = defaultdict(Counter)
    rows, seen = [], {}
    for w in windows:
        band = br._band(w.start_margin)
        assert band is not None
        if w.ratio is not None:
            part = spent[w.year].get(w.cik, 0.0) / size[w.year][w.cik]
            known[band].append(w.ratio - COST * part / w.start_margin)
            continue
        if w.cik not in seen:
            seen[w.cik] = filings(lists, w.cik)
        fate = became(seen[w.cik], w.year)
        lost[band][fate] += 1
        rows.append((w.cik, w.year, band, fate))
    pd.DataFrame(rows, columns=["cik", "year", "band", "became"]).to_csv(
        HERE / "fates.csv", index=False, lineterminator="\n"
    )
    asked, bad = pages(), {"bankrupt", "not seen"}
    everything = {"bought", "kept filing", *bad}
    total = sum(lost.values(), Counter())
    body = {
        "stretches": len(windows),
        "without_end": total.total(),
        "became": dict(total.most_common()),
        "by_band": {str(b): dict(lost[b]) for b in sorted(lost)},
        "leaving_them_out": shares(known, lost, asked, set(), set()),
        "failures_missed": shares(known, lost, asked, set(), bad),
        "failures_and_bought_missed": shares(
            known, lost, asked, set(), bad | {"bought"}
        ),
        "failures_missed_bought_met": shares(known, lost, asked, {"bought"}, bad),
        "all_missed": shares(known, lost, asked, set(), everything),
        "all_met": shares(known, lost, asked, everything, set()),
    }
    (HERE / "result.json").write_text(json.dumps(body, indent=1) + "\n")
    print(json.dumps(body, indent=1))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
