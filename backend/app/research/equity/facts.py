"""Filed figures for a dossier, from one SEC companyfacts response (ADR-489)."""

from datetime import date, timedelta
from typing import Any, NamedTuple


class FiledFigure(NamedTuple):
    value: float
    accession: str
    filed: str


_NEAR = timedelta(days=10)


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


def trailing_year(facts: dict[str, Any], tag: str) -> float:
    """Last full year, plus this year to date, minus the same part of last year."""
    annual = annual_series(facts, tag)
    if not annual:
        raise ValueError(f"no full year of {tag}")
    year_end = date.fromisoformat(list(annual)[-1])
    total = annual[year_end.isoformat()].value
    spans = {_span(r): float(r["val"]) for r in _rows(facts, tag) if "start" in r}
    current = [s for s in spans if abs(s[0] - year_end) <= _NEAR and s[1] > year_end]
    if not current:
        return total
    latest = max(current, key=lambda s: s[1])
    year = timedelta(days=364)
    prior = [
        s
        for s in spans
        if abs(s[0] - (latest[0] - year)) <= _NEAR and abs(s[1] - (latest[1] - year)) <= _NEAR
    ]
    if not prior:
        raise ValueError(f"no prior year period of {tag} matches {latest[0]} to {latest[1]}")
    return total + spans[latest] - spans[prior[0]]
