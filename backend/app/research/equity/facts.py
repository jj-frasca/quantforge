"""Filed figures for a dossier, from saved SEC responses (ADR-489, ADR-493, ADR-494)."""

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
_WEIGHTED_SHARE_COUNTS = {
    "WeightedAverageNumberOfSharesOutstandingBasic",
    "WeightedAverageNumberOfDilutedSharesOutstanding",
    "WeightedAverageNumberOfSharesOutstandingBasicAndDiluted",
}
# Reviewed US GAAP 2026 documentation labels. Units alone cannot establish additivity.
# Callers must still check other concepts and the consistency of the reporting basis.
_NONADDITIVE_DURATIONS = {
    "EarningsPerShareBasic": "earnings per share",
    "EarningsPerShareDiluted": "earnings per share",
    "IncomeLossFromContinuingOperationsPerBasicShare": "earnings per share",
    "IncomeLossFromContinuingOperationsPerDilutedShare": "earnings per share",
    "EffectiveIncomeTaxRateContinuingOperations": "a tax rate",
    "LineOfCreditFacilityAverageOutstandingAmount": "an average balance",
    "ShorttermDebtAverageOutstandingAmount": "an average balance",
}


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


def _is_full_year(row: dict[str, Any]) -> bool:
    start, end = _span(row)
    return 350 <= (end - start).days <= 380


def _from_proxy(row: dict[str, Any]) -> bool:
    # Proxy statements tag years in the wrong units or before minority interests.
    return bool(row["form"].removesuffix("/A").endswith(("14A", "14C")))


def annual_rows(facts: dict[str, Any], tag: str) -> list[dict[str, Any]]:
    """Eligible annual rows in selection order. Last row per end wins."""
    rows = [r for r in _rows(facts, tag) if "start" in r]
    # Some quarterly reports date a quarter as a full year, and give it again with its own dates.
    parts = {
        (r["accn"], r["val"]) for r in rows if r["form"].startswith("10-Q") and not _is_full_year(r)
    }
    years = [r for r in rows if _is_full_year(r) and (r["accn"], r["val"]) not in parts]
    # A stable sort: the latest filing still wins, but a proxy statement never replaces another.
    years.sort(key=_from_proxy, reverse=True)
    return years


def annual_series(facts: dict[str, Any], tag: str) -> dict[str, FiledFigure]:
    """Full-year figures (52 or 53 weeks) by period end."""
    years = annual_rows(facts, tag)
    series = {r["end"]: FiledFigure(r["val"], r["accn"], r["filed"]) for r in years}
    return dict(sorted(series.items()))


def latest_period_end(submissions: dict[str, Any]) -> date:
    """The end of the newest quarterly or annual report in the SEC's filing list."""
    # The list, not companyfacts: that feed can miss a report for months (ADR-494).
    recent = submissions["filings"]["recent"]
    filed = zip(recent["form"], recent["reportDate"], strict=True)
    ends = [end for form, end in filed if form.removesuffix("/A") in _PERIODIC]
    if not ends:
        raise ValueError("no periodic report")
    return date.fromisoformat(max(ends))


def _only(rows: list[dict[str, Any]], what: str) -> tuple[tuple[date, date], float]:
    """The one period and value these rows from one filing agree on."""
    if len(found := {(_span(r), float(r["val"])) for r in rows}) > 1:
        raise ValueError(f"more than one {what}: {sorted(found)}")
    [only] = found
    return only


def trailing_year(facts: dict[str, Any], tag: str, latest_end: date) -> float:
    """Last full year, plus this year to date, minus the same part of last year.

    Refuses rather than guess when the parts are missing, ambiguous or on different bases.
    """
    return trailing_periods(facts, tag, latest_end).value


class TrailingPeriods(NamedTuple):
    value: float
    annual: tuple[date, date]
    interim: tuple[tuple[date, date], tuple[date, date]] | None = None


def annual_span(facts: dict[str, Any], tag: str, end: date, year: FiledFigure) -> tuple[date, date]:
    """Validate the winning accession even when a caller uses an annual fallback."""
    filed = [
        r
        for r in _rows(facts, tag)
        if "start" in r and r["accn"] == year.accession and _span(r)[1] == end
    ]
    span, _ = _only([r for r in filed if _is_full_year(r)], f"full year of {tag}")
    return span


def trailing_periods(facts: dict[str, Any], tag: str, latest_end: date) -> TrailingPeriods:
    """Return the value and its annual, current and comparative dates (ADR-523)."""
    annual = annual_series(facts, tag)
    if not annual:
        raise ValueError(f"no full year of {tag}")
    year_end = date.fromisoformat(list(annual)[-1])
    year = annual[year_end.isoformat()]
    full = annual_span(facts, tag, year_end, year)
    if year_end == latest_end:
        return TrailingPeriods(year.value, full)
    if tag in _WEIGHTED_SHARE_COUNTS:
        raise ValueError(f"{tag} is a weighted average and cannot be added across periods")
    if measure := _NONADDITIVE_DURATIONS.get(tag):
        raise ValueError(f"{tag} reports {measure} and cannot be added across periods")
    rows = [r for r in _rows(facts, tag) if "start" in r]
    current = [
        r for r in rows if _span(r)[1] == latest_end and abs(_span(r)[0] - year_end) <= _NEAR
    ]
    if not current:
        raise ValueError(f"{tag} is not reported to {latest_end}")
    accession = current[-1]["accn"]
    (start, end), to_date = _only(
        [r for r in current if r["accn"] == accession], f"year to date of {tag}"
    )
    comparatives = [
        r
        for r in rows
        if r["accn"] == accession
        and abs(_span(r)[0] - (start - _YEAR)) <= _NEAR
        and abs(_span(r)[1] - (end - _YEAR)) <= _NEAR
    ]
    if not comparatives:
        raise ValueError(f"no prior year period of {tag} matches {start} to {end}")
    span, prior = _only(comparatives, f"prior year period of {tag}")
    before = [r["val"] for r in rows if _span(r) == span and r["filed"] <= year.filed]
    if before and abs(prior - before[-1]) > _SAME_BASIS * abs(year.value):
        raise ValueError(
            f"{tag} for {span[0]} to {span[1]} was restated from {before[-1]} to {prior},"
            " but the full year was not"
        )
    return TrailingPeriods(year.value + to_date - prior, full, ((start, end), span))
