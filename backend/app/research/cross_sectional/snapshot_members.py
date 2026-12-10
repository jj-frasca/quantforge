"""Route-3 membership snapshot -> ADR-454 ``Member`` rows (ADR-455 §4-5).

A row needs a CIK (its own, else the 2011-13 map), a SIC code, and a formation-date dollar volume
(which doubles as proof it traded at the formation close). Rows failing any check are dropped and
listed, so the caller can apply ADR-455's 2 % limits.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from app.research.cross_sectional.preregistered_formation import Member


@dataclass(frozen=True)
class SnapshotMembers:
    members: list[Member]
    n_rows: int
    unresolved_cik: list[str] = field(default_factory=list)
    unknown_sic: list[str] = field(default_factory=list)
    unpriced: list[str] = field(default_factory=list)

    @property
    def dropped_share(self) -> float:
        dropped = len(self.unresolved_cik) + len(self.unknown_sic) + len(self.unpriced)
        return dropped / self.n_rows if self.n_rows else 0.0


def members_from_snapshot(
    rows: Sequence[Mapping[str, str | None]],
    *,
    cik_map: Mapping[str, str],
    sic_by_cik: Mapping[str, int],
    dollar_volume: Mapping[str, float],
) -> SnapshotMembers:
    symbols = [str(row["symbol"]) for row in rows]
    if len(set(symbols)) != len(symbols):
        raise ValueError("snapshot symbols must be unique")
    members: list[Member] = []
    unresolved: list[str] = []
    unknown_sic: list[str] = []
    unpriced: list[str] = []
    for row in rows:
        symbol = str(row["symbol"])
        cik = row.get("cik") or cik_map.get(symbol)
        if not cik:
            unresolved.append(symbol)
        elif cik not in sic_by_cik:
            unknown_sic.append(symbol)
        elif symbol not in dollar_volume:
            unpriced.append(symbol)
        else:
            members.append(
                Member(
                    cik=cik,
                    symbol=symbol,
                    sic=sic_by_cik[cik],
                    dollar_volume=dollar_volume[symbol],
                )
            )
    return SnapshotMembers(
        members=members,
        n_rows=len(rows),
        unresolved_cik=unresolved,
        unknown_sic=unknown_sic,
        unpriced=unpriced,
    )
