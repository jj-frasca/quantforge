"""ADR-482's six fixed invented full-parser cells. Never pass actual source paths."""

import hashlib
import io
import json
import os
import platform
import resource
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from typing import TextIO

from app.research.cross_sectional.adr480_once import (
    FSDS_MANIFEST,
    _fsds_zips,
    _read_fsds,
)

REPO = Path(__file__).resolve().parents[3]
ROOT = Path("/tmp/qf-w51-s22-fsds-capacity")
CELLS = [(q, n) for q in (1, 4) for n in (10_000, 50_000, 100_000)]
RSS_LIMIT = 1 << 30
CELL_SECONDS = 60
TOTAL_SECONDS = 600
POLL_SECONDS = 0.1
PIN_PATHS = (
    "docs/evidence/ADR-482/capacity.py",
    "docs/adr/ADR-482-generated-fsds-parser-capacity-envelope.md",
    "backend/app/research/cross_sectional/adr480_once.py",
    "backend/app/research/cross_sectional/fsds_filings.py",
    "backend/app/research/cross_sectional/preregistered_formation.py",
    "backend/app/data/fundamentals.py",
    "backend/uv.lock",
)


def sha(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def rss_peak() -> int:
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def _member(archive: zipfile.ZipFile, name: str) -> TextIO:
    info = zipfile.ZipInfo(name, date_time=(2010, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    return io.TextIOWrapper(archive.open(info, "w"), encoding="utf-8", newline="")


def build_fixture(root: Path, quarters: int, numeric_rows: int) -> dict[str, object]:
    if quarters < 1 or numeric_rows < 4 or numeric_rows % 4:
        raise ValueError(
            "invented geometry requires positive quarters and four facts per filing"
        )
    store = root / "store"
    store.mkdir(parents=True)
    entries = {}
    for quarter in range(1, quarters + 1):
        key = f"synthetic{quarter}"
        path = store / f"{key}.zip"
        with path.open("xb") as handle, zipfile.ZipFile(handle, "w") as archive:
            with _member(archive, "sub.txt") as sub:
                sub.write(
                    "adsh\tcik\tname\tsic\tform\tperiod\tfy\tfp\tfiled\tcountryba\tstprba\tcityba\n"
                )
                for i in range(numeric_rows // 4):
                    cik = 9_000_000_000 + quarter * 1_000_000 + i
                    sub.write(
                        f"SYNTH-{quarter}-{i}\t{cik}\tINVENTED\t2834\t10-K\t20101231\t2010\tFY\t20110301\tUS\tXX\tINVENTED\n"
                    )
            with _member(archive, "num.txt") as num:
                num.write(
                    "adsh\ttag\tversion\tcoreg\tddate\tqtrs\tuom\tvalue\tfootnote\tsegments\tdimh\tiprx\n"
                )
                for i in range(numeric_rows // 4):
                    for tag, count, value in (
                        ("GrossProfit", 4, 40),
                        ("Revenues", 4, 100),
                        ("CostOfRevenue", 4, 60),
                        ("Assets", 0, 200),
                    ):
                        num.write(
                            f"SYNTH-{quarter}-{i}\t{tag}\tus-gaap/2010\t\t20101231\t{count}\tUSD\t{value}\t\t\t\t\n"
                        )
        with zipfile.ZipFile(path) as archive:
            members = {entry.filename: entry.file_size for entry in archive.infolist()}
        entries[key] = {
            "sha256": sha(path),
            "zip_bytes": path.stat().st_size,
            "decoded_member_bytes": members,
        }
    manifest = root / FSDS_MANIFEST
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps({"quarters": entries}, sort_keys=True) + "\n")
    geometry = {
        "quarters": quarters,
        "numeric_rows_per_quarter": numeric_rows,
        "expected_records": quarters * numeric_rows // 4,
        "archives": entries,
        "manifest_sha256": sha(manifest),
    }
    with (root / "geometry.json").open("x") as handle:
        json.dump(geometry, handle, indent=2)
    return geometry


def measure_fixture(root: Path) -> dict[str, object]:
    baseline = rss_peak()
    started = time.monotonic()
    geometry = json.loads((root / "geometry.json").read_text())
    if sha(root / FSDS_MANIFEST) != geometry["manifest_sha256"]:
        raise ValueError("generated manifest changed")
    with _fsds_zips(root, root / "store") as snapshots:
        identities = [{"quarter": s.quarter, "sha256": s.sha256} for s in snapshots]
        filings, sics = _read_fsds(snapshots)
    expected = geometry["expected_records"]
    values_match = all(
        (f.gross_profit, f.revenues, f.cost_of_revenue, f.total_assets)
        == (40, 100, 60, 200)
        for f in filings
    ) and all(s.sic == 2834 for s in sics)
    distinct = len({f.cik for f in filings})
    if (
        len(filings) != expected
        or len(sics) != expected
        or distinct != expected
        or not values_match
    ):
        raise ValueError("invented parser output differs from fixed field/count oracle")
    return {
        "filings": len(filings),
        "sics": len(sics),
        "distinct_ciks": distinct,
        "values_match": values_match,
        "archive_identities": identities,
        "import_baseline_rss_bytes": baseline,
        "peak_rss_bytes": rss_peak(),
        "parse_wall_seconds": time.monotonic() - started,
    }


def _durable(handle: TextIO, row: dict[str, object]) -> None:
    handle.write(json.dumps(row, sort_keys=True) + "\n")
    handle.flush()
    os.fsync(handle.fileno())


def _limit_reason(rss: int, cell_wall: float, total_wall: float) -> str | None:
    if rss > RSS_LIMIT:
        return "RSS"
    if cell_wall > CELL_SECONDS:
        return "CELL_WALL"
    if total_wall > TOTAL_SECONDS:
        return "TOTAL_WALL"
    return None


def run_attempt() -> None:
    started = time.monotonic()
    ROOT.mkdir(exist_ok=False)
    pins = {path: sha(REPO / path) for path in PIN_PATHS}
    geometries = {}
    for q, n in CELLS:
        if time.monotonic() - started > TOTAL_SECONDS:
            raise TimeoutError(
                "capacity generation exceeded total budget; attempt stays spent"
            )
        cell = f"q{q}-n{n}"
        geometries[cell] = build_fixture(ROOT / cell, q, n)
    with (ROOT / "frozen.json").open("x") as handle:
        json.dump(
            {
                "code_pins": pins,
                "geometries": geometries,
                "git_head": subprocess.check_output(
                    ["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True
                ).strip(),
                "python": sys.version,
                "platform": platform.platform(),
                "cell_seconds": CELL_SECONDS,
                "total_seconds": TOTAL_SECONDS,
                "rss_limit_bytes": RSS_LIMIT,
                "poll_seconds": POLL_SECONDS,
            },
            handle,
            indent=2,
        )
        handle.flush()
        os.fsync(handle.fileno())
    all_results = []
    with (ROOT / "events.jsonl").open("x") as events:
        for q, n in CELLS:
            cell = f"q{q}-n{n}"
            if {path: sha(REPO / path) for path in PIN_PATHS} != pins:
                raise ValueError("code changed after capacity freeze; no further cell")
            if time.monotonic() - started > TOTAL_SECONDS:
                raise TimeoutError("total budget spent; no further cell")
            _durable(events, {"cell": cell, "state": "STARTED"})
            before = time.monotonic()
            sampled = 0
            failure = None
            resource_reason = None
            with (
                (ROOT / cell / "stdout.json").open("x") as out,
                (ROOT / cell / "stderr.txt").open("x") as err,
            ):
                child = subprocess.Popen(
                    [
                        sys.executable,
                        str(Path(__file__).resolve()),
                        "--child",
                        str(ROOT / cell),
                    ],
                    stdout=out,
                    stderr=err,
                )
                try:
                    while child.poll() is None:
                        sample = subprocess.run(
                            ["ps", "-o", "rss=", "-p", str(child.pid)],
                            capture_output=True,
                            text=True,
                            check=False,
                            timeout=5,
                        )
                        if sample.returncode == 0 and sample.stdout.strip():
                            sampled = max(sampled, int(sample.stdout.strip()) * 1024)
                        resource_reason = _limit_reason(
                            sampled,
                            time.monotonic() - before,
                            time.monotonic() - started,
                        )
                        if resource_reason:
                            failure = "RESOURCE_CEILING"
                            child.kill()
                            break
                        time.sleep(POLL_SECONDS)
                finally:
                    if child.poll() is None:
                        child.kill()
                    child.wait()
            row = {
                "cell": cell,
                "exit_code": child.returncode,
                "child_pid": child.pid,
                "wall_seconds": time.monotonic() - before,
                "sampled_peak_rss_bytes": sampled,
            }
            if child.returncode == 0 and failure is None:
                result = json.loads((ROOT / cell / "stdout.json").read_text())
                row["measurement"] = result
                resource_reason = _limit_reason(
                    result["peak_rss_bytes"],
                    row["wall_seconds"],
                    time.monotonic() - started,
                )
                if resource_reason:
                    failure = "RESOURCE_CEILING"
            else:
                failure = failure or "CHILD_FAILURE"
            row["resource_reason"] = resource_reason
            row["state"] = failure or "COMPLETE"
            _durable(events, row)
            all_results.append(row)
            if failure:
                raise RuntimeError(
                    f"{cell} {failure}; remaining cells NOT_STARTED, no retry"
                )
    with (ROOT / "complete.json").open("x") as handle:
        json.dump(
            {"verdict": "COMPLETE_GENERATED_ENVELOPE_ONLY", "cells": all_results},
            handle,
            indent=2,
        )
        handle.flush()
        os.fsync(handle.fileno())
    print(
        json.dumps(
            {
                "root": str(ROOT),
                "cells": len(all_results),
                "verdict": "COMPLETE_GENERATED_ENVELOPE_ONLY",
            }
        )
    )


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--child":
        print(json.dumps(measure_fixture(Path(sys.argv[2]))))
    elif sys.argv[1:] == ["--run-fixed-attempt"]:
        run_attempt()
    else:
        raise SystemExit(
            "use --run-fixed-attempt only after independent pre-execution review"
        )
