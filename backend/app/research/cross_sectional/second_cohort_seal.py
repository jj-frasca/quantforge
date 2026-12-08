"""ADR-442 seal: select the second prospective cohort from a pinned pool. No prices, no adapters."""

import gzip
import json
import os
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

MIN_HEAD = "6c1569a3610229f8659558b60a789ad14aa5522c"
SWEEP_WORKFLOW = "Fundamental sweep (sharded)"
RUN_CUTOFF = datetime(2026, 12, 7, 21, 0, tzinfo=UTC)
SEAL_DEADLINE = datetime(2026, 12, 14, 14, 30, tzinfo=UTC)
VALUATION_POLICY = "ADR-441"
ENTRY = date(2026, 12, 14)
HOLIDAYS = frozenset({date(2026, 12, 25), date(2027, 1, 1), date(2027, 1, 18), date(2027, 2, 15)})
ENTRY_UTC = "2026-12-14T21:00:00Z"
EXIT_UTC = "2027-03-17T20:00:00Z"  # after the 2027-03-14 DST change
EARLY_CLOSES = {"2026-12-24": "18:00:00Z"}
WINDOW = ("2027-03-18T00:00:00Z", "2027-03-19T00:00:00Z")
ROOT = "/tmp/qf-adr442-prospective-20261214-20270317"
REQUEST_BOUNDS = ("2026-12-14T00:00:00Z", "2027-03-18T00:00:00Z")
COST_RATE = "0.001"
FIRST_RUN_ID = 47967541171
FIRST_RUN_CREATED = "2026-12-08T02:02:25Z"
POLICY_CHECK = (
    "every roster row with a non-null combined_score has valuation_policy == ADR-441, "
    "else the whole commit is refused and the next qualifying commit is taken"
)


MAX_UNPRICED_ROSTER = 5
UNPRICED_FLAG = "no current price — value not scored (ADR-443)"


class PoolRefusedError(ValueError):
    """The whole pool commit is refused; the next qualifying commit is taken (ADR-442)."""


class PolicyRefusedError(PoolRefusedError):
    """A scored roster row predates ADR-441."""


def _utc(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def session_labels() -> list[str]:
    labels: list[str] = []
    day = ENTRY
    while len(labels) < 64:
        if day.weekday() < 5 and day not in HOLIDAYS:
            labels.append(day.isoformat())
        day += timedelta(days=1)
    return labels


def check_clock(now: datetime) -> None:
    if now.tzinfo is None:
        raise ValueError("seal clock must be aware")
    if now >= SEAL_DEADLINE:
        raise ValueError("EXPIRED: seal deadline 2026-12-14T14:30Z has passed")


def check_run(run: dict[str, Any], *, head_descends_from_min: bool) -> None:
    created = _utc(str(run["createdAt"]))
    if run["workflowName"] != SWEEP_WORKFLOW or created <= RUN_CUTOFF or not head_descends_from_min:
        raise ValueError("not a qualifying ADR-442 sweep run")


def select(records: list[dict[str, Any]], roster: list[str]) -> dict[str, list[str]]:
    """ADR-418's rule unchanged, plus ADR-442's pool-wide valuation-policy check."""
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
        raise PoolRefusedError(f"pool refused: {len(unpriced)} unpriced roster rows (amendment 1)")
    scored = [r for r in admitted if r["combined_score"] is not None]
    if any(r.get("valuation_policy") != VALUATION_POLICY for r in scored):
        raise PolicyRefusedError("pool refused: a scored roster row is not on policy ADR-441")
    by_symbol = {r["symbol"] for r in scored}
    ranked = sorted(scored, key=lambda r: (-r["combined_score"], r["cik"], r["symbol"]))
    return {
        "eligible": [symbol for symbol in roster if symbol in by_symbol],
        "selected": [r["symbol"] for r in ranked[: (len(ranked) + 4) // 5]],
    }


def overlap(selected: list[str], adr418_selected: list[str]) -> int:
    return len(set(selected) & set(adr418_selected))


def build_artifact(
    *,
    records: list[dict[str, Any]],
    roster: list[str],
    input_revision: str,
    input_hashes: dict[str, str],
    run: dict[str, Any],
    adr418_selected: list[str],
    adr418_cohort_sha256: str,
    protocol_sha256: str,
    sealed_at: datetime,
) -> bytes:
    check_clock(sealed_at)
    selection = select(records, roster)
    eligible = set(selection["eligible"])
    order = {symbol: i for i, symbol in enumerate(selection["eligible"])}
    cohort = {
        "schema": "adr442-cohort-v1",
        "cohort_id": "ADR-442",
        "protocol_sha256": protocol_sha256,
        "sealed_at": sealed_at.astimezone(UTC).isoformat().replace("+00:00", "Z"),
        "input_revision": input_revision,
        "input_hashes": input_hashes,
        "publication_run": run,
        "valuation_policy": VALUATION_POLICY,
        "full_roster": roster,
        "selection": selection,
        "eligible_original_records": sorted(
            (r for r in records if r["symbol"] in eligible), key=lambda r: order[r["symbol"]]
        ),
        "counts": {"eligible": len(selection["eligible"]), "selected": len(selection["selected"])},
        "selection_accounting": {
            "adr418_selected_overlap": overlap(selection["selected"], adr418_selected),
            "adr418_cohort_sha256": adr418_cohort_sha256,
            "pooled_with_adr418": False,
            "policy_check": POLICY_CHECK,
        },
        "geometry": {
            "entry_utc": ENTRY_UTC,
            "exit_utc": EXIT_UTC,
            "early_closes_utc": EARLY_CLOSES,
            "labels": session_labels(),
        },
        "account": {
            "capital": 1,
            "cost_rate_per_side": COST_RATE,
            "gross_companion_cost_rate": "0",
            "units": "units_i = 1 / (k * (1 + c) * entry_adjusted_price_i); net = (1 - c) * exit",
            "controls": ["EW", "SPY", "cash"],
        },
        "source": {"vendor": "yfinance", "request_bounds_utc": list(REQUEST_BOUNDS), "root": ROOT},
        "evaluation": {
            "window": list(WINDOW),
            "screen": "strict positive net excess over all 3",
            "outcomes": {
                "PASS": "net excess > 0 over EW, SPY and cash",
                "FAIL": "any net excess <= 0",
                "UNEVALUABLE": "first fetch/quality/calendar failure or unforeseen closure",
                "EXPIRED": "seal after deadline or missed evaluation window",
                "INCOMPLETE": "interrupted acquisition after the START marker",
            },
        },
        "status_at_seal": "SEALED_PENDING_ENTRY",
    }
    raw = json.dumps(cohort, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return gzip.compress(raw, mtime=0)


def write_exclusive(path: Path, data: bytes) -> None:
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())


def producing_run(committed_at: str, runs: list[dict[str, Any]]) -> dict[str, Any]:
    """The single sweep run whose [createdAt, updatedAt] span contains the commit time."""
    moment = _utc(committed_at)
    matches = [r for r in runs if _utc(str(r["createdAt"])) <= moment <= _utc(str(r["updatedAt"]))]
    if len(matches) != 1:
        raise ValueError(f"cannot attribute pool commit at {committed_at} to exactly one run")
    return matches[0]


def first_passing(
    candidates: list[tuple[str, list[dict[str, Any]], list[str], dict[str, Any], bool]],
) -> tuple[str, dict[str, Any]]:
    """The first (creation-ordered) commit from a qualifying run that passes the policy check.
    Only a policy refusal or a non-qualifying run moves on; any other refusal stops the seal."""
    for revision, records, roster, run, descends in candidates:
        try:
            check_run(run, head_descends_from_min=descends)
        except ValueError:
            continue
        try:
            select(records, roster)
        except PoolRefusedError:
            continue
        return revision, run
    raise ValueError("no qualifying pool commit passes the ADR-442 policy check")
