"""Seal the ADR-442 cohort. Usage (from backend/): PYTHONPATH=. uv run python
scripts/seal_second_prospective.py. Reads only git blobs and sweep-run metadata; no prices."""

import gzip
import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.research.cross_sectional import second_cohort_seal as seal

REPO = Path(__file__).resolve().parents[2]
POOL = "data/fundamentals_pool.json"
ROSTER = "data/universes/sp500.txt"
PROTOCOL = "docs/adr/ADR-442-seal-second-prospective-quality-value-portfolio.md"
ADR418 = "docs/evidence/ADR-418/cohort.json.gz"
OUT = REPO / "docs/evidence/ADR-442/cohort.json.gz"
BOT = "quantforge-fundamentals-bot"
RUN_FIELDS = "databaseId,workflowName,createdAt,updatedAt,headSha,conclusion"


def _run(*args: str) -> bytes:
    return subprocess.run(list(args), cwd=REPO, check=True, capture_output=True).stdout


def _roster(raw: bytes) -> list[str]:
    lines = (line.strip() for line in raw.decode().splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def _descends(head: str) -> bool:
    check = ["git", "merge-base", "--is-ancestor", seal.MIN_HEAD, head]
    return subprocess.run(check, cwd=REPO).returncode == 0


def main() -> None:
    now = datetime.now(UTC)
    seal.check_clock(now)
    _run("git", "fetch", "-q", "origin", "master")
    if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", PROTOCOL], cwd=REPO).returncode:
        raise SystemExit("refuse: ADR-442 protocol has uncommitted edits")
    runs: list[dict[str, Any]] = [
        r
        for r in json.loads(
            _run(
                "gh",
                "run",
                "list",
                "--workflow",
                "fundamental-sweep.yml",
                "--limit",
                "100",
                "--json",
                RUN_FIELDS,
            )
        )
        if r["createdAt"] >= seal.FIRST_RUN_CREATED
    ]
    commits = [
        line.split()
        for line in _run(
            "git",
            "log",
            "--reverse",
            "--format=%H %cI",
            f"--author={BOT}",
            f"--since={seal.FIRST_RUN_CREATED}",
            "origin/master",
            "--",
            POOL,
        )
        .decode()
        .splitlines()
    ]
    candidates = []
    for revision, committed_at in commits:
        run = seal.producing_run(committed_at, runs)
        pool = json.loads(_run("git", "show", f"{revision}:{POOL}"))
        roster = _roster(_run("git", "show", f"{revision}:{ROSTER}"))
        candidates.append((revision, pool, roster, run, _descends(str(run["headSha"]))))
    revision, run = seal.first_passing(candidates)
    pool_raw = _run("git", "show", f"{revision}:{POOL}")
    roster_raw = _run("git", "show", f"{revision}:{ROSTER}")
    adr418_raw = _run("git", "show", f"HEAD:{ADR418}")
    artifact = seal.build_artifact(
        records=json.loads(pool_raw),
        roster=_roster(roster_raw),
        input_revision=revision,
        input_hashes={
            POOL: hashlib.sha256(pool_raw).hexdigest(),
            ROSTER: hashlib.sha256(roster_raw).hexdigest(),
        },
        run=run,
        adr418_selected=json.loads(gzip.decompress(adr418_raw))["selection"]["selected"],
        adr418_cohort_sha256=hashlib.sha256(adr418_raw).hexdigest(),
        protocol_sha256=hashlib.sha256(_run("git", "show", f"HEAD:{PROTOCOL}")).hexdigest(),
        sealed_at=now,
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    seal.write_exclusive(OUT, artifact)
    cohort = json.loads(gzip.decompress(artifact))
    print(json.dumps({"revision": revision, "run": run["databaseId"], **cohort["counts"]}))
    print(f"sealed {OUT} sha256={hashlib.sha256(artifact).hexdigest()}")


if __name__ == "__main__":
    main()
