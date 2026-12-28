"""FINDING-436: do the pages' growth cases fit what similar companies went on to do?

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-436/growth_history.py FOLDER``

FOLDER holds the SEC's quarterly revenue frames for 2011 to 2026. SEC filings only; no price or return.
"""

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from scripts.business_forecast import estimates, quarterly_revenue  # noqa: E402

from app.research.equity.business_forecast import matched_growth  # noqa: E402

EDGES = [-1.0, -0.1, -0.05, 0.0, 0.03, 0.06, 0.1, 0.15, 0.25, float("inf")]
QUARTERS = (1, 2, 3)


def later_growth(revenue: pd.DataFrame, year: int) -> pd.Series:
    """Yearly growth over the next three years, on quarters filed in both years."""
    now = revenue[[f"{year}Q{q}" for q in QUARTERS]]
    later = revenue[[f"{year + 3}Q{q}" for q in QUARTERS]]
    both = now.notna().to_numpy() & later.notna().to_numpy()
    top, bottom = later.where(both).sum(axis=1), now.where(both).sum(axis=1)
    kept = (both.sum(axis=1) >= 2) & (top > 0) & (bottom > 0)
    return (top[kept] / bottom[kept]) ** (1 / 3) - 1


def main(folder: Path) -> None:
    revenue = quarterly_revenue(
        folder, [f"{y}Q{q}" for y in range(2011, 2027) for q in QUARTERS]
    )
    parts, lost, started = [], 0, 0
    for year in range(2012, 2024):
        size = revenue[[f"{year}Q{q}" for q in QUARTERS]].mean(axis=1)
        filed = matched_growth(revenue, year, QUARTERS, least=2)
        filed = filed[size.reindex(filed.index).between(25e6, 5e9)]
        table = filed.to_frame("filed").join(
            later_growth(revenue, year).rename("later")
        )
        started, lost = started + len(table), lost + int(table["later"].isna().sum())
        parts.append(table.dropna().assign(year=year))
    past = pd.concat(parts)
    past["band"] = pd.cut(past["filed"], EDGES)
    pages = estimates().dropna(subset=["trend"])
    pages["band"] = pd.cut(pages["trend"], EDGES)
    bands, below, above, beat = [], [], [], []
    for band, group in past.groupby("band", observed=True):
        mine = pages[pages["band"] == band]
        later = group["later"]
        below += [float((later < g).mean()) for g in mine["bear_growth"]]
        above += [float((later > g).mean()) for g in mine["bull_growth"]]
        beat += [float((later > g).mean()) for g in mine["growth"]]
        low, middle, high = later.quantile([0.25, 0.5, 0.75])
        bands.append(
            {
                "filed_growth": str(band),
                "cases": len(group),
                "later_quarter": round(low, 3),
                "later_median": round(middle, 3),
                "later_three_quarters": round(high, 3),
                "pages": len(mine),
                "page_bear": round(mine["bear_growth"].median(), 3),
                "page_base": round(mine["growth"].median(), 3),
                "page_bull": round(mine["bull_growth"].median(), 3),
            }
        )
    by_year = past.groupby("year")["later"].median().round(3)
    body = {
        "cases": len(past),
        "companies": int(past.index.nunique()),
        "no_later_figure": lost,
        "started": started,
        "bands": bands,
        "later_median_by_start_year": {
            int(str(y)): float(v) for y, v in by_year.items()
        },
        "history_below_bear": round(float(pd.Series(below).median()), 3),
        "history_above_base": round(float(pd.Series(beat).median()), 3),
        "history_above_bull": round(float(pd.Series(above).median()), 3),
        "pages": len(pages),
    }
    (HERE / "growth.json").write_text(json.dumps(body, indent=1) + "\n")
    print(pd.DataFrame(bands).to_string())
    print({k: v for k, v in body.items() if k != "bands"})


if __name__ == "__main__":
    main(Path(sys.argv[1]))
