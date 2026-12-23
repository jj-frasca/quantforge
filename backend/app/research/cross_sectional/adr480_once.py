"""Run ADR-480 once on pinned inputs (§2.10). Synthetic-tested; the freeze commit supplies the pins.

Every pinned file must match before anything is read. The result file is then claimed exclusively,
so a second call refuses without evaluating. The size check is decided next, from the calendar and
synthetic draws; if it refuses, no financial input is read (§2.12). An input that fails assembly is
recorded as ``NOT_RUN_INPUT``. No attempt is ever retried automatically, whatever its receipt says.
"""

import dataclasses
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import BinaryIO

from app.research.cross_sectional.adr454_calendar import SessionCalendar, load_pinned_calendar
from app.research.cross_sectional.adr454_classes import load_class_links
from app.research.cross_sectional.adr480_assembly import build_adr480_inputs
from app.research.cross_sectional.adr480_runner import (
    Adr480Inputs,
    Adr480Result,
    SizeDecision,
    decide_size,
    evaluate_adr480,
)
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


@dataclasses.dataclass(frozen=True)
class _FsdsSnapshot:
    quarter: str
    sha256: str
    handle: BinaryIO


@contextmanager
def _fsds_zips(repo: Path, store: Path) -> Iterator[list[_FsdsSnapshot]]:
    """Own and verify copied archive bytes before claim; never parse a staging path (ADR-481)."""
    quarters = json.loads((repo / FSDS_MANIFEST).read_text())["quarters"]
    snapshots: list[_FsdsSnapshot] = []
    with ExitStack() as stack:
        for quarter, entry in sorted(quarters.items()):
            path = store / f"{quarter}.zip"
            if not path.is_file():
                raise ValueError(f"FSDS {quarter} is missing or differs from its pin")
            snapshot = stack.enter_context(tempfile.TemporaryFile(mode="w+b"))
            with path.open("rb") as source:
                shutil.copyfileobj(source, snapshot, length=1 << 20)
            snapshot.seek(0)
            digest = hashlib.file_digest(snapshot, "sha256").hexdigest()
            if digest != entry["sha256"]:
                raise ValueError(f"FSDS {quarter} is missing or differs from its pin")
            snapshot.seek(0)
            snapshots.append(_FsdsSnapshot(quarter, digest, snapshot))
        yield snapshots


def _read_fsds(snapshots: Sequence[_FsdsSnapshot]) -> tuple[list[AnnualFiling], list[SicRecord]]:
    filings: list[AnnualFiling] = []
    sics: list[SicRecord] = []
    for snapshot in snapshots:
        with zipfile.ZipFile(snapshot.handle) as archive:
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


def _read_and_evaluate(
    repo: Path,
    snapshots: Sequence[_FsdsSnapshot],
    decision: SizeDecision,
    evaluate: Callable[[Adr480Inputs, SizeDecision], Adr480Result],
) -> Adr480Result:
    try:
        filings, sics = _read_fsds(snapshots)
        inputs, _ = build_adr480_inputs(
            calendar=decision.calendar,
            membership=read_membership(repo / MEMBERSHIP),
            class_links=load_class_links(repo / CLASS_LINKS),
            filings=filings,
            sic_records=sics,
            steps=read_steps([repo / p for p in STEPS]),
            june_families=read_june_families([repo / p for p in MARKS]),
            pending_acquisitions=read_acquired(repo / TERMINALS),
        )
    except ValueError as exc:
        return dataclasses.replace(decision.outcome, verdict="NOT_RUN_INPUT", reason=str(exc))
    return evaluate(inputs, decision)


def run_once(
    repo: Path,
    pins: Mapping[str, str],
    out: Path,
    *,
    calendar: SessionCalendar,
    fsds_store: Path,
    decide: Callable[[SessionCalendar], SizeDecision] = decide_size,
    evaluate: Callable[[Adr480Inputs, SizeDecision], Adr480Result] = evaluate_adr480,
    identity: Mapping[str, str] | None = None,
) -> Adr480Result:
    """The claim is written and synced first. Any later failure leaves an ``interrupted`` receipt
    (the attempt is spent and is never retried); success replaces it with ``complete``."""
    verify_pins(repo, pins)
    with _fsds_zips(repo, fsds_store) as snapshots:
        receipt: dict[str, object] = {
            "pins": dict(pins),
            "calendar": _calendar_identity(calendar),
            "identity": dict(identity or {}),
            "fsds_snapshots": [{"quarter": s.quarter, "sha256": s.sha256} for s in snapshots],
        }
        with out.open("x") as handle:
            json.dump({**receipt, "state": "claimed"}, handle, indent=1)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            decision = decide(calendar)
            receipt["size_check"] = decision.outcome.size_calibration
            _replace(out, {**receipt, "state": "claimed"})
            if decision.reference is None:
                result = decision.outcome
            else:
                result = _read_and_evaluate(repo, snapshots, decision, evaluate)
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
    freeze: str,
    code_root: Path | None = None,
    environment: Callable[[Path], None] | None = None,
    calendar: Callable[[Path], SessionCalendar] = load_pinned_calendar,
    decide: Callable[[SessionCalendar], SizeDecision] = decide_size,
    evaluate: Callable[[Adr480Inputs, SizeDecision], Adr480Result] = evaluate_adr480,
) -> Adr480Result:
    """The single entry point after the freeze commit writes ``pins.json``; refused before it.

    Every check, including the checkout's identity (``verify_checkout``), passes before the claim.
    """
    if not (repo / PINS).is_file():
        raise ValueError("ADR-480 is not frozen: no committed pins.json")
    frozen = json.loads((repo / PINS).read_text())
    if _sha256(repo / ADR) != frozen["adr480_sha256"]:
        raise ValueError("ADR-480 differs from the hash its freeze recorded")
    identity = verify_checkout(repo, freeze, frozen, code_root or repo / "backend" / "app")
    (environment or verify_environment)(repo / "backend")
    root.mkdir(parents=True, exist_ok=True)
    return run_once(
        repo,
        frozen["pins"],
        root / "result.json",
        calendar=calendar(repo),
        fsds_store=fsds_store,
        decide=decide,
        evaluate=evaluate,
        identity=identity,
    )


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=False
    )
    if done.returncode != 0:
        raise ValueError(f"git {' '.join(args)} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def verify_checkout(
    repo: Path, freeze: str, frozen: Mapping[str, object], code_root: Path
) -> dict[str, str]:
    """The reviewed code and committed freeze are what runs (ADR-480 §2.10); nothing is read yet.

    ``freeze`` is the accepted hosted freeze commit, supplied by the operator rather than read from
    the commit itself. Returns the identities the receipt records.
    """
    if len(freeze) != 40 or _git(repo, "rev-parse", "HEAD") != freeze:
        raise ValueError(f"HEAD is not the freeze commit {freeze}")
    if not _ancestor(repo, freeze, "refs/remotes/origin/master"):
        raise ValueError("the freeze commit is not on origin/master")
    if _git(repo, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("the checkout is not clean")
    pins_blob = _blob(repo, freeze, PINS)
    if pins_blob is None:
        raise ValueError("pins.json is not committed in the freeze commit")
    build = str(frozen.get("building_commit", ""))
    if len(build) != 40 or not _ancestor(repo, build, freeze):
        raise ValueError(f"building commit {build!r} is not an ancestor of the freeze")
    changed = [p for p in PINNED if _blob(repo, build, p) != _blob(repo, freeze, p)]
    if changed:
        raise ValueError(f"inputs differ from the building commit: {changed}")
    if not Path(__file__).resolve().is_relative_to(code_root.resolve()):
        raise ValueError(f"ADR-480 code is imported from outside {code_root}")
    return {
        "freeze_commit": freeze,
        "tree": _git(repo, "rev-parse", f"{freeze}^{{tree}}"),
        "pins_blob": pins_blob,
        "building_commit": build,
    }


def verify_environment(project: Path) -> None:
    """The installed packages are exactly the committed ``uv.lock`` (offline; nothing installed)."""
    done = subprocess.run(
        ["uv", "sync", "--locked", "--check", "--offline", "--project", str(project)],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        raise ValueError(f"environment differs from uv.lock: {done.stderr.strip()[-300:]}")


def _ancestor(repo: Path, older: str, newer: str) -> bool:
    return (
        subprocess.run(
            ["git", "-C", str(repo), "merge-base", "--is-ancestor", older, newer],
            capture_output=True,
            check=False,
        ).returncode
        == 0
    )


def _blob(repo: Path, commit: str, path: str) -> str | None:
    try:
        return _git(repo, "rev-parse", "--verify", "--quiet", f"{commit}:{path}")
    except ValueError:
        return None
