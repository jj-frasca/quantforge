"""Assemble ``Adr454Inputs`` from the ADR-455 membership table, filings, SIC, prices and EDGAR
delisting notices (implementation choice 17). Synthetic-tested; reads no data itself.

Each security is one share class under one key for the whole window (ADR-467), because tickers are
reused across issuers (GAS was NICOR in 2011 and AGL Resources later) and change with renames. The
price input must hold each class's full history under that key. Formation dollar volume is the raw
(as-traded) close times raw share volume, never the adjusted return panel: a later split or
dividend rescales adjusted closes and would rank share classes on the wrong basis.
"""

from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd

from app.research.cross_sectional.adr454_calendar import (
    SessionCalendar,
    check_panel_dates,
    formation_dates_for,
    validate_calendar,
)
from app.research.cross_sectional.adr454_classes import ClassLink, class_keys
from app.research.cross_sectional.edgar_delisting import (
    DelistingNotice,
    NoticeReview,
    terminal_event_from_notices,
)
from app.research.cross_sectional.fsds_filings import SicRecord, sic_as_of
from app.research.cross_sectional.preregistered_account import TerminalEvent
from app.research.cross_sectional.preregistered_formation import AnnualFiling
from app.research.cross_sectional.preregistered_runner import Adr454Inputs
from app.research.cross_sectional.snapshot_members import SnapshotMembers, members_from_snapshot


def _terminal_events(
    closes: pd.DataFrame,
    notices: Mapping[str, Sequence[DelistingNotice]],
    reviews: Mapping[tuple[str, str], NoticeReview],
    ciks: Mapping[str, tuple[str, ...]],
) -> dict[str, TerminalEvent]:
    end = closes.index[-1]
    events: dict[str, TerminalEvent] = {}
    for column in closes.columns:
        last = closes[column].last_valid_index()
        if last is None or last >= end:
            continue
        filed = [n for cik in ciks[str(column)] for n in notices.get(cik, [])]
        event = terminal_event_from_notices(
            filed, pd.Timestamp(last), security=str(column), reviews=reviews
        )
        if event is not None:
            events[str(column)] = event
    return events


def _formation_dollar_volume(
    adjusted: pd.Series, raw: pd.Series, volume: pd.Series
) -> dict[str, float]:
    """Raw close x raw volume where all three operands are finite and positive."""
    out: dict[str, float] = {}
    for key in adjusted.index:
        operands = (float(adjusted[key]), float(raw[key]), float(volume[key]))
        if all(np.isfinite(x) and x > 0.0 for x in operands):
            out[str(key)] = operands[1] * operands[2]
    return out


def _aligned(a: pd.DataFrame, b: pd.DataFrame) -> bool:
    return bool(a.index.equals(b.index)) and bool(a.columns.equals(b.columns))


def build_adr454_inputs(
    *,
    calendar: SessionCalendar,
    membership: Mapping[int, Sequence[tuple[str, str | None]]],
    class_links: Sequence[ClassLink],
    filings: list[AnnualFiling],
    sic_records: Sequence[SicRecord],
    closes: pd.DataFrame,
    raw_closes: pd.DataFrame,
    volumes: pd.DataFrame,
    notices: Mapping[str, Sequence[DelistingNotice]],
    notice_reviews: Mapping[tuple[str, str], NoticeReview],
) -> tuple[Adr454Inputs, dict[pd.Timestamp, SnapshotMembers]]:
    if not _aligned(closes, volumes) or not _aligned(closes, raw_closes):
        raise ValueError("closes, raw closes and volumes must align")
    validate_calendar(calendar)
    formations = formation_dates_for(calendar)
    if formations:
        check_panel_dates(closes.index, calendar, formations[0], formations[-1])
    keys = class_keys(membership, class_links)
    unknown = [str(c) for c in closes.columns if str(c) not in keys.ciks]
    if unknown:
        raise ValueError(f"price columns for no known class: {unknown[:5]}")
    members_by_formation = {}
    audit: dict[pd.Timestamp, SnapshotMembers] = {}
    for formation in formations:
        if formation.year not in membership:
            raise ValueError(f"no membership snapshot for {formation.year}")
        rows: list[dict[str, str | None]] = [
            {"symbol": keys.key(formation.year, ticker) if cik else ticker, "cik": cik}
            for ticker, cik in membership[formation.year]
        ]
        dollar_volume: dict[str, float] = {}
        if formation in closes.index:
            dollar_volume = _formation_dollar_volume(
                closes.loc[formation], raw_closes.loc[formation], volumes.loc[formation]
            )
        sic = sic_as_of(sic_records, formation, calendar.sessions)
        snapshot = members_from_snapshot(
            rows,
            cik_map={},
            sic_by_cik=sic.sic,
            dollar_volume=dollar_volume,
            sic_unknown_reason=sic.unknown,
        )
        if snapshot.breaches_input_limit:
            raise ValueError(
                f"ADR-455 input limit breached at {formation.date()}: unresolved "
                f"{snapshot.unresolved_share:.2%}, unpriced {snapshot.unpriced_share:.2%}, "
                f"unknown SIC {snapshot.unknown_sic_share:.2%}"
            )
        members_by_formation[formation] = snapshot.members
        audit[formation] = snapshot
    inputs = Adr454Inputs(
        calendar=calendar,
        prices=closes,
        members_by_formation=members_by_formation,
        filings=filings,
        terminal_events=_terminal_events(closes, notices, notice_reviews, keys.ciks),
    )
    return inputs, audit
