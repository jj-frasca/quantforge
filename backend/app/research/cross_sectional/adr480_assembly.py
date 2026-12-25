"""Assemble ``Adr480Inputs`` from membership, class links, filings, SIC, ADR-479 steps and ADR-474's
June families (ADR-480 §1 to §2.5). Synthetic-tested; reads no data itself.

Classes are keyed as in ADR-454 (ADR-467). A class's formation "dollar volume" is the number of fund
families admitting its June mark (§2.3); a member with no admitted June mark is unpriced (§2.4),
unless a sibling class of the same issuer has one.
"""

import dataclasses
from collections.abc import Mapping, Sequence, Set

import pandas as pd

from app.data.total_returns import Step
from app.research.cross_sectional.adr454_calendar import (
    SessionCalendar,
    formation_dates_for,
    validate_calendar,
)
from app.research.cross_sectional.adr454_classes import ClassLink, class_keys
from app.research.cross_sectional.adr480_inputs import total_return_panel
from app.research.cross_sectional.adr480_runner import Adr480Inputs
from app.research.cross_sectional.fsds_filings import SicRecord, sic_as_of
from app.research.cross_sectional.preregistered_formation import AnnualFiling
from app.research.cross_sectional.snapshot_members import SnapshotMembers, members_from_snapshot


def build_adr480_inputs(
    *,
    calendar: SessionCalendar,
    membership: Mapping[int, Sequence[tuple[str, str | None]]],
    class_links: Sequence[ClassLink],
    filings: list[AnnualFiling],
    sic_records: Sequence[SicRecord],
    steps: Mapping[str, Sequence[Step]],
    june_families: Mapping[tuple[str, str], int],
    pending_acquisitions: Set[str] = frozenset(),
) -> tuple[Adr480Inputs, dict[pd.Timestamp, SnapshotMembers]]:
    validate_calendar(calendar)
    keys = class_keys(membership, class_links)
    unknown = sorted(k for k in steps if k not in keys.ciks)
    if unknown:
        raise ValueError(f"steps for no known class: {unknown[:5]}")
    panel = total_return_panel(steps, calendar.sessions, pending_acquisitions)
    members_by_formation = {}
    audit: dict[pd.Timestamp, SnapshotMembers] = {}
    for formation in formation_dates_for(calendar):
        if formation.year not in membership:
            raise ValueError(f"no membership snapshot for {formation.year}")
        rows: list[dict[str, str | None]] = [
            {"symbol": keys.key(formation.year, ticker) if cik else ticker, "cik": cik}
            for ticker, cik in membership[formation.year]
        ]
        june = f"{formation.year}-06"
        families = {
            str(row["symbol"]): float(june_families[str(row["symbol"]), june])
            for row in rows
            if (str(row["symbol"]), june) in june_families
        }
        sic = sic_as_of(sic_records, formation, calendar.sessions)
        snapshot = members_from_snapshot(
            rows,
            cik_map={},
            sic_by_cik=sic.sic,
            dollar_volume=families,
            sic_unknown_reason=sic.unknown,
        )
        marked = {m.cik for m in snapshot.members}
        cik_of = {str(row["symbol"]): row["cik"] for row in rows}
        snapshot = dataclasses.replace(
            snapshot, unpriced=[s for s in snapshot.unpriced if cik_of[s] not in marked]
        )
        if snapshot.breaches_input_limit:
            raise ValueError(
                f"ADR-455 input limit breached at {formation.date()}: unresolved "
                f"{snapshot.unresolved_share:.2%}, unpriced {snapshot.unpriced_share:.2%}, "
                f"unknown SIC {snapshot.unknown_sic_share:.2%}"
            )
        members_by_formation[formation] = snapshot.members
        audit[formation] = snapshot
    return Adr480Inputs(calendar, panel, members_by_formation, filings), audit
