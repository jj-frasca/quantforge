"""ADR-449 §1: blind weekly price custody for ADR-448 cohorts. Stores raw bars; computes nothing.

Notes:
    Firewall: never compute a return, never run DataQualityEngine, never print a price or the
    symbol of a failing name. Receipts carry totals only; per-name fields would reveal delistings.
"""

import gzip
import hashlib
import json
import logging
import os
import tempfile
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from app.research.cross_sectional.cohort_series import ENTRIES, NY, labels

PACING_SECONDS = 2.0
DEFAULT_STORE_ROOT = Path.home() / ".quantforge-custody" / "adr448"
RECEIPT_FIELDS = frozenset(
    {
        "schema",
        "cohort_index",
        "week",
        "fetched_at_utc",
        "bounds",
        "module_blob",
        "yfinance_version",
        "sha256",
        "requested",
        "failed",
    }
)

Row = dict[str, Any]
Fetch = Callable[[str, date, date], list[Row]]

log = logging.getLogger(__name__)


class CustodyRefusedError(RuntimeError):
    """A pre-stated ADR-449 custody refusal."""


def _ny_date(now: datetime) -> date:
    if now.tzinfo is None:
        raise ValueError("custody clock must be aware")
    return now.astimezone(NY).date()


def iso_week(now: datetime) -> str:
    year, week, _ = _ny_date(now).isocalendar()
    return f"{year}-W{week:02d}"


def _in_holding(index: int, today: date) -> bool:
    return ENTRIES[index - 1] < today <= date.fromisoformat(labels(index)[-1])


def holding_cohorts(now: datetime) -> list[int]:
    today = _ny_date(now)
    return [i for i in range(1, len(ENTRIES) + 1) if _in_holding(i, today)]


def check_window(index: int, now: datetime) -> None:
    today = _ny_date(now)
    if today <= ENTRIES[index - 1]:
        raise CustodyRefusedError(f"cohort {index}: custody before entry + 1 day")
    if today > date.fromisoformat(labels(index)[-1]):
        raise CustodyRefusedError(f"cohort {index}: custody after the exit label")


def check_store(store_root: Path, repo_root: Path) -> None:
    if store_root.resolve().is_relative_to(repo_root.resolve()):
        raise CustodyRefusedError("custody store is inside the repo")


def _canonical(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\x00" % len(data) + data, usedforsecurity=False).hexdigest()


def _fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_atomic(path: Path, data: bytes) -> None:
    """Write via a same-directory temp file and an exclusive hard link; never overwrites."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(tmp, path)
    finally:
        os.unlink(tmp)
    _fsync_dir(path.parent)


def run_custody(
    *,
    cohort: Mapping[str, Any],
    now: datetime,
    store_root: Path,
    receipt_root: Path,
    repo_root: Path,
    fetch: Fetch,
    sleep: Callable[[float], None],
    module_blob: str,
    yf_version: str,
) -> dict[str, int]:
    index = int(cohort["series_index"])
    check_window(index, now)
    check_store(store_root, repo_root)
    week = iso_week(now)
    store_dir = store_root / f"cohort-{index}"
    receipt_dir = receipt_root / f"cohort-{index}"
    receipt_path = receipt_dir / f"{week}.json"
    if receipt_path.exists():
        raise CustodyRefusedError(f"cohort {index}: custody already ran in {week}")
    store_dir.mkdir(parents=True, exist_ok=True)
    try:
        (store_dir / f"week-{week}.lock").open("x").close()
    except FileExistsError:
        raise CustodyRefusedError(f"cohort {index}: custody already ran in {week}") from None

    start, end = ENTRIES[index - 1], _ny_date(now)
    eligible = [str(s) for s in cohort["selection"]["eligible"]]
    names: list[dict[str, Any]] = []
    failed = 0
    for position, symbol in enumerate(eligible):
        if position:
            sleep(PACING_SECONDS)
        rows: list[Row] | None
        try:
            rows = fetch(symbol, start, end)
        except Exception as exc:
            failed += 1
            rows = None
            log.warning("custody fetch failed (%s)", type(exc).__name__)
        names.append({"symbol": symbol, "rows": rows})

    fetched_at = now.astimezone(UTC).isoformat().replace("+00:00", "Z")
    bounds = {"start": start.isoformat(), "end_exclusive": end.isoformat()}
    payload = {
        "schema": "adr449-custody-v1",
        "cohort_index": index,
        "week": week,
        "fetched_at_utc": fetched_at,
        "bounds": bounds,
        "names": names,
    }
    data = gzip.compress(_canonical(payload), mtime=0)
    write_atomic(store_dir / f"{week}.json.gz", data)
    receipt = {
        "schema": "adr449-custody-receipt-v1",
        "cohort_index": index,
        "week": week,
        "fetched_at_utc": fetched_at,
        "bounds": bounds,
        "module_blob": module_blob,
        "yfinance_version": yf_version,
        "sha256": hashlib.sha256(data).hexdigest(),
        "requested": len(eligible),
        "failed": failed,
    }
    receipt_dir.mkdir(parents=True, exist_ok=True)
    write_atomic(receipt_path, json.dumps(receipt, sort_keys=True, indent=2).encode() + b"\n")
    return {"requested": len(eligible), "failed": failed}


def load_custody(path: Path, sha256: str) -> dict[str, Any] | None:
    """Return the custody payload, or None when it is missing or fails its receipt hash."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if hashlib.sha256(data).hexdigest() != sha256:
        return None
    loaded: dict[str, Any] = json.loads(gzip.decompress(data))
    return loaded


def _num(value: Any) -> float | None:
    out = float(value)
    return None if out != out else out


def fetch_raw(symbol: str, start: date, end: date) -> list[Row]:  # pragma: no cover - live glue
    import yfinance as yf  # type: ignore[import-untyped]

    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    frame = yf.Ticker(symbol).history(
        start=start.isoformat(), end=end.isoformat(), auto_adjust=False, actions=True
    )
    rows: list[Row] = []
    for stamp, row in frame.iterrows():
        rows.append(
            {
                "date": stamp.date().isoformat(),
                "close": _num(row["Close"]),
                "adj_close": _num(row["Adj Close"]),
                "div": _num(row.get("Dividends", 0.0)),
                "split": _num(row.get("Stock Splits", 0.0)),
            }
        )
    return rows
