"""FINDING-599: are the pages' growth cases fair next to companies that bought few others?

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-599/growth_without_deals.py REVENUE DEALS``

REVENUE holds FINDING-436's quarterly frames. DEALS is filled with the SEC's yearly frames of cash paid for
companies. SEC filings only; no price or return.
"""

import json
import runpy
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from scripts.business_forecast import estimates, quarterly_revenue  # noqa: E402

from app.research.equity.business_forecast import matched_growth  # noqa: E402
from app.research.equity.sec_frames import fetch_frame  # noqa: E402

BEFORE = runpy.run_path(str(HERE.parent / "FINDING-436" / "growth_history.py"))
EDGES, QUARTERS, later_growth = (
    BEFORE["EDGES"],
    BEFORE["QUARTERS"],
    BEFORE["later_growth"],
)
TAGS = [
    "PaymentsToAcquireBusinessesNetOfCashAcquired",
    "PaymentsToAcquireBusinessesGross",
    "PaymentsToAcquireBusinessesAndInterestInAffiliates",
]
# Cash paid for companies from the starting year to the third year after it, as a part of starting yearly sales.
GROUPS = {"little": (-10.0, 0.02), "some": (0.02, 0.2), "much": (0.2, 1e9)}


def deals(folder: Path, year: int) -> pd.Series:
    """The largest figure each company filed under any of the tags."""
    columns = {}
    for tag in TAGS:
        path = folder / f"{tag}_{year}.json"
        if not path.exists():
            fetch_frame(folder, tag, year)
        rows = json.loads(path.read_text())["data"]
        columns[tag] = pd.Series({r["cik"]: float(r["val"]) for r in rows}, dtype=float)
    return pd.DataFrame(columns).max(axis=1)


def cases(revenue: pd.DataFrame, paid: pd.DataFrame) -> pd.DataFrame:
    parts = []
    for year in range(2012, 2024):
        size = revenue[[f"{year}Q{q}" for q in QUARTERS]].mean(axis=1)
        filed = matched_growth(revenue, year, QUARTERS, least=2)
        filed = filed[size.reindex(filed.index).between(25e6, 5e9)]
        spent = paid.reindex(filed.index)[list(range(year, year + 4))]
        table = filed.to_frame("filed").join(
            later_growth(revenue, year).rename("later")
        )
        table["paid"] = spent.fillna(0.0).sum(axis=1) / (4 * size.reindex(filed.index))
        table["silent"] = spent.isna().all(axis=1)
        parts.append(table.dropna(subset=["later"]).assign(year=year))
    out = pd.concat(parts)
    out["band"] = pd.cut(out["filed"], EDGES)
    return out


def compare(past: pd.DataFrame, pages: pd.DataFrame) -> dict[str, object]:
    """The middle page's place among past companies with the same filed growth."""
    beat, below, bands = [], [], []
    for band, group in past.groupby("band", observed=True):
        mine, later = pages[pages["band"] == band], group["later"]
        beat += [float((later > g).mean()) for g in mine["growth"]]
        below += [float((later < g).mean()) for g in mine["bear_growth"]]
        bands.append(
            {
                "filed_growth": str(band),
                "cases": len(group),
                "later_median": round(float(later.median()), 3),
                "page_base": round(float(mine["growth"].median()), 3),
            }
        )
    return {
        "cases": len(past),
        "companies": int(past.index.nunique()),
        "later_median": round(float(past["later"].median()), 3),
        "history_above_base": round(float(pd.Series(beat).median()), 3),
        "history_below_bear": round(float(pd.Series(below).median()), 3),
        "bands": bands,
    }


def main(revenue_folder: Path, deal_folder: Path) -> None:
    revenue = quarterly_revenue(
        revenue_folder, [f"{y}Q{q}" for y in range(2011, 2027) for q in QUARTERS]
    )
    paid = pd.DataFrame({y: deals(deal_folder, y) for y in range(2012, 2027)})
    past = cases(revenue, paid)
    pages = estimates().dropna(subset=["trend"])
    pages["band"] = pd.cut(pages["trend"], EDGES)
    body: dict[str, object] = {"all": compare(past, pages)}
    for name, (low, high) in GROUPS.items():
        body[name] = compare(past[(past["paid"] > low) & (past["paid"] <= high)], pages)
    little = past[past["paid"] <= GROUPS["little"][1]]
    body["little_and_said_so"] = compare(little[~little["silent"]], pages)
    before_2020 = little[little["year"] <= 2016]
    body["little_ending_by_2019"] = compare(before_2020, pages)
    (HERE / "result.json").write_text(json.dumps(body, indent=1) + "\n")
    for name, part in body.items():
        print(name, {k: v for k, v in part.items() if k != "bands"})  # type: ignore[attr-defined]
        print(pd.DataFrame(part["bands"]).to_string())  # type: ignore[index]


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
