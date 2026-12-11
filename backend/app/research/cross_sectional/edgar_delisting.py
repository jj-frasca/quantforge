"""EDGAR delisting notices -> ADR-454 ``TerminalEvent`` evidence (implementation choice 15).

Reads an issuer's ``data.sec.gov/submissions`` JSON (keyless). A missing close counts as a
delisting only if a Form 25 or 25-NSE for the same CIK was filed from 30 days before to 7 days
after the last price date. Exchange 25-NSE notices follow the last close by 0-5 days; issuer
Form 25s precede it by about 10 days (their effectiveness lag). Amendments are ignored.

Notes:
    A Form 25 removes a class from one exchange; it does not say the class stopped trading
    (venue transfers, sibling classes). ADR-460: every in-window notice needs a reviewed
    ``NoticeReview`` for the security, and only a ``terminal`` review whose last trading day
    equals the last close makes a terminal event.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal, get_args

import pandas as pd

from app.research.cross_sectional.preregistered_account import TerminalEvent

DELISTING_FORMS = frozenset({"25", "25-NSE"})
BEFORE = timedelta(days=30)
AFTER = timedelta(days=7)


NoticeKind = Literal["terminal", "transfer", "other_class"]


@dataclass(frozen=True)
class NoticeReview:
    """Reviewed reading of one notice for one ``<CIK>:<ticker>`` security (ADR-460).

    ``event_date`` is the class's last trading day (terminal), first successor session
    (transfer) or the notice's effective date (other_class).
    """

    accession: str
    security: str
    kind: NoticeKind
    event_date: date
    evidence: tuple[str, ...]
    successor: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in get_args(NoticeKind):
            raise ValueError(f"unknown notice kind {self.kind!r}")
        if not self.evidence:
            raise ValueError("a notice review needs at least one evidence reference")
        if (self.kind == "transfer") != bool(self.successor):
            raise ValueError("a successor listing is required for, and only for, a transfer")


@dataclass(frozen=True)
class DelistingNotice:
    cik: str
    form: str
    filed: date
    accession: str


def _column(recent: Mapping[str, object], name: str) -> list[str]:
    values = recent.get(name, [])
    if not isinstance(values, list):
        raise ValueError(f"submissions column {name!r} is not a list")
    return [str(v) for v in values]


def delisting_notices(submissions: Mapping[str, object]) -> list[DelistingNotice]:
    filings = submissions.get("filings")
    if not isinstance(filings, Mapping):
        return []
    recent = filings.get("recent")
    if not isinstance(recent, Mapping):
        return []
    forms = _column(recent, "form")
    dates = _column(recent, "filingDate")
    accessions = _column(recent, "accessionNumber")
    if not len(forms) == len(dates) == len(accessions):
        raise ValueError("submissions columns are not aligned")
    cik = str(submissions.get("cik", "")).zfill(10)
    notices = [
        DelistingNotice(cik, form, date.fromisoformat(filed), accession)
        for form, filed, accession in zip(forms, dates, accessions, strict=True)
        if form in DELISTING_FORMS
    ]
    return sorted(notices, key=lambda n: (n.filed, n.accession))


def terminal_event_from_notices(
    notices: list[DelistingNotice],
    last_close: pd.Timestamp,
    *,
    security: str,
    reviews: Mapping[tuple[str, str], NoticeReview],
) -> TerminalEvent | None:
    day = last_close.date()
    in_window = [n for n in notices if day - BEFORE <= n.filed <= day + AFTER]
    found: list[NoticeReview] = []
    for notice in in_window:
        review = reviews.get((notice.accession, security))
        if review is None:
            raise ValueError(f"unreviewed notice {notice.accession} for {security}")
        found.append(review)
    kinds = {r.kind for r in found}
    if "terminal" not in kinds:
        return None
    if "transfer" in kinds:
        raise ValueError(f"conflicting terminal and transfer reviews for {security}")
    for review in found:
        if review.kind == "terminal" and review.event_date != day:
            raise ValueError(
                f"{security}: reviewed last trading day {review.event_date} != last close {day}"
            )
    return TerminalEvent(last_close=last_close, delisting_return=None)
