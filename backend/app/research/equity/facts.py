"""Filed figures for a dossier, from one SEC companyfacts response (ADR-489, ADR-493)."""

from collections import Counter, defaultdict
from datetime import date, timedelta
from typing import Any, NamedTuple


class FiledFigure(NamedTuple):
    value: float
    accession: str
    filed: str


_NEAR = timedelta(days=10)
_YEAR = timedelta(days=364)
_PERIODIC = {"10-Q", "10-K", "20-F", "40-F"}
# A comparative may move this far, as a share of the full year, through rounding or relabelling.
_SAME_BASIS = 0.01


def _rows(facts: dict[str, Any], tag: str) -> list[dict[str, Any]]:
    entry = facts["facts"]["us-gaap"].get(tag)
    if entry is None:
        raise ValueError(f"the filer reports no {tag}")
    units = entry["units"]
    if len(units) != 1:
        raise ValueError(f"{tag} is reported in {sorted(units)}; one unit is required")
    # Later filings restate earlier ones, so the last row for a period wins.
    rows: list[dict[str, Any]] = sorted(next(iter(units.values())), key=lambda r: r["filed"])
    return rows


def _span(row: dict[str, Any]) -> tuple[date, date]:
    return date.fromisoformat(row["start"]), date.fromisoformat(row["end"])


def annual_series(facts: dict[str, Any], tag: str) -> dict[str, FiledFigure]:
    """Full-year figures (52 or 53 weeks) by period end."""
    series: dict[str, FiledFigure] = {}
    for row in _rows(facts, tag):
        if "start" in row:
            start, end = _span(row)
            if 350 <= (end - start).days <= 380:
                series[row["end"]] = FiledFigure(row["val"], row["accn"], row["filed"])
    return dict(sorted(series.items()))


def latest_period_end(facts: dict[str, Any]) -> date:
    """The end of the period covered by the newest quarterly or annual report."""
    ends: defaultdict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for entry in facts["facts"]["us-gaap"].values():
        for rows in entry["units"].values():
            for row in rows:
                if "start" in row and row["form"].removesuffix("/A") in _PERIODIC:
                    ends[row["filed"], row["accn"]][row["end"]] += 1
    if not ends:
        raise ValueError("no periodic report")
    counts = ends[max(ends)]
    # A few rows describe events after the period; the period itself has more than half the peak.
    peak = max(counts.values())
    return date.fromisoformat(max(end for end, count in counts.items() if 2 * count > peak))


def trailing_year(facts: dict[str, Any], tag: str) -> float:
    """Last full year, plus this year to date, minus the same part of last year.

    Refuses rather than guess when the parts are missing, ambiguous or on different bases.
    """
    annual = annual_series(facts, tag)
    if not annual:
        raise ValueError(f"no full year of {tag}")
    year_end = date.fromisoformat(list(annual)[-1])
    year = annual[year_end.isoformat()]
    latest_end = latest_period_end(facts)
    if year_end == latest_end:
        return year.value
    rows = [r for r in _rows(facts, tag) if "start" in r]
    current = [
        r for r in rows if _span(r)[1] == latest_end and abs(_span(r)[0] - year_end) <= _NEAR
    ]
    if not current:
        raise ValueError(f"{tag} is not reported to {latest_end}")
    latest = current[-1]
    start, end = _span(latest)
    comparatives = {
        _span(r): float(r["val"])
        for r in rows
        if r["accn"] == latest["accn"]
        and abs(_span(r)[0] - (start - _YEAR)) <= _NEAR
        and abs(_span(r)[1] - (end - _YEAR)) <= _NEAR
    }
    if not comparatives:
        raise ValueError(f"no prior year period of {tag} matches {start} to {end}")
    if len(comparatives) > 1:
        raise ValueError(f"more than one prior year period of {tag} matches {start} to {end}")
    [(span, prior)] = comparatives.items()
    before = [r["val"] for r in rows if _span(r) == span and r["filed"] <= year.filed]
    if before and abs(prior - before[-1]) > _SAME_BASIS * abs(year.value):
        raise ValueError(
            f"{tag} for {span[0]} to {span[1]} was restated from {before[-1]} to {prior},"
            " but the full year was not"
        )
    return year.value + float(latest["val"]) - prior
