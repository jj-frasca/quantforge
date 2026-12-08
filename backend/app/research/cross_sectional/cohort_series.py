"""ADR-448: seal the quarterly prospective quality-value cohort series. Reads no prices."""

import gzip
import json
import math
import os
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from app.research.fundamentals.pool_guards import normalized_sic

NY = ZoneInfo("America/New_York")
SWEEP_WORKFLOW = "Fundamental sweep (sharded)"
SERIES_START_HEAD = "a34d9ee78"  # ADR-447; qualifying run heads must descend from it
CLOSES = 64
SEAL_LEAD_SESSIONS = 5
MAX_UNPRICED_ROSTER = 5
UNPRICED_FLAG = "no current price — value not scored (ADR-443)"
COST_RATE = "0.001"
# NYSE Group release 2025-12-23 (2026-2028 holiday and early-closing calendar).
HOLIDAYS = frozenset(
    date.fromisoformat(d)
    for d in (
        "2026-12-25",
        "2027-01-01",
        "2027-01-18",
        "2027-02-15",
        "2027-03-26",
        "2027-05-31",
        "2027-06-18",
        "2027-07-05",
        "2027-09-06",
        "2027-11-25",
        "2027-12-24",
        "2028-01-17",
        "2028-02-21",
        "2028-04-14",
        "2028-05-29",
        "2028-06-19",
        "2028-07-04",
        "2028-09-04",
        "2028-11-23",
        "2028-12-25",
    )
)
EARLY_CLOSES = frozenset(
    date.fromisoformat(d) for d in ("2026-12-24", "2027-11-26", "2028-07-03", "2028-11-24")
)
ENTRIES = tuple(
    date.fromisoformat(d)
    for d in (
        "2026-12-14",
        "2027-03-17",
        "2027-06-16",
        "2027-09-16",
        "2027-12-15",
        "2028-03-16",
        "2028-06-15",
        "2028-09-15",
    )
)
OUTCOMES = {
    "EVALUABLE": "net excess over EW, SPY and cash recorded; descriptive per cohort",
    "UNEVALUABLE": "fetch/quality failure or an unscheduled closure on a label",
    "CANCELLED": "documented protocol or data defect found after sealing; never resealed",
    "INCOMPLETE": "interrupted acquisition after the START marker",
    "EXPIRED": "missed evaluation window",
}


class PoolRefusedError(ValueError):
    """The pool fails a pre-stated ADR-448 refusal; the next qualifying commit is tried."""


def _utc(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def _iso_z(moment: datetime) -> str:
    return moment.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _is_session(day: date) -> bool:
    return day.weekday() < 5 and day not in HOLIDAYS


def labels(index: int) -> list[str]:
    out: list[str] = []
    day = ENTRIES[index - 1]
    while len(out) < CLOSES:
        if _is_session(day):
            out.append(day.isoformat())
        day += timedelta(days=1)
    return out


def _close_utc(day: date) -> datetime:
    local = time(13, 0) if day in EARLY_CLOSES else time(16, 0)
    return datetime.combine(day, local, tzinfo=NY).astimezone(UTC)


def seal_window(index: int) -> tuple[datetime, datetime]:
    """(opens at the close 5 sessions before entry, deadline 09:30 New York on entry day)."""
    entry = ENTRIES[index - 1]
    day, seen = entry, 0
    while seen < SEAL_LEAD_SESSIONS:
        day -= timedelta(days=1)
        if _is_session(day):
            seen += 1
    deadline = datetime.combine(entry, time(9, 30), tzinfo=NY).astimezone(UTC)
    return _close_utc(day), deadline


def check_clock(index: int, now: datetime) -> None:
    if now.tzinfo is None:
        raise ValueError("seal clock must be aware")
    if now >= seal_window(index)[1]:
        raise ValueError(f"EXPIRED: cohort {index} seal deadline has passed")


def qualifies(run: dict[str, Any], index: int, *, descends: bool) -> bool:
    opens, deadline = seal_window(index)
    created = _utc(str(run["createdAt"]))
    return run["workflowName"] == SWEEP_WORKFLOW and opens <= created < deadline and descends


def select(records: list[dict[str, Any]], roster: list[str], policy: str) -> dict[str, list[str]]:
    """ADR-418's rule with ADR-442's refusals, a policy parameter and the ADR-447 SIC-6 check."""
    admitted = [r for r in records if r["symbol"] in roster]
    if (
        len(set(roster)) != len(roster)
        or len({r["symbol"] for r in admitted}) != len(admitted)
        or len({r["cik"] for r in admitted}) != len(admitted)
    ):
        raise ValueError("ambiguous roster identity")
    unpriced = [
        r
        for r in admitted
        if r.get("value_score") is None and (not r["flags"] or UNPRICED_FLAG in r["flags"])
    ]
    if len(unpriced) > MAX_UNPRICED_ROSTER:
        raise PoolRefusedError(f"pool refused: {len(unpriced)} unpriced roster rows")
    scored = [r for r in admitted if r["combined_score"] is not None]
    if any(r.get("valuation_policy") != policy for r in scored):
        raise PoolRefusedError(f"pool refused: a scored roster row is not on policy {policy}")
    if any(
        (normalized_sic(r.get("sic_code")) or "x")[0] == "6"
        for r in records
        if r["combined_score"] is not None
    ):
        raise PoolRefusedError("pool refused: a scored row has a SIC division 6 code (ADR-447)")
    by_symbol = {r["symbol"] for r in scored}
    ranked = sorted(scored, key=lambda r: (-r["combined_score"], r["cik"], r["symbol"]))
    return {
        "eligible": [symbol for symbol in roster if symbol in by_symbol],
        "selected": [r["symbol"] for r in ranked[: math.ceil(len(ranked) / 5)]],
    }


def first_passing(
    index: int,
    candidates: list[tuple[str, list[dict[str, Any]], list[str], dict[str, Any], bool]],
    policy: str,
) -> tuple[str, dict[str, Any]]:
    """First creation-ordered commit from a qualifying run that passes every refusal."""
    for revision, records, roster, run, descends in candidates:
        if not qualifies(run, index, descends=descends):
            continue
        try:
            select(records, roster, policy)
        except PoolRefusedError:
            continue
        return revision, run
    raise ValueError(f"no qualifying pool commit passes the ADR-448 checks for cohort {index}")


FIXED_SCORING_PATHS = frozenset(
    {
        "backend/app/data/fundamentals.py",
        "backend/app/data/flow_facts.py",
        "backend/scripts/fundamental_sweep.py",
        "backend/scripts/consolidate_fundamentals.py",
    }
)


def scoring_paths(listing: list[str]) -> list[str]:
    missing = FIXED_SCORING_PATHS - set(listing)
    if missing:
        raise ValueError(f"scoring paths missing at run head: {sorted(missing)}")
    fixed = FIXED_SCORING_PATHS
    dirs = ("backend/app/research/fundamentals/", "backend/app/research/valuation/")
    return sorted(
        p
        for p in listing
        if p in fixed
        or any(p.startswith(d) and "/" not in p[len(d) :] and p.endswith(".py") for d in dirs)
    )


def check_chain(index: int, *, sealed: set[int], missed: set[int]) -> None:
    if index in sealed or index in missed:
        raise ValueError(f"cohort {index} is already sealed or MISSED")
    gaps = [i for i in range(1, index) if i not in sealed | missed]
    if gaps:
        raise ValueError(f"chain broken: cohorts {gaps} have neither artifact nor MISSED marker")


def previous_sealed(index: int, sealed: set[int]) -> int | None:
    """The highest sealed cohort below `index`; MISSED cohorts are skipped."""
    earlier = [i for i in sealed if i < index]
    return max(earlier) if earlier else None


def window_runs(runs: list[dict[str, Any]], index: int) -> list[dict[str, Any]]:
    """Runs still active at or after the window opens (a run created before it may commit after)."""
    opens = seal_window(index)[0]
    return [r for r in runs if _utc(str(r["updatedAt"])) >= opens]


def evaluation_day(index: int) -> str:
    day = date.fromisoformat(labels(index)[-1]) + timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day.isoformat()


def turnover(selected: list[str], previous: list[str] | None) -> float | None:
    if previous is None:
        return None
    return len(set(selected) - set(previous)) / len(selected)


def build_artifact(
    *,
    index: int,
    records: list[dict[str, Any]],
    roster: list[str],
    policy: str,
    input_revision: str,
    input_hashes: dict[str, str],
    run: dict[str, Any],
    scoring_hashes: dict[str, str],
    previous_selected: list[str] | None,
    previous_index: int | None,
    protocol_sha256: str,
    sealed_at: datetime,
) -> bytes:
    check_clock(index, sealed_at)
    selection = select(records, roster, policy)
    opens, deadline = seal_window(index)
    days = labels(index)
    cohort = {
        "schema": "adr448-cohort-v1",
        "cohort_id": f"ADR-448-{index}",
        "series_index": index,
        "protocol_sha256": protocol_sha256,
        "sealed_at": _iso_z(sealed_at),
        "input_revision": input_revision,
        "input_hashes": input_hashes,
        "publication_run": run,
        "valuation_policy": policy,
        "vintage": {
            "run_head_sha": run["headSha"],
            "series_start_head": SERIES_START_HEAD,
            "scoring_path_sha256": scoring_hashes,
        },
        "full_roster": roster,
        "selection": selection,
        "counts": {"eligible": len(selection["eligible"]), "selected": len(selection["selected"])},
        "selection_accounting": {
            "turnover_vs_previous": turnover(selection["selected"], previous_selected),
            "previous_cohort_index": previous_index,
            "pooled_with": [],
        },
        "geometry": {
            "seal_window_opens_utc": _iso_z(opens),
            "deadline_utc": _iso_z(deadline),
            "entry_utc": _iso_z(_close_utc(date.fromisoformat(days[0]))),
            "exit_utc": _iso_z(_close_utc(date.fromisoformat(days[-1]))),
            "evaluation_day_utc": evaluation_day(index),
            "early_closes": sorted(d for d in days if date.fromisoformat(d) in EARLY_CLOSES),
            "labels": days,
        },
        "account": {
            "capital": 1,
            "cost_rate_per_side": COST_RATE,
            "units": "units_i = 1 / (k * (1 + c) * entry_adjusted_price_i); net = (1 - c) * exit",
            "delisting": "forward-fill last adjusted close; no close at/before entry = cash",
            "controls": ["EW", "SPY", "cash"],
        },
        "evaluation": {"outcomes": OUTCOMES, "aggregate": "single sign-flip test after cohort 8"},
        "status_at_seal": "SEALED_PENDING_ENTRY",
    }
    raw = json.dumps(cohort, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return gzip.compress(raw, mtime=0)


def write_exclusive(path: Path, data: bytes) -> None:
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
