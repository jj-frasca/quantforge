"""Frozen ADR452 admission prerequisites; no source clients or target reads.

The reviewed core cannot contain its approving reviews' own hashes. START binds
both the exact reviewed-core bytes and the exact independent prerequisite bytes.
New registered study files may be untracked; baseline application bytes may not
change. No target access or root creation is authorized by building a manifest.
"""

import gzip
import importlib.metadata
import json
import platform
import re
import subprocess
import sys
import time
import zlib
from collections.abc import Callable
from dataclasses import asdict
from datetime import UTC, datetime
from decimal import getcontext
from pathlib import Path
from typing import Any

from app.data.quality.engine import QualityConfig
from app.data.sources.retry import RetryPolicy
from app.research.cross_sectional.historical_capture import (
    ACTUAL_ROOT as ACTUAL_ROOT,
)
from app.research.cross_sectional.historical_capture import (
    CaptureSession,
    ClockReading,
    build_protection,
    digest,
    durable_exclusive,
    encode_json,
    evidence,
)

ADMISSION_START = datetime(2026, 12, 8, tzinfo=UTC)
ADMISSION_END = datetime(2026, 12, 12, tzinfo=UTC)
APPROVAL_DIRECTORY = Path("docs/evidence/ADR-453/actual-preflight")
PROTOCOL = "docs/adr/ADR-453-original-filing-historical-portfolio-pilot.md"
REGISTERED_NEW_PATHS = (
    "backend/app/data/historical_original.py",
    "backend/app/data/historical_vendor.py",
    *(
        f"backend/app/research/cross_sectional/historical_{name}.py"
        for name in ("capture", "pilot", "preflight")
    ),
    "backend/scripts/historical_original_portfolio_study.py",
    *(
        f"backend/tests/unit/test_historical_{name}.py"
        for name in ("original", "capture", "vendor", "pilot", "pilot_end_to_end", "preflight")
    ),
    "backend/tests/fixtures/historical_pilot.py",
)
IMPLEMENTERS = ("/root", "/root/data_review", "/root/pilot_portfolio")
SCOPES = ("backend/app", "backend/scripts", "backend/tests")


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=repo, stderr=subprocess.PIPE)


def _assert_application_clean(repo: Path) -> None:
    """Permit exactly the predeclared new files; baseline bytes stay at HEAD."""
    baseline = set(
        _git(repo, "ls-tree", "-r", "--name-only", "HEAD", "--", *SCOPES).decode().splitlines()
    )
    changed = set(_git(repo, "diff", "HEAD", "--name-only", "--", *SCOPES).decode().splitlines())
    if changed & baseline:
        raise ValueError("tracked application differs from Git HEAD")
    untracked = set(
        _git(repo, "ls-files", "--others", "--exclude-standard", "--", *SCOPES)
        .decode()
        .splitlines()
    )
    if (changed | untracked) - set(REGISTERED_NEW_PATHS):
        raise ValueError("unlisted new application code is outside registered manifest")


def actual_clock() -> ClockReading:
    if sys.platform.startswith("linux"):
        boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        if not re.fullmatch(r"[0-9a-f-]{36}", boot):
            raise ValueError("unsupported Linux boot identity")
        boot = "linux:" + boot
    elif sys.platform == "darwin":
        value = subprocess.check_output(["sysctl", "-n", "kern.boottime"], text=True).strip()
        match = re.search(r"sec\s*=\s*(\d+)\s*,\s*usec\s*=\s*(\d+)", value)
        if match is None:
            raise ValueError("unsupported macOS kern.boottime")
        boot = f"darwin:{match[1]}:{match[2]}"
    else:
        raise ValueError("OS has no supported stable boot identity")
    reading = ClockReading(datetime.now(UTC), time.monotonic(), boot)
    reading.validate()
    return reading


def build_manifest(repo: Path) -> dict[str, Any]:
    """Actual local source/environment fingerprint, without source acquisition."""
    _assert_application_clean(repo)
    tracked = (
        _git(repo, "ls-tree", "-r", "--name-only", "HEAD", "--", "backend/app")
        .decode()
        .splitlines()
    )
    files = set(tracked) | set(REGISTERED_NEW_PATHS)
    files.update(("backend/pyproject.toml", "backend/uv.lock", "Makefile", PROTOCOL))
    for directory in (repo / "docs/evidence/ADR-453/calendar",):
        files.update(str(p.relative_to(repo)) for p in directory.rglob("*") if p.is_file())
    files.update(
        (
            "docs/evidence/ADR-453/prereview-research.md",
            "docs/evidence/ADR-453/prereview-data.md",
            "docs/evidence/ADR-453/preregistered-proposal.md",
            "docs/evidence/ADR-453/quarantine.md",
            "docs/evidence/ADR-453/quarantine-policy-reviews-research.md",
            "docs/evidence/ADR-453/quarantine-policy-reviews-data.md",
            "docs/evidence/ADR-453/reusable-pretarget-paths.json",
        )
    )
    protection = build_protection(repo)
    files.update(path for path in protection["sources"] if ":" not in path)
    file_hashes = {}
    for name in sorted(files):
        path = repo / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"required original manifest path absent/symlink: {name}")
        file_hashes[name] = digest(path.read_bytes())
    context = getcontext()
    info = time.get_clock_info("monotonic")
    dependencies = sorted(
        (d.metadata["Name"], d.version) for d in importlib.metadata.distributions()
    )
    return {
        "protocol": "ADR-452",
        "synthetic": False,
        "git_revision": _git(repo, "rev-parse", "HEAD").decode().strip(),
        "git_committed_at": _git(repo, "show", "-s", "--format=%cI", "HEAD").decode().strip(),
        "file_sha256": file_hashes,
        "registered_new_paths": list(REGISTERED_NEW_PATHS),
        "implementer_ids": list(IMPLEMENTERS),
        "protection": protection,
        "environment": {
            "python": sys.version,
            "executable": sys.executable,
            "platform": platform.platform(),
            "dependencies": dependencies,
        },
        "defaults": {
            "quality": evidence(QualityConfig()),
            "retry": asdict(RetryPolicy()),
            "funded_cost_per_side": "0.001",
            "decimal": {
                "prec": context.prec,
                "rounding": context.rounding,
                "Emin": context.Emin,
                "Emax": context.Emax,
                "capitals": context.capitals,
                "clamp": context.clamp,
                "traps": sorted(k.__name__ for k, v in context.traps.items() if v),
            },
        },
        "clock_policy": {
            "implementation": info.implementation,
            "monotonic": info.monotonic,
            "adjustable": info.adjustable,
            "resolution": info.resolution,
            "acquisition_seconds": 10800,
            "final_seconds": 172800,
            "acquisition_also_ends_at_next_UTC_midnight": True,
        },
        "root": str(ACTUAL_ROOT),
        "admission_start": ADMISSION_START.isoformat(),
        "admission_end": ADMISSION_END.isoformat(),
    }


def _time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("prerequisite times must be aware")
    return parsed.astimezone(UTC)


def _interval(receipt: dict[str, Any], now: datetime, earliest: datetime) -> None:
    if not earliest <= _time(receipt["started_at"]) <= _time(receipt["ended_at"]) <= now:
        raise ValueError("stale, future or invalid prerequisite review/check interval")


def approved_manifest(repo: Path, reading: ClockReading) -> dict[str, Any]:
    """Both independent final approvals and closed successful checks are mandatory."""
    directory = repo / APPROVAL_DIRECTORY
    raw = (directory / "manifest.json").read_bytes()
    core: dict[str, Any] = json.loads(raw)
    if core != json.loads(encode_json(build_manifest(repo))):
        raise ValueError("reviewed application/dependencies/defaults/Git manifest changed")
    manifest_sha = digest(raw)
    hashes = {"manifest.json": manifest_sha}
    earliest = _time(core["git_committed_at"])
    for name, command in (
        ("conformance", "ADR452 complete constructed conformance"),
        ("full-gate", "make check-all"),
    ):
        receipt_raw = (directory / f"{name}.json").read_bytes()
        receipt = json.loads(receipt_raw)
        if (
            receipt["manifest_sha256"] != manifest_sha
            or receipt["closed"] is not True
            or type(receipt["exit_code"]) is not int
            or receipt["exit_code"] != 0
            or receipt["command"] != command
        ):
            raise ValueError(
                "complete conformance and full gate must be CLOSED exit0 and manifest-bound"
            )
        _interval(receipt, reading.utc, earliest)
        log_sha = receipt["log_sha256"]
        if type(log_sha) is not str or re.fullmatch(r"[0-9a-f]{64}", log_sha) is None:
            raise ValueError("prerequisite log hash must be lowercase SHA256 text")
        log_path = directory / f"{name}.log.gz"
        if log_path.is_symlink():
            raise ValueError("prerequisite gzip log cannot be a symbolic link")
        container = log_path.read_bytes()
        if not container.startswith(b"\x1f\x8b"):
            raise ValueError("prerequisite log must be a gzip container")
        try:
            decoded = gzip.decompress(container)
        except (gzip.BadGzipFile, EOFError, zlib.error) as exc:
            raise ValueError("invalid prerequisite gzip log") from exc
        if digest(decoded) != log_sha:
            raise ValueError("prerequisite complete check log hash mismatch")
        hashes[f"{name}.json"] = digest(receipt_raw)
        hashes[f"{name}.log.gz"] = digest(container)
    reviewers = []
    for role in ("research", "data"):
        name = f"final-review-{role}.json"
        review_raw = (directory / name).read_bytes()
        review = json.loads(review_raw)
        if (
            review["role"] != role
            or review["decision"] != "APPROVE"
            or review["nonimplementing"] is not True
            or not review["reviewer_id"].strip()
            or review["reviewer_id"] in core["implementer_ids"]
            or review["manifest_sha256"] != manifest_sha
            or review["conformance_sha256"] != hashes["conformance.json"]
            or not review["reference"].strip()
        ):
            raise ValueError("two fresh independent nonimplementing final APPROVE reviews required")
        _interval(review, reading.utc, earliest)
        reviewers.append(review["reviewer_id"])
        hashes[name] = digest(review_raw)
    if len(set(reviewers)) != 2:
        raise ValueError("independent final reviewer identities must differ")
    return {**core, "reviewed_manifest_sha256": manifest_sha, "prerequisite_sha256": hashes}


def _window(reading: ClockReading) -> None:
    reading.validate()
    if not ADMISSION_START <= reading.utc.astimezone(UTC) < ADMISSION_END:
        raise ValueError("original admission window expired/not open; no renewal")


def admit_actual(
    repo: Path,
    *,
    read: Callable[[], ClockReading] = actual_clock,
    sleep: Callable[[float], None] = time.sleep,
) -> CaptureSession:
    reading = read()
    _window(reading)
    if ACTUAL_ROOT.exists() or ACTUAL_ROOT.is_symlink():
        raise ValueError("original actual root already present; no restart")
    manifest = approved_manifest(repo, reading)
    reading = read()
    _window(reading)
    start = {"protocol": "ADR-452", "clock": evidence(reading), "manifest": manifest}
    ACTUAL_ROOT.mkdir(exist_ok=False)
    raw = encode_json(start)
    durable_exclusive(ACTUAL_ROOT / "START.json", raw)
    durable_exclusive(
        ACTUAL_ROOT / "stage1.started.json", encode_json({"start_sha256": digest(raw)})
    )
    return CaptureSession(ACTUAL_ROOT, start, read=read, sleep=sleep)


def load_continuation(
    repo: Path,
    *,
    acquisition: bool,
    read: Callable[[], ClockReading] = actual_clock,
    sleep: Callable[[float], None] = time.sleep,
) -> CaptureSession:
    reading = read()
    if (ACTUAL_ROOT / "TERMINAL.json").exists():
        raise ValueError("terminal original study cannot continue")
    start = json.loads((ACTUAL_ROOT / "START.json").read_bytes())
    if start["protocol"] != "ADR-452" or start["manifest"] != approved_manifest(repo, reading):
        raise ValueError("original START code/prerequisites changed; no repair")
    session = CaptureSession(ACTUAL_ROOT, start, read=read, sleep=sleep)
    if acquisition:
        if (ACTUAL_ROOT / "stage2.started.json").exists():
            raise ValueError("Stage2 already reserved; permanently INCOMPLETE")
        packet = session.read_seal("ADMISSION_READY")
    else:
        session.read_seal("ADMISSION_READY")
        session.read_seal("ROSTER")
        packet = session.read_seal("ACQUISITION_COMPLETE")
        if (ACTUAL_ROOT / "CLAIMS.json").exists():
            packet = session.read_seal("CLAIMS")
    session._restore(packet)
    # Candidate ledgers precede the final durable decision. Preserve the later
    # receipt lineage too, including planned offline blind/claim continuations.
    for name in ("ADMISSION_READY", "ROSTER", "ACQUISITION_COMPLETE", "CLAIMS"):
        receipt_path = ACTUAL_ROOT / f"{name}.json"
        if receipt_path.exists():
            session.read_seal(name)
            decision = json.loads(receipt_path.read_bytes())["decision_clock"]
            session.last_monotonic = max(session.last_monotonic, decision["monotonic"])
    ready_path = ACTUAL_ROOT / "financial-blind/READY.json"
    if ready_path.exists():
        ready = json.loads(ready_path.read_bytes())
        packet_raw = (ACTUAL_ROOT / "financial-blind/packet.json").read_bytes()
        if ready["packet_sha256"] != digest(packet_raw):
            raise ValueError("blind packet readiness hash changed")
        clock = ready["clock"]
        bound = ClockReading(_time(clock["utc"]), clock["monotonic"], clock["boot_id"])
        session.limits.check(bound, acquisition=False)
        session.last_monotonic = max(session.last_monotonic, bound.monotonic)
    if (
        not acquisition
        and not (ACTUAL_ROOT / "CLAIMS.json").exists()
        and not (ACTUAL_ROOT / "evaluation.started.json").exists()
    ):
        session.check_audit()
    else:
        session.check(acquisition=acquisition)
    return session
