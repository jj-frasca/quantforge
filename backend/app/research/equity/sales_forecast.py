"""Do the pages' sales estimates know more than a rule based on filed growth? (ADR-527)

Uses SEC filings of named companies only: no price, return, order or portfolio.
"""

from collections.abc import Iterable, Mapping
from datetime import date
from typing import Any, NamedTuple

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.equity.base_rates import REVENUE

Array = npt.NDArray[np.float64]
LIMIT = 0.04
MIN_COMPANIES, MIN_INDUSTRIES, MOST_MISSING = 200, 20, 0.15
SHUFFLES, DRAWS, SEED = 20_000, 2_000, 527
YEAR_DAYS, PART_YEAR_DAYS = (350, 380), (80, 290)
# Past growth outside this range says no more about next year's than the end of the range does.
TREND_RANGE = (-0.10, 0.25)
# Next year's sales growth and the pages' base growth, each fitted on the growth already filed.
RULE = (0.026, 0.457)
PAGES = (0.025, 0.156)


class Growth(NamedTuple):
    """Sales of one period and of the same period a year before, both from one filing."""

    tag: str
    filing: str
    filed: date
    start: date
    end: date
    sales: float
    growth: float  # per day, so a 53rd week does not count as growth


class Closeness(BaseModel):
    model_config = ConfigDict(frozen=True)

    page_miss: float
    rule_miss: float
    difference: float  # median of page miss less rule miss; below zero, the page is closer
    low: float
    high: float


class SalesLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    companies: int
    missing: int
    industries: int
    correlation: float
    p: float
    passed: bool
    passed_if_missing_are_wrong: bool
    typical_growth: float
    typical_page: float
    closeness: Closeness


def filed_growth(
    tag: str, rows: Iterable[Mapping[str, Any]], form: str, days: tuple[int, int], known_by: date
) -> list[Growth]:
    """The growth that each filing of this form shows for its latest period."""
    filings: dict[tuple[str, str], dict[tuple[date, date], float]] = {}
    for row in rows:
        if row["form"] != form or "start" not in row or row["filed"] > known_by.isoformat():
            continue
        span = (date.fromisoformat(row["start"]), date.fromisoformat(row["end"]))
        if days[0] <= _days(span) <= days[1]:
            filings.setdefault((row["accn"], row["filed"]), {})[span] = float(row["val"])
    found = []
    for (filing, filed), periods in filings.items():
        now = max(periods, key=lambda span: (span[1], _days(span)))
        before = [
            span
            for span in periods
            if 350 <= (now[1] - span[1]).days <= 380 and abs(_days(span) - _days(now)) <= 10
        ]
        if not before or periods[before[0]] <= 0.0:
            continue
        old = before[0]
        growth = periods[now] / _days(now) / (periods[old] / _days(old)) - 1.0
        found.append(Growth(tag, filing, date.fromisoformat(filed), *now, periods[now], growth))
    return found


def _days(span: tuple[date, date]) -> int:
    return (span[1] - span[0]).days + 1


def latest_growth(
    facts: Mapping[str, Iterable[Mapping[str, Any]]], known_by: date
) -> tuple[Growth, float] | None:
    """The latest yearly report, and the growth filed since: part-year if there is a later report."""
    kept = {tag: list(facts.get(tag, ())) for tag in REVENUE}
    years = [g for t, r in kept.items() for g in filed_growth(t, r, "10-K", YEAR_DAYS, known_by)]
    if not years:
        return None
    year = max(years, key=lambda g: (g.end, g.sales))
    parts = [
        g
        for t, r in kept.items()
        for g in filed_growth(t, r, "10-Q", PART_YEAR_DAYS, known_by)
        if g.start > year.end
    ]
    if not parts:
        return year, year.growth
    last = max(g.end for g in parts)
    same = [g for g in parts if g.end == last and g.tag == year.tag]
    return (year, same[0].growth) if same else None


def expected(trend: pd.Series, line: tuple[float, float]) -> pd.Series:
    return line[0] + line[1] * trend.clip(*TREND_RANGE)


def _ranks(values: pd.Series) -> pd.Series:
    """Ranks spread evenly between -1 and 1, with a middle of zero."""
    return (values.rank() - (len(values) + 1) / 2) * 2 / len(values)


def _groups(industry: pd.Series) -> tuple[npt.NDArray[np.intp], int]:
    _, group = np.unique(industry.to_numpy(), return_inverse=True)
    return group, int(group.max()) + 1


def shuffled_p(scores: pd.Series, industry: pd.Series) -> float:
    """Two-sided: how often a total this far from zero appears if each industry's sign is chance."""
    group, count = _groups(industry)
    sums = np.bincount(group, weights=scores.to_numpy(dtype=np.float64), minlength=count)
    signs = np.random.default_rng(SEED).choice([-1.0, 1.0], size=(SHUFFLES, count))
    extreme = np.abs(signs @ sums) >= abs(sums.sum()) - 1e-9
    return float((1 + extreme.sum()) / (SHUFFLES + 1))


def _closeness(table: pd.DataFrame) -> Closeness:
    """Misses after taking out each forecast's typical error, which one year cannot judge."""
    gaps = {name: table["outcome"] - table[name] for name in ("page", "rule")}
    page, rule = ((gap - gap.median()).abs() for gap in (gaps["page"], gaps["rule"]))
    difference = (page - rule).to_numpy(dtype=np.float64)
    group, count = _groups(table["industry"])
    members = [difference[group == i] for i in range(count)]
    rng = np.random.default_rng(SEED)
    medians = [
        np.median(np.concatenate([members[i] for i in rng.integers(count, size=count)]))
        for _ in range(DRAWS)
    ]
    low, high = np.quantile(medians, [0.025, 0.975])
    return Closeness(
        page_miss=float(page.median()),
        rule_miss=float(rule.median()),
        difference=float(np.median(difference)),
        low=float(low),
        high=float(high),
    )


def sales_look(frozen: pd.DataFrame, outcome: pd.Series) -> SalesLook:
    """Whether companies grew faster than the rule said where the page expected more than usual.

    `frozen` has one row for each symbol: industry, page, rule and lean. `outcome` is by symbol.
    """
    table = frozen.sort_index()
    table["outcome"] = outcome.reindex(table.index)
    known = table.dropna(subset=["outcome"])
    missing = len(table) - len(known)
    if missing > MOST_MISSING * len(table):
        raise ValueError(f"{missing} of {len(table)} results are missing, so there is no verdict")
    industries = known["industry"].nunique()
    if len(known) < MIN_COMPANIES or industries < MIN_INDUSTRIES:
        raise ValueError(f"only {len(known)} companies in {industries} industries")
    lean = _ranks(table["lean"])
    surprise = _ranks(known["outcome"] - known["rule"]).reindex(table.index)
    scores = surprise.fillna(0.0) * lean
    wrong = (surprise * lean).fillna(-lean.abs())
    p = shuffled_p(scores, table["industry"])
    return SalesLook(
        companies=len(table),
        missing=missing,
        industries=industries,
        correlation=float(surprise.corr(lean)),
        p=p,
        passed=p <= LIMIT and scores.sum() > 0.0,
        passed_if_missing_are_wrong=wrong.sum() > 0.0
        and shuffled_p(wrong, table["industry"]) <= LIMIT,
        typical_growth=float(known["outcome"].median()),
        typical_page=float(known["page"].median()),
        closeness=_closeness(known),
    )
