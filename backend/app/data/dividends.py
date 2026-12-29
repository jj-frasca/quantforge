"""Quarterly dividends per share from the facts companies tag in XBRL (ADR-477)."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import prod

FILED_IN_MILLIONS = 1000.0
ANNUAL_TOLERANCE = 0.02
AGREEMENT = 0.05
# Wide enough for retail calendars: Costco's quarters last 12, 12, 12 and 16 or 17 weeks.
_LENGTHS = {1: (75, 125), 2: (165, 200), 3: (250, 290), 4: (350, 380)}


@dataclass(frozen=True)
class Fact:
    """One reported amount for ``start`` to ``end``, both inclusive."""

    start: date
    end: date
    value: float
    filed: date

    @property
    def quarters(self) -> int | None:
        """How many fiscal quarters it covers, or None for any other length."""
        days = (self.end - self.start).days + 1
        return next((n for n, (low, high) in _LENGTHS.items() if low <= days <= high), None)

    @property
    def month(self) -> str:
        """The month whose last day is nearest, because fiscal quarters end on any weekday."""
        return f"{self.end - timedelta(days=14):%Y-%m}"


def _months_back(month: str, count: int) -> str:
    n = int(month[:4]) * 12 + int(month[5:]) - 1 - count
    return f"{n // 12}-{n % 12 + 1:02d}"


def on_final_basis(facts: Iterable[Fact], splits: Sequence[tuple[date, float]]) -> list[Fact]:
    """Per-share facts restated for every split after they were filed."""
    return [
        replace(f, value=f.value / prod(ratio for when, ratio in splits if when > f.filed))
        for f in facts
    ]


def in_dollars(value: float, price: float | None) -> float:
    """A quarterly dividend above the share price itself was filed in thousandths of a dollar."""
    return value / 1000 if price is not None and value > price else value


def _first_filed(facts: Iterable[Fact]) -> list[Fact]:
    first: dict[tuple[date, date], Fact] = {}
    for f in sorted(facts, key=lambda f: f.filed):
        first.setdefault((f.start, f.end), f)
    return [
        replace(f, value=f.value / 1e6) if f.value >= FILED_IN_MILLIONS else f
        for f in first.values()
    ]


def _reported(facts: Iterable[Fact]) -> dict[str, float]:
    return {f.month: f.value for f in facts if f.quarters == 1}


def _repeats_a_rate(run: Mapping[int, Fact], paid: Mapping[str, Fact]) -> bool:
    """Whether a year-to-date figure fails to grow over a quarter reported with it that paid."""
    if 1 not in run or run[1].value <= 0:
        return False
    return any(
        count > 1
        and count - 1 in run
        and (quarter := paid.get(f.month)) is not None
        and quarter.value > 0
        and quarter.filed <= f.filed
        and _close(f.value, quarter.value, ANNUAL_TOLERANCE)
        and _close(f.value, run[count - 1].value, ANNUAL_TOLERANCE)
        for count, f in run.items()
    )


def _rates_as_quarters(facts: Sequence[Fact]) -> list[Fact]:
    """Without year-to-date figures that repeat a quarter's rate; an annual one is the last quarter's."""
    paid = {f.month: f for f in facts if f.quarters == 1}
    runs: dict[date, dict[int, Fact]] = {}
    for f in facts:
        if f.quarters is not None:
            runs.setdefault(f.start, {})[f.quarters] = f
    rates = {start for start, run in runs.items() if _repeats_a_rate(run, paid)}
    kept = [f for f in facts if f.start not in rates or f.quarters == 1]
    return kept + [
        replace(f, start=f.end - timedelta(days=90))
        for f in facts
        if f.start in rates and f.quarters == 4 and f.month not in paid
    ]


def _from_year_to_date(facts: Sequence[Fact]) -> dict[str, float]:
    """Differences between year-to-date figures that share a first day."""
    found = {}
    by_start: dict[date, dict[int, Fact]] = {}
    for f in facts:
        if f.quarters is not None:
            by_start.setdefault(f.start, {})[f.quarters] = f
    for run in by_start.values():
        for count, f in run.items():
            if count > 1 and count - 1 in run:
                found[f.month] = f.value - run[count - 1].value
    return found


def month_near(found: Mapping[str, object], month: str) -> str | None:
    """The key for this quarter, which an uneven calendar can put a month to either side."""
    return next(
        (m for m in (month, _months_back(month, -1), _months_back(month, 1)) if m in found), None
    )


def replace_quarters(found: Mapping[str, float], filed: Mapping[str, float]) -> dict[str, float]:
    """``found`` with every quarter from the first to the last of ``filed`` as a filing states it."""
    replaced = {m for m in found if min(filed) <= m <= max(filed)}
    replaced |= {near for m in filed if (near := month_near(found, m)) is not None}
    return dict(
        sorted(({m: v for m, v in found.items() if m not in replaced} | dict(filed)).items())
    )


def _quarters_of(found: Mapping[str, float], end: str) -> list[float | None]:
    months = [_months_back(end, back) for back in (9, 6, 3, 0)]
    return [found[key] if (key := month_near(found, m)) else None for m in months]


def _close(a: float, b: float, tolerance: float) -> bool:
    return abs(a - b) <= tolerance * max(abs(a), abs(b))


def _annual_figure(reported: Sequence[float], candidates: Sequence[list[float | None]]) -> float:
    """The year's total that most sources support; on a tie, the preferred source's."""
    rates = [v for found in candidates for v in found if v]
    sums = [
        sum(v for v in found if v is not None)
        for found in candidates
        if None not in found and any(found)
    ]
    # Some filers tag one quarter's rate with the dates of the whole year.
    annual = [
        a for a in reported if not sums or sum(_close(a, r, ANNUAL_TOLERANCE) for r in rates) < 3
    ]
    totals = [*annual, *sums] or list(reported)
    votes = [sum(_close(t, other, AGREEMENT) for other in totals) for t in totals]
    return totals[votes.index(max(votes))]


def _split_year(candidates: Sequence[list[float | None]], annual: float) -> list[float]:
    usable = [
        (c, [v for v in c if v is not None])
        for c in candidates
        if all(v is None or v >= 0 for v in c)
    ]
    for _, known in usable:
        if len(known) == 4 and abs(sum(known) - annual) <= ANNUAL_TOLERANCE * annual:
            return known
    for found, known in usable:
        if len(known) == 3 and sum(known) <= annual:
            return [annual - sum(known) if v is None else v for v in found]
    for found, known in usable:
        if known and abs(sum(known) - annual) <= ANNUAL_TOLERANCE * annual:
            return [v or 0.0 for v in found]
    return [annual / 4] * 4


def _months_apart(a: str, b: str) -> int:
    return abs((int(a[:4]) - int(b[:4])) * 12 + int(a[5:]) - int(b[5:]))


def _own_fiscal_years(years: Mapping[str, list[float]]) -> dict[str, list[float]]:
    """Without the years that overlap a fiscal year ending in the filer's more usual month.

    After a merger a registrant can file the other company's years as well.
    """

    def usual(end: str) -> int:
        return sum(min(d := _months_apart(end, e) % 12, 12 - d) <= 1 for e in years)

    return {
        end: values
        for end, values in years.items()
        if not any(1 < _months_apart(end, e) < 11 and usual(e) > usual(end) for e in years)
    }


def quarterly_dividends(sources: Sequence[Iterable[Fact]]) -> dict[str, float]:
    """Dividend per share by the month in which each fiscal quarter ends.

    ``sources`` are in order of preference, per share and on one share basis. A quarter with no
    figure is absent from the result, which is not the same as a dividend of zero.
    """
    cleaned = [_rates_as_quarters(_first_filed(facts)) for facts in sources]
    direct = [_reported(facts) for facts in cleaned]
    to_date = [_from_year_to_date(facts) for facts in cleaned]
    # Year-to-date figures contain the first quarter only as a reported one.
    candidates = [*direct, *(d | t for d, t in zip(direct, to_date, strict=True))]

    found: dict[str, float] = {}
    for values in candidates:
        for month, value in values.items():
            if value >= 0 and month_near(found, month) is None:
                found[month] = value
    years: dict[str, list[float]] = {}
    for facts in cleaned:
        for f in facts:
            if f.quarters == 4:
                years.setdefault(month_near(years, f.month) or f.month, []).append(f.value)
    for end, reported in sorted(_own_fiscal_years(years).items()):
        quarters = [_quarters_of(values, end) for values in candidates]
        annual = _annual_figure(reported, quarters[len(direct) :])
        for back, value in zip((9, 6, 3, 0), _split_year(quarters, annual), strict=True):
            month = _months_back(end, back)
            if (known := month_near(found, month)) is not None:
                del found[known]
            found[month] = value
    return dict(sorted(found.items()))
