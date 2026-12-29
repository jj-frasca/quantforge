"""Do the pages' growth and margin estimates add anything to a simple rule? (ADR-514)

Uses SEC filings only: no price, return, order or portfolio.
"""

import json
from collections.abc import Mapping, Sequence
from math import sqrt
from pathlib import Path

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict
from scipy import stats

from app.research.equity.forecast_record import SECOND_SHARES
from app.research.equity.scenario import DossierInputs
from app.research.equity.shortlist import read_entries

Array = npt.NDArray[np.float64]
LIMIT = 0.015
MIN_COMPANIES = 200
MOST_MISSING = 0.25
TREND_YEAR, OUTCOME_YEAR = 2026, 2027
AVERAGE_YEARS = 5


class AddedValue(BaseModel):
    model_config = ConfigDict(frozen=True)

    companies: int
    industries: int
    weight: float
    p: float
    passed: bool


class Look(BaseModel):
    model_config = ConfigDict(frozen=True)

    answer: AddedValue
    missing: int
    typical_gap: float  # median of the result less the estimate
    typical_miss: float
    rule_miss: float
    below_bear: float | None
    above_bull: float | None


def matched_growth(
    revenue: pd.DataFrame, year: int, quarters: Sequence[int], least: int
) -> pd.Series:
    """Growth on the year before, over the quarters that a company filed in both years."""
    now = revenue.reindex(columns=[f"{year}Q{q}" for q in quarters])
    before = revenue.reindex(columns=[f"{year - 1}Q{q}" for q in quarters])
    both = now.notna().to_numpy() & before.notna().to_numpy()
    top, bottom = now.where(both).sum(axis=1), before.where(both).sum(axis=1)
    kept = (both.sum(axis=1) >= least) & (bottom > 0.0) & (top > 0.0)
    return top[kept] / bottom[kept] - 1.0


def _ranks(values: pd.Series) -> Array:
    ranks = stats.rankdata(values.to_numpy(dtype=np.float64))
    return np.asarray((ranks - ranks.mean()) / ranks.std(), dtype=np.float64)


def added_value(
    outcome: pd.Series, rules: pd.DataFrame, estimate: pd.Series, industry: pd.Series
) -> AddedValue:
    """Regress the outcome's rank on the rules' and the estimate's ranks.

    `p` is one-sided for the estimate, with errors that allow each industry to move together.
    """
    n = len(outcome)
    if n < MIN_COMPANIES:
        raise ValueError(f"only {n} companies, {MIN_COMPANIES} needed")
    columns = [outcome, estimate, *(rules[name] for name in rules)]
    if not all(np.isfinite(column.to_numpy(dtype=np.float64)).all() for column in columns):
        raise ValueError("every figure must be finite")
    x = np.column_stack([np.ones(n), *(_ranks(rules[name]) for name in rules), _ranks(estimate)])
    if np.linalg.matrix_rank(x) < x.shape[1]:
        raise ValueError("the estimate repeats the rule")
    y = _ranks(outcome)
    inverse = np.linalg.inv(x.T @ x)
    weights = inverse @ x.T @ y
    parts = x * (y - x @ weights)[:, None]
    _, group = np.unique(industry.to_numpy(), return_inverse=True)
    count = int(group.max()) + 1
    sums = np.zeros((count, x.shape[1]))
    np.add.at(sums, group, parts)
    spread = inverse @ (sums.T @ sums) @ inverse * count / (count - 1)
    p = float(stats.t.sf(weights[-1] / sqrt(spread[-1, -1]), count - 1))
    return AddedValue(
        companies=n, industries=count, weight=float(weights[-1]), p=p, passed=p <= LIMIT
    )


def _checked(eligible: pd.DataFrame, outcome: pd.Series) -> tuple[pd.DataFrame, int]:
    """The eligible companies that have a result, and how many do not."""
    table = eligible.assign(outcome=eligible["cik"].map(outcome))
    kept = table.dropna(subset=["outcome"])
    missing = len(table) - len(kept)
    if missing > MOST_MISSING * len(table):
        raise ValueError(f"{missing} of {len(table)} results are missing, so there is no verdict")
    return kept, missing


def _look(table: pd.DataFrame, missing: int, rules: list[str], estimate: str) -> Look:
    outcome = table["outcome"]
    gap = outcome - table[estimate]
    growth = estimate == "growth"
    return Look(
        answer=added_value(outcome, table[rules], table[estimate], table["industry"]),
        missing=missing,
        typical_gap=float(gap.median()),
        typical_miss=float(gap.abs().median()),
        rule_miss=float((outcome - table[rules[0]]).abs().median()),
        below_bear=float((outcome < table["bear_growth"]).mean()) if growth else None,
        above_bull=float((outcome > table["bull_growth"]).mean()) if growth else None,
    )


def growth_look(frozen: pd.DataFrame, revenue: pd.DataFrame) -> Look:
    """Sales growth in the first half of 2027, against the growth filed when the pages were frozen."""
    outcome = matched_growth(revenue, OUTCOME_YEAR, (1, 2), least=1)
    table, missing = _checked(frozen.dropna(subset=["trend"]), outcome)
    return _look(table, missing, ["trend"], "growth")


def margin_look(frozen: pd.DataFrame, margins: pd.DataFrame) -> Look:
    """The 2027 margin, against the 2026 and 2025 margins and the five-year average to 2026."""
    span = range(TREND_YEAR - AVERAGE_YEARS + 1, TREND_YEAR + 1)
    past = margins[list(span)].dropna()
    rules = pd.DataFrame(
        {"latest": past[TREND_YEAR], "before": past[TREND_YEAR - 1], "average": past.mean(axis=1)}
    )
    eligible = frozen.join(rules, on="cik", how="inner")
    table, missing = _checked(eligible, margins[OUTCOME_YEAR])
    return _look(table, missing, list(rules), "margin")


def freeze(root: Path, revenue: pd.DataFrame, industries: Mapping[int, int]) -> pd.DataFrame:
    """One row for each company's latest page: its estimates, industry and filed sales growth."""
    trend = matched_growth(revenue, TREND_YEAR, (1, 2, 3), least=2)
    rows = []
    for entry in read_entries(root):
        folder = root / entry.folder
        page = DossierInputs.model_validate_json((folder / "inputs.json").read_text())
        cik = int(json.loads((folder / "margins.json").read_text())["cik"])
        rows.append(
            {
                "symbol": entry.symbol,
                "folder": entry.folder,
                "cik": cik,
                "industry": industries[cik] // 100,
                "trend": trend.get(cik),
                "bear_growth": page.cases["bear"].revenue_growth,
                "growth": page.cases["base"].revenue_growth,
                "bull_growth": page.cases["bull"].revenue_growth,
                "margin": page.cases["base"].final_margin,
            }
        )
    table = pd.DataFrame(rows).set_index("symbol").sort_index()
    return table.drop(index=[name for name in SECOND_SHARES if name in table.index])
