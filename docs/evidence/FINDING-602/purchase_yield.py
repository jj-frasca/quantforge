"""FINDING-602: what do companies earn on the companies they buy?

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-602/purchase_yield.py REVENUE DEALS``

Same folders and three-year stretches as FINDING-601. SEC filings only; no price or return is looked up.
All amounts are divided by sales in the starting year Y. Earnings are the average margin of Y+2 and Y+3 on
Y+3 sales, less the average margin of Y-1 and Y on Y sales, before interest. The fit compares companies with
the same starting year and margin band. "early" is cash paid for companies in Y+1 and Y+2, which the end
figure can show. "after" is cash paid in Y+4 and Y+5: it cannot have earned anything yet, so its slope shows
how much of the early one only says that good companies buy more.
"""

import gzip
import json
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from app.research.equity import base_rates as br  # noqa: E402

BEFORE = runpy.run_path(
    str(HERE.parent / "FINDING-601" / "cases_without_deals.py"), run_name="before"
)
deals, yearly_sales = BEFORE["deals"], BEFORE["yearly_sales"]
CUT, DRAWS, SEED = 0.01, 1000, 602


def stretches(revenue_folder: Path, deal_folder: Path) -> pd.DataFrame:
    source = HERE.parent / "ADR-492" / "windows.json.gz"
    rows = json.loads(gzip.decompress(source.read_bytes()))
    table = pd.DataFrame(rows, columns=["cik", "year", "margin", "ratio"]).dropna()
    sales = yearly_sales(revenue_folder)
    paid = pd.DataFrame({y: deals(deal_folder, y) for y in range(2010, 2026)}).fillna(
        0.0
    )
    paid = paid.reindex(sales.index.union(paid.index)).fillna(0.0)
    size = np.array(
        [sales.at[c, y] for c, y in zip(table.cik, table.year, strict=True)]
    )

    def spent(first: int, last: int) -> np.ndarray:
        found = [
            paid.loc[c, [y + k for k in range(first, last + 1)]].sum()
            if y + last <= 2025
            else np.nan
            for c, y in zip(table.cik, table.year, strict=True)
        ]
        return np.array(found) / size

    table["gain"] = (table["ratio"] - 1) * table["margin"]
    table["early"], table["late"], table["after"] = (
        spent(1, 2),
        spent(3, 3),
        spent(4, 5),
    )
    edges = [low for low, _ in br.BANDS] + [br.BANDS[-1][1]]
    table["cell"] = table["year"].astype(str) + pd.cut(
        table["margin"], edges, right=False, labels=False
    ).astype(str)
    return table


def clipped(values: pd.Series) -> pd.Series:
    return values.clip(values.quantile(CUT), values.quantile(1 - CUT))


def slopes(table: pd.DataFrame, columns: list[str]) -> dict[str, object]:
    """Least squares within cells; the interval redraws whole companies."""
    data = table.dropna(subset=columns)
    data = pd.DataFrame({c: clipped(data[c]) for c in ["gain", *columns]}).join(
        data[["cik", "cell"]]
    )
    names = ["gain", *columns]
    within = data[names] - data.groupby("cell")[names].transform("mean")
    x, y = within[columns].to_numpy(), within["gain"].to_numpy()
    codes, companies = pd.factorize(data["cik"])
    k = len(columns)
    xx = np.zeros((len(companies), k, k))
    xy = np.zeros((len(companies), k))
    np.add.at(xx, codes, x[:, :, None] * x[:, None, :])
    np.add.at(xy, codes, x * y[:, None])
    draw = np.random.default_rng(SEED).multinomial(
        len(companies), np.full(len(companies), 1 / len(companies)), size=DRAWS
    )
    many = np.linalg.solve(
        np.tensordot(draw, xx, 1), np.tensordot(draw, xy, 1)[..., None]
    )[..., 0]
    best = np.linalg.solve(xx.sum(0), xy.sum(0))
    return {
        "stretches": len(data),
        "companies": len(companies),
        **{
            c: {
                "slope": round(float(best[i]), 4),
                "low": round(float(np.quantile(many[:, i], 0.025)), 4),
                "high": round(float(np.quantile(many[:, i], 0.975)), 4),
            }
            for i, c in enumerate(columns)
        },
    }


def main(revenue_folder: Path, deal_folder: Path) -> None:
    table = stretches(revenue_folder, deal_folder)
    same = table.dropna(subset=["after"])
    body = {
        "all": slopes(table, ["early", "late"]),
        "with_later_purchases": slopes(same, ["early", "late", "after"]),
        "ending_by_2019": slopes(table[table["year"] <= 2016], ["early", "late"]),
        "from_2017": slopes(table[table["year"] >= 2017], ["early", "late"]),
    }
    (HERE / "result.json").write_text(json.dumps(body, indent=1) + "\n")
    print(json.dumps(body, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
