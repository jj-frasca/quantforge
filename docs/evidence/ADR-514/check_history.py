"""ADR-514: false-pass rate and power of the two tests, on filings from 2013 to 2026.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/ADR-514/check_history.py FOLDER INDUSTRY_CSV``

FOLDER holds the SEC's quarterly revenue frames for 2012 to 2026. INDUSTRY_CSV has every filer's number and industry
code. Made-up estimates follow the simple rule, share luck within an industry, and know a set part of what the rule
misses ("skill"). Writes history.json beside this file. No price and no page estimate is used.
"""

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from scripts.business_forecast import quarterly_revenue  # noqa: E402

from app.research.equity.business_forecast import added_value, matched_growth  # noqa: E402

SKILLS = {0.0: 700, 0.1: 150, 0.15: 150, 0.2: 150, 0.3: 150}
COMPANIES = 330
LIKE_RULE = {
    "growth": 0.5,
    "margin": 0.75,
}  # rank correlation of the pages with the rule
SAME_INDUSTRY = 0.3


def ranks(values: np.ndarray) -> np.ndarray:
    order = np.argsort(np.argsort(values)).astype(float)
    return (order - order.mean()) / order.std()


def cases(
    table: pd.DataFrame, rules: list[str], like: float, seed: int
) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    shares = {}
    for skill, times in SKILLS.items():
        passes = 0
        for _ in range(times):
            t = table.sample(
                min(COMPANIES, len(table)), random_state=int(rng.integers(2**31))
            )
            x = np.column_stack(
                [np.ones(len(t)), *(ranks(t[r].to_numpy()) for r in rules)]
            )
            y = ranks(t["outcome"].to_numpy())
            unknown = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
            _, group = np.unique(t["industry"], return_inverse=True)
            shared = rng.standard_normal(group.max() + 1)[group]
            luck = np.sqrt(SAME_INDUSTRY) * shared
            luck += np.sqrt(1 - SAME_INDUSTRY) * rng.standard_normal(len(t))
            own = skill * unknown / unknown.std() + np.sqrt(1 - skill**2) * luck
            made_up = like * x[:, 1:].mean(axis=1) + np.sqrt(1 - like**2) * own
            passes += added_value(
                t["outcome"], t[rules], pd.Series(made_up, index=t.index), t["industry"]
            ).passed
        shares[str(skill)] = passes / times
    return shares


def job(
    item: tuple[str, int, pd.DataFrame, list[str]],
) -> tuple[str, int, int, dict[str, float]]:
    name, year, table, rules = item
    return name, year, len(table), cases(table, rules, LIKE_RULE[name], year)


def main(folder: Path, industry: Path) -> None:
    codes = pd.read_csv(industry, header=None, index_col=0)[1] // 100
    revenue = quarterly_revenue(
        folder, [f"{y}Q{q}" for y in range(2012, 2027) for q in (1, 2, 3)]
    )
    saved = json.loads(
        gzip.decompress(
            (HERE.parent / "ADR-496/margins-dossier-tags.json.gz").read_bytes()
        )
    )
    margins = pd.DataFrame(
        {int(c): {int(y): m for y, m in v.items()} for c, v in saved.items()}
    ).T
    items = []
    for year in range(2013, 2026):
        size = revenue[[f"{year}Q{q}" for q in (1, 2, 3)]].mean(axis=1)
        table = pd.DataFrame(
            {
                "trend": matched_growth(revenue, year, (1, 2, 3), least=2),
                "outcome": matched_growth(revenue, year + 1, (1, 2), least=1),
                "industry": codes,
            }
        ).dropna()
        table = table[size.reindex(table.index).between(25e6, 5e9)]
        items.append(("growth", year, table, ["trend"]))
        if year < 2025:
            past = margins[list(range(year - 4, year + 1))].dropna()
            table = pd.DataFrame(
                {
                    "latest": past[year],
                    "before": past[year - 1],
                    "average": past.mean(axis=1),
                    "outcome": margins[year + 1],
                    "industry": codes,
                }
            ).dropna()
            items.append(("margin", year, table, ["latest", "before", "average"]))
    with ProcessPoolExecutor(7) as pool:
        found = list(pool.map(job, items))
    body: dict[str, object] = {}
    for name in LIKE_RULE:
        rows = [(y, n, s) for k, y, n, s in found if k == name]
        body[name] = {
            "average": {
                k: round(float(np.mean([s[k] for _, _, s in rows])), 3)
                for k in rows[0][2]
            },
            "by_year": {y: {"companies": n, "passes": s} for y, n, s in rows},
        }
        print(
            name,
            body[name]["average"],
            "worst false pass",
            max(s["0.0"] for _, _, s in rows),
        )  # type: ignore[index]
    (HERE / "history.json").write_text(json.dumps(body, indent=1) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
