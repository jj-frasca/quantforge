"""Run ADR-480 once on pinned inputs (§2.10). Synthetic-tested; the freeze commit supplies the pins.

Every pinned file must match before anything is read. The result file is then claimed exclusively,
so a second call refuses without evaluating, and an input that fails assembly is recorded as
``NOT_RUN_INPUT``. No attempt is ever retried automatically, whatever its receipt says.
"""

import dataclasses
import hashlib
import json
import os
import zipfile
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from app.research.cross_sectional.adr454_calendar import SessionCalendar, load_pinned_calendar
from app.research.cross_sectional.adr454_classes import load_class_links
from app.research.cross_sectional.adr480_assembly import build_adr480_inputs
from app.research.cross_sectional.adr480_runner import Adr480Inputs, Adr480Result, evaluate_adr480
from app.research.cross_sectional.adr480_tables import (
    read_acquired,
    read_june_families,
    read_membership,
    read_steps,
)
from app.research.cross_sectional.fsds_filings import (
    SicRecord,
    parse_fsds_quarter,
    sic_records,
)
from app.research.cross_sectional.preregistered_formation import AnnualFiling

_E = "docs/evidence"
ADR = "docs/adr/ADR-480-adr454-rule-on-month-end-returns.md"
PINS = f"{_E}/ADR-480/pins.json"
MEMBERSHIP = f"{_E}/ADR-454/membership-2011-2026.json"
CLASS_LINKS = f"{_E}/ADR-454/class-links.json"
MARKS = (f"{_E}/ADR-474/marks-2011-2018.csv.gz", f"{_E}/ADR-474/marks-2019-2026.csv.gz")
STEPS = (f"{_E}/ADR-479/returns-2011-2018.csv.gz", f"{_E}/ADR-479/returns-2019-2026.csv.gz")
TERMINALS = f"{_E}/ADR-478/terminals.json"
FSDS_MANIFEST = f"{_E}/ADR-480/fsds-manifest.json"
CALENDAR = f"{_E}/ADR-454/calendar/xnys-sessions-2011-06-01_2026-06-30.csv"
PINNED: tuple[str, ...] = (
    MEMBERSHIP,
    CLASS_LINKS,
    *MARKS,
    f"{_E}/ADR-474/aliases.json",
    f"{_E}/ADR-475/splits.json",
    f"{_E}/ADR-475/reviewed.json",
    f"{_E}/ADR-476/separations.json",
    f"{_E}/ADR-476/distributions.json",
    f"{_E}/ADR-477/dividends.csv.gz",
    f"{_E}/ADR-477/reviewed.json",
    TERMINALS,
    f"{_E}/ADR-478/values.json",
    *STEPS,
    FSDS_MANIFEST,
    CALENDAR,
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def _fsds_zips(repo: Path, store: Path) -> list[Path]:
    """Every FSDS quarter in the pinned manifest, each matching its SHA-256."""
    quarters = json.loads((repo / FSDS_MANIFEST).read_text())["quarters"]
    paths = []
    for quarter, entry in sorted(quarters.items()):
        path = store / f"{quarter}.zip"
        if not path.is_file() or _sha256(path) != entry["sha256"]:
            raise ValueError(f"FSDS {quarter} is missing or differs from its pin")
        paths.append(path)
    return paths


def _read_fsds(paths: Sequence[Path]) -> tuple[list[AnnualFiling], list[SicRecord]]:
    filings: list[AnnualFiling] = []
    sics: list[SicRecord] = []
    for path in paths:
        with zipfile.ZipFile(path) as archive:
            sub = archive.read("sub.txt").decode("utf-8", errors="replace")
            num = archive.read("num.txt").decode("utf-8", errors="replace")
        filings += parse_fsds_quarter(sub, num)
        sics += sic_records(sub)
    return filings, sics


def verify_pins(repo: Path, pins: Mapping[str, str]) -> None:
    if set(pins) != set(PINNED):
        raise ValueError(f"pins must name exactly the {len(PINNED)} ADR-480 inputs")
    bad = [
        path for path in PINNED if not (repo / path).is_file() or _sha256(repo / path) != pins[path]
    ]
    if bad:
        raise ValueError(f"input SHA-256 mismatch: {bad}")


def _calendar_identity(calendar: SessionCalendar) -> dict[str, object]:
    joined = "\n".join(d.strftime("%Y-%m-%d") for d in calendar.sessions)
    return {
        "sessions": len(calendar.sessions),
        "start": calendar.start.strftime("%Y-%m-%d"),
        "end": calendar.end.strftime("%Y-%m-%d"),
        "sha256": hashlib.sha256(joined.encode()).hexdigest(),
    }


def _replace(out: Path, receipt: Mapping[str, object]) -> None:
    """Swap the receipt in whole, so a reader never sees a partial file."""
    partial = out.with_name(out.name + ".partial")
    with partial.open("w") as handle:
        json.dump(receipt, handle, indent=1)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(partial, out)


def run_once(
    repo: Path,
    pins: Mapping[str, str],
    out: Path,
    *,
    calendar: SessionCalendar,
    fsds_store: Path,
    evaluate: Callable[[Adr480Inputs], Adr480Result] = evaluate_adr480,
) -> Adr480Result:
    """The claim is written and synced first. Any later failure leaves an ``interrupted`` receipt
    (the attempt is spent and is never retried); success replaces it with ``complete``."""
    verify_pins(repo, pins)
    zips = _fsds_zips(repo, fsds_store)
    receipt: dict[str, object] = {
        "pins": dict(pins),
        "calendar": _calendar_identity(calendar),
    }
    with out.open("x") as handle:
        json.dump({**receipt, "state": "claimed"}, handle, indent=1)
        handle.flush()
        os.fsync(handle.fileno())
    try:
        try:
            filings, sics = _read_fsds(zips)
            inputs, _ = build_adr480_inputs(
                calendar=calendar,
                membership=read_membership(repo / MEMBERSHIP),
                class_links=load_class_links(repo / CLASS_LINKS),
                filings=filings,
                sic_records=sics,
                steps=read_steps([repo / p for p in STEPS]),
                june_families=read_june_families([repo / p for p in MARKS]),
                pending_acquisitions=read_acquired(repo / TERMINALS),
            )
        except ValueError as exc:
            result = Adr480Result(verdict="NOT_RUN_INPUT", reason=str(exc))
        else:
            result = evaluate(inputs)
    except BaseException as exc:
        _replace(out, {**receipt, "state": "interrupted", "error": repr(exc)})
        raise
    _replace(out, {**receipt, "state": "complete", "result": dataclasses.asdict(result)})
    return result


def launch(
    repo: Path,
    fsds_store: Path,
    root: Path,
    *,
    calendar: Callable[[Path], SessionCalendar] = load_pinned_calendar,
    evaluate: Callable[[Adr480Inputs], Adr480Result] = evaluate_adr480,
) -> Adr480Result:
    """The single entry point after the freeze commit writes ``pins.json``; refused before it."""
    if not (repo / PINS).is_file():
        raise ValueError("ADR-480 is not frozen: no committed pins.json")
    frozen = json.loads((repo / PINS).read_text())
    if _sha256(repo / ADR) != frozen["adr480_sha256"]:
        raise ValueError("ADR-480 differs from the hash its freeze recorded")
    root.mkdir(parents=True, exist_ok=True)
    return run_once(
        repo,
        frozen["pins"],
        root / "result.json",
        calendar=calendar(repo),
        fsds_store=fsds_store,
        evaluate=evaluate,
    )
