"""Disclose eligible names whose common stock may have left the market before a seal (FINDING-393).

Disclosure only: nothing here changes a seal, a roster or an evaluation.

Notes:
    Works from the issuer's CIK, not from ticker-map presence, because a ticker can linger in
    SEC's map after the stock stops trading, and a successor can reuse the symbol under a new
    CIK. An issuer-filed Form 25 within three days of an 8-A12B on the same CIK suggests a
    possible venue transfer. Matching security classes and the venue are not verified; an
    unread removal class can also qualify. Acceptance time is filing metadata, not when the
    public learned of the event. An equity removal says the class left an exchange; whether
    holders got cash is not read. An equity removal on the same CIK within 30 days after an
    8-K12B/8-K12G3 (a successor issuer's registration) suggests a possible issuer succession;
    the exchange ratio, security continuity and price continuity are not read.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal

REMOVAL_FORMS = frozenset({"25", "25-NSE"})
DEREGISTRATION_FORMS = frozenset({"15-12B", "15-12G", "15-15D"})
NOTICE_ITEM = "3.01"
REGISTRATION_FORM = "8-A12B"
TRANSFER_WINDOW = timedelta(days=3)
SUCCESSION_FORMS = frozenset({"8-K12B", "8-K12G3"})
SUCCESSION_WINDOW = timedelta(days=30)

ClassKind = Literal["equity", "other", "unclear"]
Category = Literal[
    "same_symbol_successor",
    "possible_issuer_succession",
    "equity_removal_filed",
    "unknown",
    "possible_venue_transfer",
    "notice_only",
    "none",
]

_OTHER = re.compile(
    r"\bnotes?\b|debenture|\bbonds?\b|preferred|depositary|warrant|\bdue\s+\d{4}|%|\brights?\b",
    re.IGNORECASE,
)
_EQUITY = re.compile(
    r"common\s+(stock|shares)|ordinary\s+shares|capital\s+stock|shares\s+of\s+beneficial",
    re.IGNORECASE,
)


def equity_class(description: str) -> ClassKind:
    """Read a Form 25 ``descriptionClassSecurity``; anything ambiguous is ``unclear``."""
    if _OTHER.search(description):
        return "other"
    if _EQUITY.search(description):
        return "equity"
    return "unclear"


@dataclass(frozen=True)
class ExitFiling:
    form: str
    items: str
    accepted: datetime
    accession: str

    def label(self, class_text: str | None = None) -> str:
        stamp = self.accepted.strftime("%Y-%m-%dT%H:%M:%SZ")
        base = f"{self.form}{' ' + self.items if self.items else ''} {self.accession} {stamp}"
        if class_text is None:
            return f"{base} class unread" if self.form in REMOVAL_FORMS else base
        return f"{base} {equity_class(class_text)}: {class_text}"


def _column(recent: Mapping[str, object], name: str) -> list[str]:
    values = recent.get(name, [])
    if not isinstance(values, list):
        raise ValueError(f"submissions column {name!r} is not a list")
    return [str(v) for v in values]


def _is_exit_form(form: str, items: str) -> bool:
    if form in REMOVAL_FORMS or form in DEREGISTRATION_FORMS:
        return True
    return form == "8-K" and NOTICE_ITEM in items.split(",")


def exit_filings(
    submissions: Mapping[str, object], seal: datetime, *, lookback: timedelta
) -> list[ExitFiling]:
    """Exit-related filings accepted in ``[seal - lookback, seal)``, oldest first."""
    filings = submissions.get("filings")
    recent = filings.get("recent") if isinstance(filings, Mapping) else None
    if not isinstance(recent, Mapping):
        return []
    names = ("form", "items", "acceptanceDateTime", "accessionNumber")
    columns = [_column(recent, n) for n in names]
    if len({len(c) for c in columns}) != 1:
        raise ValueError("submissions columns are not aligned")
    found = []
    for form, items, accepted, accession in zip(*columns, strict=True):
        if not (
            _is_exit_form(form, items) or form == REGISTRATION_FORM or form in SUCCESSION_FORMS
        ):
            continue
        when = datetime.fromisoformat(accepted.replace("Z", "+00:00"))
        if seal - lookback <= when < seal:
            found.append(ExitFiling(form, items, when, accession))
    return sorted(found, key=lambda f: (f.accepted, f.accession))


@dataclass(frozen=True)
class Disclosure:
    category: Category
    filings: tuple[str, ...]


def classify(
    pool_cik: int,
    map_cik: int | None,
    filings: list[ExitFiling],
    class_text: Mapping[str, str],
) -> Disclosure:
    """Classify one eligible name.

    ``map_cik`` is the CIK SEC's ticker map gives the symbol now (None when absent);
    ``class_text`` maps a removal's accession to its ``descriptionClassSecurity``.
    """
    labels = tuple(f.label(class_text.get(f.accession)) for f in filings)
    registrations = [f.accepted for f in filings if f.form == REGISTRATION_FORM]
    successions = [f.accepted for f in filings if f.form in SUCCESSION_FORMS]

    def kind(f: ExitFiling) -> str:
        read = equity_class(class_text[f.accession]) if f.accession in class_text else "unclear"
        succeeded = any(timedelta(0) <= f.accepted - s <= SUCCESSION_WINDOW for s in successions)
        if read == "equity" and succeeded:
            return "succession"
        paired = any(abs(f.accepted - r) <= TRANSFER_WINDOW for r in registrations)
        if f.form == "25" and paired and read != "other":
            return "transfer"
        return read

    removals = [kind(f) for f in filings if f.form in REMOVAL_FORMS]
    category: Category
    if map_cik is not None and map_cik != pool_cik:
        category = "same_symbol_successor"
    elif "equity" in removals:
        category = "equity_removal_filed"
    elif "succession" in removals:
        category = "possible_issuer_succession"
    elif "unclear" in removals or map_cik is None:
        category = "unknown"
    elif "transfer" in removals:
        category = "possible_venue_transfer"
    elif any(f.form not in REMOVAL_FORMS and _is_exit_form(f.form, f.items) for f in filings):
        category = "notice_only"
    else:
        category = "none"
    return Disclosure(category, labels)
