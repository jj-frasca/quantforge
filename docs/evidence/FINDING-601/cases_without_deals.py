"""FINDING-601: how often did companies that bought few others do as well as the pages' cases?

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-601/cases_without_deals.py REVENUE DEALS``

REVENUE is filled with the SEC's yearly sales frames, DEALS with its frames of cash paid for companies.
The three-year stretches are ADR-492's own file. SEC filings only; no price or return is looked up.
"""

import gzip
import json
import runpy
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from scripts.dossier_base_rates import EQUITY, START_YEARS, _stress  # noqa: E402

from app.research.equity import base_rates as br  # noqa: E402
from app.research.equity.scenario import DossierInputs  # noqa: E402
from app.research.equity.sec_frames import fetch_frame  # noqa: E402

BEFORE = runpy.run_path(
    str(HERE.parent / "FINDING-599" / "growth_without_deals.py"), run_name="before"
)
deals, GROUPS, TAGS = BEFORE["deals"], BEFORE["GROUPS"], BEFORE["TAGS"]


def yearly_sales(folder: Path) -> pd.DataFrame:
    jobs = [(folder, t, y) for t in br.REVENUE for y in START_YEARS]
    missing = [j for j in jobs if not (folder / f"{j[1]}_{j[2]}.json").exists()]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: fetch_frame(*job), missing))
    columns = {}
    for year in START_YEARS:
        tags = {}
        for tag in br.REVENUE:
            rows = json.loads((folder / f"{tag}_{year}.json").read_text())["data"]
            tags[tag] = pd.Series(
                {r["cik"]: float(r["val"]) for r in rows}, dtype=float
            )
        columns[year] = pd.DataFrame(tags).max(axis=1)
    return pd.DataFrame(columns)


def pages() -> dict[str, tuple[float, dict[str, float]]]:
    """Each page's margin, and the owner earnings after three years (today = 1) that each question asks for."""
    out = {}
    for path in sorted(EQUITY.glob("*/inputs.json")):
        page = DossierInputs.model_validate_json(path.read_text())
        margin = page.current_margin
        if page.years != 3 or not br.BANDS[0][0] <= margin < br.BANDS[-1][1]:
            continue
        asked = {case: br.case_ratio(page, case) for case in page.cases}
        stress = _stress(path.parent)
        if stress is not None and stress < asked["base"]:
            asked["stress"] = stress
        asked["beats_index"] = br.ratio_needed(page, "base", page.index_return)
        asked["keeps_money"] = br.ratio_needed(page, "base", 0.0)
        out[path.parent.name] = (margin, asked)
    return out


def summary(
    windows: list[br.Window], asked: dict[str, tuple[float, dict[str, float]]]
) -> dict[str, object]:
    """As `br.share_at_least`, for all pages at once: share of the same margin band that did as well."""
    known = [w for w in windows if w.ratio is not None]
    ends = [
        np.sort([w.ratio for w in known if low <= w.start_margin < high])
        for low, high in br.BANDS
    ]
    rows = {}
    for name, (margin, ratios) in asked.items():
        band = ends[
            next(i for i, (low, high) in enumerate(br.BANDS) if low <= margin < high)
        ]
        rows[name] = {
            k: 1 - float(np.searchsorted(band, r, side="left")) / len(band)
            for k, r in ratios.items()
        }
    table = pd.DataFrame(rows).T
    return {
        "windows": len(windows),
        "no_end_figure": round(1 - len(known) / len(windows), 3),
        "companies": len({w.cik for w in windows}),
        "median_ratio": round(median(w.ratio for w in known if w.ratio is not None), 3),
        "ratio_by_band": [round(float(np.median(e)), 3) for e in ends],
        "did_as_well": table.median().round(3).to_dict(),
        "beats_index_by_page": table["beats_index"].round(3).to_dict(),
    }


def main(revenue_folder: Path, deal_folder: Path) -> None:
    source = HERE.parent / "ADR-492" / "windows.json.gz"
    windows = [
        br.Window(*row) for row in json.loads(gzip.decompress(source.read_bytes()))
    ]
    sales = yearly_sales(revenue_folder)
    paid = pd.DataFrame({y: deals(deal_folder, y) for y in range(2010, 2026)})
    paid = paid.reindex(sales.index.union(paid.index))
    lookup = {y: paid[list(range(y, y + 4))].sum(axis=1).to_dict() for y in START_YEARS}
    filed = {
        y: paid[list(range(y, y + 4))].notna().any(axis=1).to_dict()
        for y in START_YEARS
    }
    size = {y: sales[y].to_dict() for y in START_YEARS}
    asked = pages()
    parts = [lookup[w.year].get(w.cik, 0.0) / size[w.year][w.cik] for w in windows]
    body: dict[str, object] = {"all": summary(windows, asked)}
    for name, (low, high) in GROUPS.items():
        body[name] = summary(
            [w for w, p in zip(windows, parts, strict=True) if low < p <= high], asked
        )
    body["little_and_said_so"] = summary(
        [
            w
            for w, p in zip(windows, parts, strict=True)
            if p <= GROUPS["little"][1] and filed[w.year].get(w.cik, False)
        ],
        asked,
    )
    # Two checks that do not sort on what happened later.
    late = [w for w in windows if w.year >= 2012]
    before = {
        y: paid[[y - 2, y - 1, y]].sum(axis=1).to_dict()
        for y in START_YEARS
        if y >= 2012
    }
    body["from_2012"] = summary(late, asked)
    body["little_in_the_three_years_before"] = summary(
        [
            w
            for w in late
            if before[w.year].get(w.cik, 0.0) / size[w.year][w.cik]
            <= GROUPS["little"][1]
        ],
        asked,
    )
    # A buyer's later earnings less a yearly cost on the money it spent on companies.
    for cost in (0.05, 0.08):
        body[f"purchases_cost_{cost:.0%}_a_year"] = summary(
            [
                w
                if w.ratio is None
                else w._replace(ratio=w.ratio - cost * p / w.start_margin)
                for w, p in zip(windows, parts, strict=True)
            ],
            asked,
        )
    for name in list(asked)[::40]:
        margin, wanted = asked[name]
        exact = br.share_at_least(windows, margin, wanted["beats_index"]).share
        found = body["all"]["beats_index_by_page"][name]  # type: ignore[index]
        assert abs(exact - found) < 0.001, name
    (HERE / "result.json").write_text(json.dumps(body, indent=1) + "\n")
    for name, part in body.items():
        print(name, {k: v for k, v in part.items() if k != "beats_index_by_page"})  # type: ignore[attr-defined]


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
