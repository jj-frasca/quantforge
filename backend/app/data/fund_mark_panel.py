"""Match fund holdings to share classes and admit one mark per class and month-end (ADR-474)."""

import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, replace

from app.data.fund_schedules import (
    MAX_RELATIVE_BAND,
    ImpliedPrice,
    Mark,
    admit_mark,
    values_agree,
)

NEIGHBOURS = 25
MIN_NEIGHBOURS = 10
MIN_AGREEING = 0.8


@dataclass(frozen=True)
class Alias:
    """``issuer`` (normalised) and ``share_class`` name ``class_key`` from ``first`` to ``last``.

    Both months are ``YYYY-MM`` and inclusive. An empty ``share_class`` means the issuer has one
    listed class, so a holding printed with any letter matches.
    """

    class_key: str
    issuer: str
    share_class: str
    first: str
    last: str


@dataclass(frozen=True)
class Observation:
    family: str
    document: str
    issuer: str
    share_class: str
    isin: str | None
    implied: ImpliedPrice


def months_between(first: str, last: str) -> list[str]:
    """Every month from ``first`` to ``last``, so an absent month is counted as a gap."""
    bounds = []
    for month in (first, last):
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
            raise ValueError(f"{month!r} is not YYYY-MM")
        bounds.append(int(month[:4]) * 12 + int(month[5:]) - 1)
    return [f"{n // 12}-{n % 12 + 1:02d}" for n in range(bounds[0], bounds[1] + 1)]


def _with_letters_from_isins(observations: Sequence[Observation]) -> list[Observation]:
    letters: dict[str, set[str]] = defaultdict(set)
    for o in observations:
        if o.isin and o.share_class:
            letters[o.isin].add(o.share_class)
    return [
        replace(o, share_class=next(iter(letters[o.isin])))
        if o.isin and not o.share_class and len(letters.get(o.isin, ())) == 1
        else o
        for o in observations
    ]


def bound_observations(observations: Sequence[Observation]) -> list[Observation]:
    """Rows whose neighbours in the same document carry this month's prices.

    A filing can contain a schedule for another date, or one read in the wrong unit. Every price
    in such a schedule is off, so a row counts only if at least ``MIN_NEIGHBOURS`` of the holdings
    printed around it have a price that other documents corroborate and ``MIN_AGREEING`` of those
    match it. ``observations`` must keep each document's printed order.
    """
    by_name: dict[tuple[str, str], list[tuple[str, ImpliedPrice]]] = defaultdict(list)
    for o in observations:
        by_name[o.issuer, o.share_class].append((o.family, o.implied))
    reference = {name: admit_mark(found) for name, found in by_name.items()}

    documents: dict[str, list[int]] = defaultdict(list)
    for i, o in enumerate(observations):
        documents[o.document].append(i)
    keep = set()
    for rows in documents.values():
        known = [0]
        agreeing = [0]
        matches: list[bool | None] = []
        for i in rows:
            mark = reference[observations[i].issuer, observations[i].share_class]
            match = None
            if mark.price is not None and mark.band is not None:
                match = values_agree(observations[i].implied, ImpliedPrice(mark.price, mark.band))
            matches.append(match)
            known.append(known[-1] + (match is not None))
            agreeing.append(agreeing[-1] + (match is True))
        for at, i in enumerate(rows):
            low, high = max(0, at - NEIGHBOURS), min(len(rows), at + NEIGHBOURS + 1)
            own = matches[at]
            seen = known[high] - known[low] - (own is not None)
            good = agreeing[high] - agreeing[low] - (own is True)
            if seen >= MIN_NEIGHBOURS and good >= MIN_AGREEING * seen:
                keep.add(i)
    return [o for i, o in enumerate(observations) if i in keep]


def _bare_name_is_ambiguous(rows: Sequence[Observation]) -> bool:
    # A row too coarse for admit_mark to use is no evidence of a second class either.
    usable = [o for o in rows if o.implied.band <= MAX_RELATIVE_BAND * o.implied.price]
    return any(not values_agree(usable[0].implied, o.implied) for o in usable[1:])


def match_marks(
    observations: Sequence[Observation], aliases: Sequence[Alias], month: str
) -> dict[str, Mark]:
    """One mark per class with an alias in ``month``; all observations share that report date."""
    active = [a for a in aliases if a.first <= month <= a.last]
    by_name: dict[tuple[str, str], str] = {}
    for alias in active:
        name = (alias.issuer, alias.share_class)
        if by_name.setdefault(name, alias.class_key) != alias.class_key:
            raise ValueError(f"{name} names two share classes in {month}")
    classes_per_issuer = Counter(i for i, _ in {(a.issuer, a.class_key) for a in active})
    sole = {a.issuer: a.class_key for a in active if classes_per_issuer[a.issuer] == 1}

    bare: dict[tuple[str, str], list[Observation]] = defaultdict(list)
    candidates: dict[str, list[tuple[str, ImpliedPrice]]] = {a.class_key: [] for a in active}
    isins: dict[str, set[str | None]] = defaultdict(set)
    for o in _with_letters_from_isins(observations):
        if o.share_class:
            key = by_name.get((o.issuer, o.share_class)) or by_name.get((o.issuer, ""))
            if key is not None:
                candidates[key].append((o.family, o.implied))
                isins[key] |= {o.isin} - {None}
        elif o.issuer in sole:
            bare[o.document, o.issuer].append(o)
    lettered = {key: admit_mark(found) for key, found in candidates.items()}
    for (_, issuer), rows in bare.items():
        if not _bare_name_is_ambiguous(rows):
            candidates[sole[issuer]].extend((o.family, o.implied) for o in rows)
            isins[sole[issuer]] |= {o.isin for o in rows} - {None}
    marks = {}
    for key, found in candidates.items():
        mark = admit_mark(found)
        if mark.status == "conflict" and lettered[key].price is not None:
            # A printed class letter is better evidence than a bare name.
            mark = lettered[key]
        marks[key] = Mark("conflict") if len(isins[key]) > 1 else mark
    return marks
