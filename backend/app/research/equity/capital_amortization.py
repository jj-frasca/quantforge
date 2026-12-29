"""Trace the amortization component of new money without changing it (ADR-522)."""

from collections import defaultdict
from datetime import date, timedelta
from itertools import pairwise
from typing import Any

from app.research.equity.capital_returns import _AMORTIZATION, _dollars, capital_years
from app.research.equity.facts import annual_rows

_DAY = timedelta(days=1)
Fact = dict[str, Any]


def _source(tag: str, row: Fact) -> Fact:
    return {
        "tag": tag,
        "start": row["start"],
        "end": row["end"],
        "usd": row["val"],
        "accession": row["accn"],
        "filed": row["filed"],
        "form": row["form"],
    }


def _coverage(first: str, last: str, selected: list[Fact], short: list[Fact]) -> Fact:
    start = date.fromisoformat(first) + _DAY
    stop = date.fromisoformat(last) + _DAY
    changes: dict[date, int] = defaultdict(int, {start: 0, stop: 0})
    crossing = []
    for fact in selected:
        if first < fact["end"] <= last:
            left = date.fromisoformat(fact["start"])
            if left < start:
                crossing.append(fact)
            changes[max(start, left)] += 1
            changes[date.fromisoformat(fact["end"]) + _DAY] -= 1

    gaps = []
    overlaps = []
    count = 0
    for a, b in pairwise(sorted(changes)):
        count += changes[a]
        lo, hi = a.isoformat(), (b - _DAY).isoformat()
        if count == 0:
            matching = [r for r in short if r["start"] == lo and r["end"] == hi]
            gaps.append({"start": lo, "end": hi, "short_facts": matching})
        elif count > 1:
            overlaps.append({"start": lo, "end": hi, "count": count})
    return {"end": last, "gaps": gaps, "overlaps": overlaps, "crossing_start": crossing}


def amortization_audit(facts: Fact) -> Fact:
    """Report annual alternatives and interval coverage in the supplied vintage."""
    ends = list(capital_years(facts))
    candidates: dict[str, list[Fact]] = defaultdict(list)
    short = []
    for tag in _AMORTIZATION:
        rows = _dollars(facts, tag)
        if not rows:
            continue
        usd = {"facts": {"us-gaap": {tag: {"units": {"USD": rows}}}}}
        for row in reversed(annual_rows(usd, tag)):
            candidates[row["end"]].append(_source(tag, row))
        for row in rows:
            if "start" in row:
                span = date.fromisoformat(row["end"]) - date.fromisoformat(row["start"])
                if 0 <= span.days < 350:
                    short.append(_source(tag, row))

    years = {}
    selected = []
    for end in ends:
        options = candidates[end]
        winner = options[0] if options else None
        if winner:
            selected.append(winner)
        years[end] = {
            "selected": winner,
            "matching_disclosures": [
                r
                for r in options[1:]
                if winner and r["start"] == winner["start"] and r["usd"] == winner["usd"]
            ],
            "conflicts": [
                r
                for r in options[1:]
                if winner and r["start"] == winner["start"] and r["usd"] != winner["usd"]
            ],
            "other_spans": [r for r in options[1:] if winner and r["start"] != winner["start"]],
        }
    return {
        "entity": facts["entityName"],
        "cik": facts["cik"],
        "years": years,
        "since": {e: _coverage(e, ends[-1], selected, short) for e in ends[:-1]},
    }
