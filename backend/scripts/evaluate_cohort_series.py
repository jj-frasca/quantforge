"""ADR-448/450 single window entry point for series cohort <i>. Usage (from backend/):
PYTHONPATH=. uv run python scripts/evaluate_cohort_series.py <i>. No overrides, retries or
out-of-window execution. Environment refusals write nothing and may be fixed inside the window."""

import gzip
import json
import platform
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from importlib.metadata import version
from pathlib import Path
from typing import Any

from app.research.cross_sectional import cohort_series_evaluator as ev
from app.research.cross_sectional.cohort_custody import DEFAULT_STORE_ROOT

REPO = Path(__file__).resolve().parents[2]
RUN_FIELDS = "databaseId,headSha,createdAt,conclusion,event"


def utc_now() -> datetime:
    return datetime.now(UTC)


def _runs_near(repo: ev.GitRepo, commits: set[str]) -> list[dict[str, Any]]:
    """Push CI runs created within two days after each relevant commit (bounded queries)."""
    runs: dict[int, dict[str, Any]] = {}
    for commit in commits:
        day = datetime.fromtimestamp(repo.committer_time(commit), UTC).date()
        span = f"{day.isoformat()}..{(day + timedelta(days=2)).isoformat()}"
        cmd = ["gh", "run", "list", "--workflow", "CI", "--event", "push", "--created", span]
        done = subprocess.run(
            [*cmd, "--limit", "1000", "--json", RUN_FIELDS], cwd=REPO, capture_output=True
        )
        if done.returncode != 0:
            raise ev.EnvironmentRefusalError("GitHub run listing failed")
        for run in json.loads(done.stdout):
            runs[int(run["databaseId"])] = run
    return list(runs.values())


def main(index: int) -> int:
    local = json.loads(
        gzip.decompress((REPO / f"{ev.EVIDENCE}/cohort-{index}.json.gz").read_bytes())
    )
    ev.check_window(local, utc_now())
    if subprocess.run(["git", "fetch", "-q", "origin", "master"], cwd=REPO).returncode != 0:
        raise ev.EnvironmentRefusalError("git fetch origin master failed")
    repo = ev.GitRepo(REPO)
    ev.check_environment(repo)
    custody_dir = f"{ev.EVIDENCE}/custody/cohort-{index}"
    relevant = set(repo.commits(f"{ev.EVIDENCE}/cohort-{index}.json.gz"))
    for name in repo.listing(custody_dir):
        relevant.update(repo.commits(f"{custody_dir}/{name}"))
    runs = _runs_near(repo, relevant)
    try:
        cohort, seal = ev.prove_seal(repo, index, runs)
    except ev.SealDefectError as defect:
        marker = REPO / f"{ev.EVIDENCE}/cohort-{index}-CANCELLED.json"
        with marker.open("x") as handle:
            json.dump({"cohort_index": index, "status": "CANCELLED", "defect": str(defect)}, handle)
        print(f"CANCELLED: {defect} -> commit {marker.relative_to(REPO)}")
        return 2
    inventory = ev.custody_inventory(repo, cohort, runs, DEFAULT_STORE_ROOT)
    identity = {
        "git_revision": repo.run("rev-parse", "HEAD").strip(),
        "rules_in_force": ev.rules_in_force(REPO),
        "lock_sha256": ev.sha((REPO / "backend/uv.lock").read_bytes()),
        "adapter_version": f"yfinance-{version('yfinance')}",
        "python": sys.version,
        "platform": platform.platform(),
    }
    prepared = ev.Prepared(cohort=cohort, seal=seal, inventory=inventory, identity=identity)

    from app.data.sources.yfinance import YFinanceAdapter

    root = ev.root_for(index)
    result = ev.evaluate(prepared, root, provider=YFinanceAdapter().fetch_price_bars, clock=utc_now)
    dest = REPO / f"{ev.EVIDENCE}/cohort-{index}-evaluation"
    ev.archive(root, dest, inventory.usable)
    print(json.dumps(result, indent=2, allow_nan=False))
    print(f"archived -> {dest.relative_to(REPO)} (commit it)")
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1])))
