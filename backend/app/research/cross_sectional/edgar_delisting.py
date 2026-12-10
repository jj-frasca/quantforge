"""EDGAR delisting notices -> ADR-454 ``TerminalEvent`` evidence (implementation choice 15).

Reads an issuer's ``data.sec.gov/submissions`` JSON (keyless). A missing close counts as a
delisting only if a Form 25 or 25-NSE for the same CIK was filed from 30 days before to 7 days
after the last price date. Exchange 25-NSE notices follow the last close by 0-5 days; issuer
Form 25s precede it by about 10 days (their effectiveness lag). Amendments are ignored.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta

import pandas as pd

from app.research.cross_sectional.preregistered_account import TerminalEvent

DELISTING_FORMS = frozenset({"25", "25-NSE"})
BEFORE = timedelta(days=30)
AFTER = timedelta(days=7)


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
    notices: list[DelistingNotice], last_close: pd.Timestamp
) -> TerminalEvent | None:
    day = last_close.date()
    if any(day - BEFORE <= n.filed <= day + AFTER for n in notices):
        return TerminalEvent(last_close=last_close, delisting_return=None)
    return None
