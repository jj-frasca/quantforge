"""Fit ADR-527's two lines, and measure how often its test passes by chance, on past filings.

From backend/: PYTHONPATH=. uv run python ../docs/evidence/ADR-527/check_history.py FOLDER
FOLDER holds the SEC's file of each frozen page company, CIK.json. Nothing after 2026-12-26 is read.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm, rankdata
from scripts.sales_forecast import KNOWN_BY, frozen

from app.research.equity import sales_forecast as sf

SKILLS = (0.0, 0.10, 0.15, 0.20, 0.30)
MISSING = (0.0, 0.08)
YEARS = range(2013, 2025)
REPEATS = 400


def yearly(job: tuple[Path, int]) -> list[dict[str, float]]:
    """Growth in each year, from the first report that shows the year."""
    path, industry = job
    facts = json.loads(path.read_text())["facts"].get("us-gaap", {})
    first: dict[int, sf.Growth] = {}
    for tag in sf.REVENUE:
        rows = facts.get(tag, {}).get("units", {}).get("USD", [])
        for g in sf.filed_growth(tag, rows, "10-K", sf.YEAR_DAYS, KNOWN_BY):
            year = g.end.year - ((g.end.month, g.end.day) <= (2, 5))
            old = first.get(year)
            if old is None or (g.filed, -g.sales) < (old.filed, -old.sales):
                first[year] = g
    return [
        {
            "cik": int(path.stem),
            "industry": industry,
            "year": y,
            "sales": g.sales,
            "growth": g.growth,
        }
        for y, g in first.items()
    ]


def line(trend: pd.Series, result: pd.Series) -> list[float]:
    """The straight line with the smallest typical miss."""
    x = trend.clip(*sf.TREND_RANGE).to_numpy()
    y = result.to_numpy()
    fit = minimize(
        lambda b: np.abs(y - b[0] - b[1] * x).mean(), [0.03, 0.3], method="Nelder-Mead"
    )
    return [round(float(v), 3) for v in fit.x]


def passes(job: tuple[int, float, float, pd.DataFrame]) -> dict[str, float]:
    year, skill, gone, cases = job
    rng = np.random.default_rng([year, int(skill * 100), int(gone * 100)])
    n = len(cases)
    surprise = (cases["next"] - sf.expected(cases["growth"], sf.RULE)).to_numpy()
    normal = norm.ppf((rankdata(surprise) - 0.5) / n)
    _, group = np.unique(cases["industry"], return_inverse=True)
    count = int(group.max()) + 1
    signs = rng.choice([-1.0, 1.0], size=(1999, count))

    def ranks(values: np.ndarray) -> np.ndarray:
        return (rankdata(values) - (len(values) + 1) / 2) * 2 / len(values)

    up = down = 0
    for _ in range(REPEATS):
        # A quarter of the made-up estimate's variation is a view shared by the industry.
        view = 0.5 * rng.normal(size=count)[group] + 0.75**0.5 * rng.normal(size=n)
        lean = skill * normal + (1 - skill**2) ** 0.5 * view
        known = rng.random(n) >= gone
        scores = np.zeros(n)
        scores[known] = ranks(surprise[known])
        scores *= ranks(lean)
        sums = np.bincount(group, weights=scores, minlength=count)
        p = (1 + (np.abs(signs @ sums) >= abs(sums.sum()) - 1e-12).sum()) / 2000
        up += p <= sf.LIMIT and sums.sum() > 0
        down += p <= sf.LIMIT and sums.sum() < 0
    return {
        "year": year,
        "skill": skill,
        "gone": gone,
        "up": up / REPEATS,
        "down": down / REPEATS,
    }


def main(folder: Path) -> None:
    companies = frozen()
    jobs = [
        (folder / f"{c}.json", i)
        for c, i in zip(companies["cik"], companies["industry"])
    ]
    with ProcessPoolExecutor(5) as pool:
        history = pd.DataFrame(
            [row for rows in pool.map(yearly, jobs, chunksize=4) for row in rows]
        )
        after = history.assign(year=history["year"] - 1)[["cik", "year", "growth"]]
        pairs = history.merge(
            after.rename(columns={"growth": "next"}), on=["cik", "year"]
        )
        pairs = pairs[(pairs["sales"] >= 1e8) & (pairs["year"] >= 2010)]
        cases = [
            (year, skill, gone, pairs[pairs["year"] == year])
            for year in YEARS
            for skill in SKILLS
            for gone in MISSING
        ]
        table = pd.DataFrame(pool.map(passes, cases))
    summary = (
        table.groupby(["gone", "skill"])[["up", "down"]]
        .agg(["mean", "min", "max"])
        .round(3)
    )
    result = {
        "cases": len(pairs),
        "companies": int(pairs["cik"].nunique()),
        "rule": line(pairs["growth"], pairs["next"]),
        "pages": line(companies["trend"], companies["page"]),
        "limit": sf.LIMIT,
        "passes": [
            {"missing": gone, "skill": skill}
            | {f"{a}_{b}": float(v) for (a, b), v in row.items()}
            for (gone, skill), row in summary.iterrows()
        ],
    }
    target = Path(__file__).with_name("history.json")
    target.write_text(json.dumps(result, indent=1) + "\n")
    print(target.read_text())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
