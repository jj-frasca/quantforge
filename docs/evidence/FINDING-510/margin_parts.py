"""Does an unusual margin last longer when profit explains it? (FINDING-510)

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-510/margin_parts.py FRAMES NET_INCOME TICKERS
FRAMES holds the yearly files of ADR-496, NET_INCOME those of NetIncomeLoss, and TICKERS is the
SEC's company_tickers.json. The rule and the judged years were fixed before the first run.
"""

import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scripts.margin_persistence import TAGS, YEARS

from app.research.equity import base_rates as br
from app.research.equity.margin_history import DOSSIER_TAGS, dossier_earnings

EVIDENCE = Path(__file__).resolve().parents[1]
ROSTERS = (
    "ADR-418/cohort.json.gz",
    "ADR-442/cohort.json.gz",
    "ADR-448/cohort-1.json.gz",
)
# Roster names that are no longer in the SEC's ticker file: AES, AvalonBay, Electronic Arts, Equity
# Residential, Kenvue, Paramount (old and new), Bio-Techne and Warner Bros. Discovery.
UNLISTED = {874761, 915912, 712515, 906107, 1944048, 813828, 2041610, 842023, 1437107}
PARTS = ["profit", "equipment", "rest"]
FITTED, JUDGED = range(2013, 2019), range(2019, 2023)
DRAWS, SEED, NEEDED = 2000, 510, 0.001


def sealed(tickers: Path) -> set[int]:
    names = set()
    for file in ROSTERS:
        body = json.loads(gzip.decompress((EVIDENCE / file).read_bytes()))
        names |= {r if isinstance(r, str) else r["symbol"] for r in body["full_roster"]}
    rows = json.loads(tickers.read_text()).values()
    found = {row["ticker"]: int(row["cik_str"]) for row in rows}
    print(
        "sealed names without a company number:",
        sorted(n for n in names if n not in found),
    )
    return UNLISTED | {found[name] for name in names if name in found}


def yearly(
    frames: Path, net_income: Path, skipped: set[int]
) -> dict[int, pd.DataFrame]:
    """Margin and its parts for each company and year, as shares of revenue."""
    items: dict[int, dict[int, dict[str, float]]] = defaultdict(
        lambda: defaultdict(dict)
    )
    for tag in (*TAGS, *DOSSIER_TAGS, "NetIncomeLoss"):
        folder = net_income if tag == "NetIncomeLoss" else frames
        for year in YEARS:
            for row in json.loads((folder / f"{tag}_{year}.json").read_text())["data"]:
                if row["cik"] not in skipped:
                    items[row["cik"]][year][tag] = float(row["val"])
    result = {}
    for cik, years in items.items():
        if any(tag in row for row in years.values() for tag in br.EXCLUDED_IF_REPORTED):
            continue
        rows = {}
        for year, row in years.items():
            found = dossier_earnings(row)
            spent = max((row[t] for t in br.CAPITAL_SPENDING if t in row), default=None)
            if found is None or spent is None or "NetIncomeLoss" not in row:
                continue
            if br.REVENUE_RANGE[0] <= found[0] <= br.REVENUE_RANGE[1]:
                profit, equipment = row["NetIncomeLoss"] / found[0], -spent / found[0]
                margin = found[1] / found[0]
                rows[year] = (margin, profit, equipment, margin - profit - equipment)
        if rows:
            result[cik] = pd.DataFrame.from_dict(
                rows, orient="index", columns=["margin", *PARTS]
            )
    return result


def cases(companies: dict[int, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for cik, table in companies.items():
        for year in (*FITTED, *JUDGED):
            span = [year - k for k in range(5)]
            if (
                not set(span) <= set(table.index)
                or not 0.02 <= table.at[year, "margin"] < 0.40
            ):
                continue
            average = table.loc[span].mean()
            gaps = table.loc[year] - average
            parts = gaps[PARTS].clip(-0.2, 0.2)
            later = table["margin"].get(year + 3)
            rows.append(
                {"cik": cik, "year": year, "gap": gaps["margin"], **parts}
                | {"change": None if later is None else later - average["margin"]}
            )
    return pd.DataFrame(rows)


def fit(table: pd.DataFrame, columns: list[str]) -> np.ndarray:
    """Weights with the smallest sum of absolute misses; the first is the constant."""
    x = np.column_stack([np.ones(len(table)), table[columns]])
    n, k = x.shape
    cost = np.r_[np.zeros(k), np.ones(2 * n)]
    equal = np.hstack([x, np.eye(n), -np.eye(n)])
    bounds = [(None, None)] * k + [(0, None)] * (2 * n)
    answer = linprog(
        cost, A_eq=equal, b_eq=table["change"], bounds=bounds, method="highs"
    )
    return np.asarray(answer.x[:k])


def misses(table: pd.DataFrame, columns: list[str], weights: np.ndarray) -> np.ndarray:
    return np.abs(
        table["change"] - weights[0] - table[columns].to_numpy() @ weights[1:]
    ).to_numpy()


def main(frames: Path, net_income: Path, tickers: Path) -> None:
    table = cases(yearly(frames, net_income, sealed(tickers)))
    known = table.dropna(subset=["change"]).astype({"change": float})
    past = known[known["year"].isin(FITTED)]
    judged = known[known["year"].isin(JUDGED)].reset_index(drop=True)
    one, split = fit(past, ["gap"]), fit(past, PARTS)
    miss = {
        "one": misses(judged, ["gap"], one),
        "split": misses(judged, PARTS, split),
        "halfway": np.abs(judged["change"] - judged["gap"] / 2).to_numpy(),
        "latest": np.abs(judged["change"] - judged["gap"]).to_numpy(),
        "average": np.abs(judged["change"]).to_numpy(),
    }
    members = list(judged.groupby("cik").indices.values())
    rng = np.random.default_rng(SEED)
    draws = []
    for _ in range(DRAWS):
        rows = np.concatenate(
            [members[i] for i in rng.integers(len(members), size=len(members))]
        )
        draws.append(np.median(miss["split"][rows]) - np.median(miss["one"][rows]))
    low, high = np.quantile(draws, [0.025, 0.975])
    difference = float(np.median(miss["split"]) - np.median(miss["one"]))
    result = {
        "fitted": {"cases": len(past), "companies": int(past["cik"].nunique())},
        "judged": {"cases": len(judged), "companies": len(members)},
        "without_later": int(table["change"].isna().sum()),
        "one": one.round(4).tolist(),
        "split": dict(zip(["constant", *PARTS], split.round(4).tolist(), strict=True)),
        "split_good_gaps": fit(past[past["gap"] > 0], PARTS).round(4).tolist(),
        "typical_miss": {
            name: round(float(np.median(v)), 5) for name, v in miss.items()
        },
        "split_less_one": [round(v, 5) for v in (difference, float(low), float(high))],
        "useful": bool(high < 0 and difference <= -NEEDED),
    }
    target = Path(__file__).with_name("result.json")
    target.write_text(json.dumps(result, indent=1) + "\n")
    print(target.read_text())


if __name__ == "__main__":
    main(*(Path(a) for a in sys.argv[1:4]))
