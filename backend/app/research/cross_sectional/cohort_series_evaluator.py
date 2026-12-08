"""ADR-450: window evaluator for ADR-448 series cohorts (preparation: seal proof, custody inventory).

Notes:
    Environment problems (shallow clone, missing origin/master, git errors) raise
    EnvironmentRefusalError before any root exists and may be fixed and rerun inside the window.
    Only a content-proven defect raises SealDefectError, which the CLI records as CANCELLED.
"""

import gzip
import hashlib
import json
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from app.research.cross_sectional.cohort_custody import RECEIPT_FIELDS, iso_week

EVIDENCE = "docs/evidence/ADR-448"
PROTOCOL = "docs/adr/ADR-448-quarterly-prospective-cohort-series.md"
CUSTODY_MODULE = "backend/app/research/cross_sectional/cohort_custody.py"
ORIGIN = "origin/master"


class EnvironmentRefusalError(RuntimeError):
    """A fixable environment problem; nothing is written and the run may be retried."""


class SealDefectError(ValueError):
    """A content-proven defect in the sealed cohort; the cohort is CANCELLED."""


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _utc(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(UTC)


@dataclass(frozen=True)
class GitRepo:
    root: Path

    def run(self, *args: str) -> str:
        done = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
        if done.returncode != 0:
            raise EnvironmentRefusalError(f"git {args[0]} failed ({done.returncode})")
        return done.stdout

    def show(self, rev: str, path: str) -> bytes:
        done = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=self.root, capture_output=True)
        if done.returncode != 0:
            raise EnvironmentRefusalError(f"git show {rev}:{path} failed")
        return done.stdout

    def is_ancestor(self, ancestor: str, head: str) -> bool:
        check = ["git", "merge-base", "--is-ancestor", ancestor, head]
        return subprocess.run(check, cwd=self.root, capture_output=True).returncode == 0

    def commits(self, path: str, *, adds: bool = False) -> list[str]:
        args = ["log", "--full-history", "--no-renames", "--format=%H"]
        if adds:
            args.append("--diff-filter=A")
        return self.run(*args, ORIGIN, "--", path).split()

    def committer_time(self, commit: str) -> int:
        return int(self.run("show", "-s", "--format=%ct", commit).strip())

    def blobs(self, path: str) -> set[str]:
        return {self.run("rev-parse", f"{c}:{path}").strip() for c in self.commits(path)}

    def listing(self, directory: str) -> list[str]:
        out = (
            self.run("ls-tree", "--name-only", f"{ORIGIN}:{directory}")
            if self._has(directory)
            else ""
        )
        return sorted(out.split())

    def _has(self, directory: str) -> bool:
        check = ["git", "cat-file", "-e", f"{ORIGIN}:{directory}"]
        return subprocess.run(check, cwd=self.root, capture_output=True).returncode == 0


def check_environment(repo: GitRepo) -> None:
    if repo.run("rev-parse", "--is-shallow-repository").strip() != "false":
        raise EnvironmentRefusalError("shallow repository")
    repo.run("rev-parse", "--verify", "--quiet", f"{ORIGIN}^{{commit}}")


def ci_proof(
    repo: GitRepo,
    commit: str,
    runs: Sequence[Mapping[str, Any]],
    before: datetime,
    *,
    need_success: bool,
) -> dict[str, Any] | None:
    """The earliest push-triggered CI run on ``commit`` or a descendant created before ``before``."""
    for run in sorted(runs, key=lambda r: str(r["createdAt"])):
        if run.get("event") != "push" or _utc(str(run["createdAt"])) >= before:
            continue
        if need_success and run.get("conclusion") != "success":
            continue
        if repo.is_ancestor(commit, str(run["headSha"])):
            return {"databaseId": run.get("databaseId"), "createdAt": run["createdAt"]}
    return None


def _single_adding_commit(repo: GitRepo, path: str) -> str | None:
    touching = repo.commits(path)
    if len(touching) != 1 or repo.commits(path, adds=True) != touching:
        return None
    return touching[0]


def prove_seal(
    repo: GitRepo, index: int, runs: Sequence[Mapping[str, Any]]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return (cohort, seal record), or raise SealDefectError (ADR-450 §2)."""
    path = f"{EVIDENCE}/cohort-{index}.json.gz"
    commit = _single_adding_commit(repo, path)
    if commit is None:
        raise SealDefectError(f"cohort {index}: artifact is not exactly one adding commit")
    blob = repo.show(commit, path)
    if (repo.root / path).read_bytes() != blob:
        raise SealDefectError(f"cohort {index}: HEAD bytes differ from the seal commit")
    cohort: dict[str, Any] = json.loads(gzip.decompress(blob))
    if cohort.get("series_index") != index:
        raise SealDefectError(f"cohort {index}: artifact series_index mismatch")
    if sha(repo.show(commit, PROTOCOL)) != cohort.get("protocol_sha256"):
        raise SealDefectError(f"cohort {index}: protocol hash at the seal commit mismatch")
    deadline = _utc(cohort["geometry"]["deadline_utc"])
    proof = ci_proof(repo, commit, runs, deadline, need_success=True)
    if proof is None:
        raise SealDefectError(f"cohort {index}: no successful push CI before the seal deadline")
    record = {
        "seal_commit": commit,
        "committer_time": repo.committer_time(commit),
        "ci_run": proof,
        "artifact_sha256": sha(blob),
    }
    return cohort, record


def window_open(cohort: Mapping[str, Any]) -> datetime:
    return datetime.combine(
        date.fromisoformat(cohort["geometry"]["evaluation_day_utc"]), datetime.min.time(), UTC
    )


def holding_weeks(cohort: Mapping[str, Any]) -> set[str]:
    labels = cohort["geometry"]["labels"]
    day, last = date.fromisoformat(labels[0]) + timedelta(days=1), date.fromisoformat(labels[-1])
    weeks: set[str] = set()
    while day <= last:
        weeks.add(iso_week(datetime.combine(day, datetime.min.time(), UTC).replace(hour=17)))
        day += timedelta(days=1)
    return weeks


@dataclass
class Inventory:
    usable: list[dict[str, Any]] = field(default_factory=list)
    counts: dict[str, int] = field(
        default_factory=lambda: dict.fromkeys(
            ("usable", "late", "corrupt", "missing", "unreceipted", "aborted"), 0
        )
    )


def _receipt_class(
    repo: GitRepo,
    path: str,
    receipt: Mapping[str, Any],
    *,
    index: int,
    week: str,
    weeks: set[str],
    module_blobs: set[str],
    runs: Sequence[Mapping[str, Any]],
    opens: datetime,
) -> str:
    commit = _single_adding_commit(repo, path)
    if commit is None or set(receipt) != RECEIPT_FIELDS:
        return "corrupt"
    if receipt["cohort_index"] != index or receipt["week"] != week or week not in weeks:
        return "corrupt"
    if receipt["module_blob"] not in module_blobs:
        return "corrupt"
    proof = ci_proof(repo, commit, runs, opens, need_success=False)
    if proof is None or _utc(str(receipt["fetched_at_utc"])) >= _utc(str(proof["createdAt"])):
        return "late"
    return "usable"


def custody_inventory(
    repo: GitRepo,
    cohort: Mapping[str, Any],
    runs: Sequence[Mapping[str, Any]],
    store_root: Path,
) -> Inventory:
    """Classify every custody receipt and store file; hashes only, never decompresses."""
    index = int(cohort["series_index"])
    directory = f"{EVIDENCE}/custody/cohort-{index}"
    store = store_root / f"cohort-{index}"
    weeks, opens = holding_weeks(cohort), window_open(cohort)
    module_blobs = repo.blobs(CUSTODY_MODULE)
    inventory = Inventory()
    receipted: set[str] = set()
    for name in repo.listing(directory):
        if not name.endswith(".json"):
            continue
        week = name.removesuffix(".json")
        receipted.add(week)
        path = f"{directory}/{name}"
        try:
            receipt = json.loads(repo.show(ORIGIN, path))
        except ValueError:
            inventory.counts["corrupt"] += 1
            continue
        kind = _receipt_class(
            repo,
            path,
            receipt,
            index=index,
            week=week,
            weeks=weeks,
            module_blobs=module_blobs,
            runs=runs,
            opens=opens,
        )
        if kind == "usable":
            data_path = store / f"{week}.json.gz"
            try:
                digest = sha(data_path.read_bytes())
            except OSError:
                kind = "missing"
            else:
                if digest != receipt["sha256"]:
                    kind = "corrupt"
        inventory.counts[kind] += 1
        if kind == "usable":
            inventory.usable.append(
                {"week": week, "path": str(store / f"{week}.json.gz"), "sha256": receipt["sha256"]}
            )
    if store.is_dir():
        for item in sorted(store.iterdir()):
            if (
                item.name.endswith(".json.gz")
                and item.name.removesuffix(".json.gz") not in receipted
            ):
                inventory.counts["unreceipted"] += 1
            elif (
                item.name.startswith("week-")
                and item.name.endswith(".lock")
                and item.name.removeprefix("week-").removesuffix(".lock") not in receipted
            ):
                inventory.counts["aborted"] += 1
    inventory.usable.sort(key=lambda u: str(u["week"]))
    return inventory
