"""Seal ADR-448 series cohort <i>. Usage (from backend/): PYTHONPATH=. uv run python
scripts/seal_cohort_series.py <i>. Reads only git blobs and sweep-run metadata; no prices."""

import gzip
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.research.cross_sectional import cohort_series as cs
from app.research.cross_sectional.second_cohort_seal import producing_run

REPO = Path(__file__).resolve().parents[2]
POOL = "data/fundamentals_pool.json"
ROSTER = "data/universes/sp500.txt"
PROTOCOL = "docs/adr/ADR-448-quarterly-prospective-cohort-series.md"
EVIDENCE = "docs/evidence/ADR-448"
POLICY = "ADR-441"
BOT = "quantforge-fundamentals-bot"
RUN_FIELDS = "databaseId,workflowName,createdAt,updatedAt,headSha,conclusion"


def _run(*args: str) -> bytes:
    return subprocess.run(list(args), cwd=REPO, check=True, capture_output=True).stdout


def _roster(raw: bytes) -> list[str]:
    lines = (line.strip() for line in raw.decode().splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def _is_ancestor(ancestor: str, head: str) -> bool:
    check = ["git", "merge-base", "--is-ancestor", ancestor, head]
    code = subprocess.run(check, cwd=REPO).returncode
    if code not in (0, 1):
        raise SystemExit(f"refuse: cannot resolve ancestry {ancestor} -> {head} (git {code})")
    return code == 0


def _tracked(path: str) -> bool:
    return any(
        path in _run("git", "ls-tree", "--name-only", rev, path).decode().split()
        for rev in ("HEAD", "origin/master")
    )


def main() -> None:
    index = int(sys.argv[1])
    now = datetime.now(UTC)
    cs.check_clock(index, now)
    _run("git", "fetch", "-q", "origin", "master")
    if not _is_ancestor("HEAD", "origin/master"):
        raise SystemExit("refuse: local HEAD is not on origin/master; pull first")
    if subprocess.run(
        ["git", "diff", "--quiet", "origin/master", "--", PROTOCOL], cwd=REPO
    ).returncode:
        raise SystemExit("refuse: ADR-448 protocol differs from origin/master")
    sealed = {i for i in range(1, 9) if _tracked(f"{EVIDENCE}/cohort-{i}.json.gz")}
    missed = {i for i in range(1, 9) if _tracked(f"{EVIDENCE}/cohort-{i}-MISSED.json")}
    cs.check_chain(index, sealed=sealed, missed=missed)
    previous_index = cs.previous_sealed(index, sealed)
    previous: dict[str, Any] | None = None
    if previous_index is not None:
        previous = json.loads(
            gzip.decompress(
                _run("git", "show", f"origin/master:{EVIDENCE}/cohort-{previous_index}.json.gz")
            )
        )
    opens = cs.seal_window(index)[0].isoformat().replace("+00:00", "Z")
    runs: list[dict[str, Any]] = cs.window_runs(
        json.loads(
            _run(
                "gh",
                "run",
                "list",
                "--workflow",
                "fundamental-sweep.yml",
                "--branch",
                "master",
                "--limit",
                "100",
                "--json",
                RUN_FIELDS,
            )
        ),
        index,
    )
    commits = [
        line.split()
        for line in _run(
            "git",
            "log",
            "--reverse",
            "--format=%H %cI",
            f"--author={BOT}",
            f"--since={opens}",
            "origin/master",
            "--",
            POOL,
        )
        .decode()
        .splitlines()
    ]
    candidates = []
    for revision, committed_at in commits:
        run = producing_run(committed_at, runs)
        head = str(run["headSha"])
        descends = _is_ancestor(cs.SERIES_START_HEAD, head) and (
            previous is None or _is_ancestor(previous["vintage"]["run_head_sha"], head)
        )
        pool = json.loads(_run("git", "show", f"{revision}:{POOL}"))
        roster = _roster(_run("git", "show", f"{revision}:{ROSTER}"))
        candidates.append((revision, pool, roster, run, descends))
    candidates.sort(key=lambda c: str(c[3]["createdAt"]))
    revision, run = cs.first_passing(index, candidates, POLICY)
    head = str(run["headSha"])
    listing = _run("git", "ls-tree", "-r", "--name-only", head, "backend").decode().split()
    scoring = {
        p: hashlib.sha256(_run("git", "show", f"{head}:{p}")).hexdigest()
        for p in cs.scoring_paths(listing)
    }
    pool_raw = _run("git", "show", f"{revision}:{POOL}")
    roster_raw = _run("git", "show", f"{revision}:{ROSTER}")
    artifact = cs.build_artifact(
        index=index,
        records=json.loads(pool_raw),
        roster=_roster(roster_raw),
        policy=POLICY,
        input_revision=revision,
        input_hashes={
            POOL: hashlib.sha256(pool_raw).hexdigest(),
            ROSTER: hashlib.sha256(roster_raw).hexdigest(),
        },
        run=run,
        scoring_hashes=scoring,
        previous_selected=previous["selection"]["selected"] if previous else None,
        previous_index=previous_index,
        protocol_sha256=hashlib.sha256(_run("git", "show", f"HEAD:{PROTOCOL}")).hexdigest(),
        sealed_at=now,
    )
    out = REPO / EVIDENCE / f"cohort-{index}.json.gz"
    out.parent.mkdir(parents=True, exist_ok=True)
    cs.check_clock(index, datetime.now(UTC))
    cs.write_exclusive(out, artifact)
    cohort = json.loads(gzip.decompress(artifact))
    print(json.dumps({"revision": revision, "run": run["databaseId"], **cohort["counts"]}))
    print(f"sealed {out} sha256={hashlib.sha256(artifact).hexdigest()}")


if __name__ == "__main__":
    main()
