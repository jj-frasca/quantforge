"""ADR-448/450 single window entry point for series cohort <i>. Usage (from backend/):
PYTHONPATH=. uv run python scripts/evaluate_cohort_series.py <i>. No overrides, retries or
out-of-window execution. Environment refusals write nothing and may be fixed inside the window."""

import gzip
import json
import platform
import subprocess
import sys
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from typing import Any

from app.research.cross_sectional import cohort_series_evaluator as ev
from app.research.cross_sectional.cohort_custody import DEFAULT_STORE_ROOT

REPO = Path(__file__).resolve().parents[2]
RUN_FIELDS = "databaseId,headSha,createdAt,conclusion,event"
# ADR-450 §1: on 2027-03-18 ADR-442 runs first; whether its root exists is recorded, not gated,
# so a refusal inside the frozen ADR-442 evaluator cannot expire cohort 1.
ADR442_ROOT = Path("/tmp/qf-adr442-prospective-20261214-20270317")


def utc_now() -> datetime:
    return datetime.now(UTC)


def _list_runs(span: str) -> list[dict[str, Any]]:
    cmd = ["gh", "run", "list", "--workflow", "CI", "--event", "push", "--created", span]
    done = subprocess.run(
        [*cmd, "--limit", "1000", "--json", RUN_FIELDS], cwd=REPO, capture_output=True
    )
    if done.returncode != 0:
        raise ev.EnvironmentRefusalError("GitHub run listing failed")
    runs: list[dict[str, Any]] = json.loads(done.stdout)
    return runs


def _runs(repo: ev.GitRepo, index: int, cohort: dict[str, Any]) -> list[dict[str, Any]]:
    """Seal proofs are searched up to the deadline; custody proofs up to the window opening."""
    seen: dict[int, dict[str, Any]] = {}
    deadline = ev._utc(cohort["geometry"]["deadline_utc"])
    for commit in repo.commits(f"{ev.EVIDENCE}/cohort-{index}.json.gz"):
        for run in ev.find_runs(repo, commit, deadline, _list_runs, need_success=True):
            seen[int(run["databaseId"])] = run
    custody_dir = f"{ev.EVIDENCE}/custody/cohort-{index}"
    for name in repo.listing(custody_dir):
        for commit in repo.commits(f"{custody_dir}/{name}"):
            found = ev.find_runs(
                repo, commit, ev.window_open(cohort), _list_runs, need_success=False
            )
            for run in found:
                seen[int(run["databaseId"])] = run
    return list(seen.values())


def _exclusive(path: Path, value: dict[str, Any]) -> None:
    with path.open("x") as handle:
        json.dump(value, handle, indent=2)


def main(index: int) -> int:
    artifact = REPO / f"{ev.EVIDENCE}/cohort-{index}.json.gz"
    local = json.loads(gzip.decompress(artifact.read_bytes()))
    dest = REPO / f"{ev.EVIDENCE}/cohort-{index}-evaluation"
    if len(sys.argv) > 2 and sys.argv[2] == "--archive-custody":
        ev.archive_custody(dest, local, DEFAULT_STORE_ROOT, utc_now())
        print(f"custody payloads archived -> {(dest / 'custody').relative_to(REPO)} (commit it)")
        return 0
    now = utc_now()
    try:
        ev.check_window(local, now)
    except ValueError as error:
        if "EXPIRED" in str(error) and not dest.exists():
            marker = REPO / f"{ev.EVIDENCE}/cohort-{index}-EXPIRED.json"
            _exclusive(
                marker, {"cohort_index": index, "status": "EXPIRED", "observed_at": now.isoformat()}
            )
            print(
                f"EXPIRED -> record the mechanical cause in {marker.relative_to(REPO)} and commit it"
            )
        raise
    if subprocess.run(["git", "fetch", "-q", "origin", "master"], cwd=REPO).returncode != 0:
        raise ev.EnvironmentRefusalError("git fetch origin master failed")
    repo = ev.GitRepo(REPO)
    ev.check_environment(repo)
    ev.check_rule_paths_clean(repo)
    if dest.exists() or repo.listing(f"{ev.EVIDENCE}/cohort-{index}-evaluation"):
        raise ev.EnvironmentRefusalError(f"cohort {index} was already evaluated; never rerun")
    runs = _runs(repo, index, local)
    try:
        cohort, seal = ev.prove_seal(repo, index, runs)
    except ev.SealDefectError as defect:
        marker = REPO / f"{ev.EVIDENCE}/cohort-{index}-CANCELLED.json"
        _exclusive(marker, {"cohort_index": index, "status": "CANCELLED", "defect": str(defect)})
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
        "adr442_root_present": ADR442_ROOT.exists(),
    }
    prepared = ev.Prepared(cohort=cohort, seal=seal, inventory=inventory, identity=identity)

    from app.data.sources.yfinance import YFinanceAdapter

    root = ev.root_for(index)
    try:
        result = ev.evaluate(
            prepared, root, provider=YFinanceAdapter().fetch_price_bars, clock=utc_now
        )
        print(json.dumps(result, indent=2, allow_nan=False))
    finally:
        if root.exists():
            ev.archive(root, dest)
            print(
                f"archived -> {dest.relative_to(REPO)} (commit it now; custody payloads after the window)"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1])))
