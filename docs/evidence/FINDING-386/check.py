"""Replay the one completed ordinary batch; no acquisition or scientific rerun."""

import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

from receipts import parse_passes

HERE = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    identity = json.loads((HERE / "identity.json").read_text())
    revision = identity["executed_revision"]
    workflow = json.loads((HERE / "workflow.json").read_text())
    assert workflow["id"] == 49711503979 and workflow["run_attempt"] == 1
    assert workflow["event"] == "schedule"
    assert workflow["path"] == ".github/workflows/daily-discovery.yml"
    assert workflow["head_sha"] == revision
    assert workflow["status"] == "completed" and workflow["conclusion"] == "failure"
    run = json.loads((HERE / "run.json").read_text())
    assert run["attempt"] == 1
    assert run["status"] == "completed" and run["conclusion"] == "failure"
    assert run["headSha"] == revision
    jobs = {job["name"]: job for job in run["jobs"]}
    assert len(jobs) == 12
    for name, job in jobs.items():
        assert job["status"] == "completed"
        assert job["conclusion"] == (
            "failure" if name.startswith("discover") else "success"
        )
        if name.startswith("discover"):
            upload = next(s for s in job["steps"] if s["name"] == "Upload shard pool")
            assert upload["conclusion"] == "skipped"
    assert json.loads((HERE / "artifacts.json").read_text()) == {
        "total_count": 0,
        "artifacts": [],
    }
    for path, blob in identity["source_blobs"].items():
        assert git("rev-parse", f"{revision}:{path}") == blob
    for path, revisions in identity["objects"].items():
        assert len(set(revisions.values())) == 1
        for rev, blob in revisions.items():
            assert git("rev-parse", f"{rev}:{path}") == blob
    # Only these two pure, pinned modules execute. No hunt, adapter or search imported.
    loader = {}
    sharder = {}
    for namespace, file in ((loader, "universe_files.py"), (sharder, "sharding.py")):
        path = f"backend/app/research/lab/{file}"
        exec(compile(git("show", f"{revision}:{path}"), path, "exec"), namespace)  # noqa: S102 — two reviewed pure pinned modules
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "universe.txt"
        path.write_text(git("show", f"{revision}:data/universes/discovery.txt"))
        universe = loader["load_universe"](path)
    assert len(universe) == len(set(universe)) == 611
    text = (HERE / "run-extract.log").read_text()
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    lines = [line.split("\t", 2) for line in text.splitlines()]
    for job in jobs:
        checkout = [
            rest.split("Z ", 1)[-1]
            for name, step, rest in lines
            if name == job and step == "Run actions/checkout@v5"
        ]
        assert checkout == ["[command]/usr/bin/git log -1 --format=%H", revision]
    assert "Total of 0 artifact(s) downloaded" in text
    assert (
        "consolidated 0 shard(s) -> 3333 experiments (0 incoming), 298 graduate(s)"
        in text
    )
    actual_nochange = [
        rest
        for name, step, rest in lines
        if name == "consolidate" and step == "Commit pool (if changed)"
    ]
    assert len(actual_nochange) == 1 and actual_nochange[0].endswith("Z no pool change")
    receipts = []
    for shard in range(10):
        symbols = sharder["shard_universe"](universe, 10, shard)
        shard_text = "\n".join(
            rest
            for name, step, rest in lines
            if name == f"discover ({shard})" and step.startswith("Hunt shard")
        )
        rows = parse_passes(shard_text, shard, len(symbols))
        assert len(rows) == 2 and [r["pass"] for r in rows] == [1, 2]
        assert shard_text.count("failed (1); retrying...") == 2
        assert shard_text.count("Process completed with exit code 1.") == 1
        for row in rows:
            assert row["summary"] is not None and row["coverage"] is not None
            coverage = row["coverage"]
            assert coverage["not_reached"] == len(symbols)
            assert all(
                v == 0
                for k, v in coverage.items()
                if k not in ("not_reached", "requested_unique")
            )
            row["job_id"] = jobs[f"discover ({shard})"]["databaseId"]
            receipts.append(row)
    prehash = hashlib.sha256((HERE / "pre-review.md").read_bytes()).hexdigest()
    assert prehash == "0a653cf0bcc7ed3a3d0679b847782853898ebd21cde18b5a3993d3e0492a7e56"
    print(
        json.dumps(
            {
                "run": 49711503979,
                "attempt": 1,
                "unique_requested": 611,
                "shell_receipts": receipts,
                "publication": "none",
                "H1": "PASS_not_reached_branch_only",
                "H2": "NOT_EVALUATED_no_publication",
                "new_economic_trials": 0,
                "alpha_evidence_improved": False,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
