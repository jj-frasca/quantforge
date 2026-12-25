"""ADR-470: run whichever one-shot cohort step is due now, then publish its evidence.

Usage (from backend/): PYTHONPATH=. uv run python scripts/cohort_window_runner.py

Launchd calls it every 30 minutes; it exits at once when nothing is due. Sessions use it too,
instead of the seal and evaluation scripts, so the two can never run the same step twice. It works
in its own worktree of origin/master and never touches the shared tree. Its output names steps
and states only: results go to the step's output.log and the published evidence.
"""

import fcntl
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

from app.research.cross_sectional import cohort_series as cs
from app.research.cross_sectional.cohort_series_evaluator import root_for
from app.research.cross_sectional.second_cohort_evaluator import ROOT as ADR442_ROOT

REPO = Path(__file__).resolve().parents[2]
STATE = Path.home() / ".quantforge-windows"
EVIDENCE = "docs/evidence/ADR-448"
ADR442_EVIDENCE = "docs/evidence/ADR-444/evaluation"
FALLBACK_HOUR = 21  # UTC; the runbook's "start anyway" time (ADR-468)
PUSH_ATTEMPTS = 3


@dataclass(frozen=True)
class Step:
    name: str
    command: tuple[str, ...]
    publish: tuple[str, ...]
    done: tuple[str, ...]  # any of these on origin/master means the step is finished
    message: str
    root: Path | None = None
    probe: date | None = None
    requires: str | None = None
    copy_to: str | None = None
    copy_names: tuple[str, ...] = ()


def _python(script: str, *args: str) -> tuple[str, ...]:
    return ("uv", "run", "--frozen", "python", f"scripts/{script}", *args)


def _seal(index: int) -> Step:
    artifact = f"{EVIDENCE}/cohort-{index}.json.gz"
    return Step(
        name=f"seal-{index}",
        command=_python("seal_cohort_series.py", str(index)),
        publish=(artifact,),
        done=(artifact, f"{EVIDENCE}/cohort-{index}-MISSED.json"),
        message=f"docs(evidence): seal ADR-448 cohort {index}",
    )


def _evaluate(index: int) -> Step:
    folder, cancelled = (f"{EVIDENCE}/cohort-{index}-{s}" for s in ("evaluation", "CANCELLED.json"))
    return Step(
        name=f"evaluate-{index}",
        command=_python("evaluate_cohort_series.py", str(index)),
        publish=(folder, cancelled),
        done=(f"{folder}/START.json", cancelled),
        message=f"docs(evidence): archive ADR-448 cohort {index} evaluation",
        root=root_for(index),
        probe=date.fromisoformat(cs.labels(index)[-1]),
        requires=f"{EVIDENCE}/cohort-{index}.json.gz",
    )


def _evaluate_adr442() -> Step:
    return Step(
        name="evaluate-adr442",
        command=_python("second_cohort_study.py"),
        publish=(ADR442_EVIDENCE,),
        done=(f"{ADR442_EVIDENCE}/START.json",),
        message="docs(evidence): archive ADR-442 evaluation receipts",
        root=ADR442_ROOT,
        probe=date.fromisoformat(cs.labels(1)[-1]),
        copy_to=ADR442_EVIDENCE,
        copy_names=("START.json", "candidate.json", "result.json"),
    )


def due_steps(now: datetime) -> list[Step]:
    steps: list[Step] = []
    for index in range(1, len(cs.ENTRIES) + 1):
        opens, deadline = cs.seal_window(index)
        if opens <= now < deadline:
            steps.append(_seal(index))
        if now.astimezone(UTC).date().isoformat() == cs.evaluation_day(index):
            # ADR-450: ADR-442 runs first on the day it shares with cohort 1.
            steps += [_evaluate_adr442()] if index == 1 else []
            steps.append(_evaluate(index))
    return steps


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def _on_origin(repo: Path, paths: tuple[str, ...]) -> bool:
    return bool(_git(repo, "ls-tree", "--name-only", "origin/master", "--", *paths).stdout.strip())


def _launch(step: Step, tree: Path, log: Path) -> int:
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"} | {"PYTHONPATH": "."}
    with log.open("a") as out:
        done = subprocess.run(
            step.command, cwd=tree / "backend", env=env, stdout=out, stderr=subprocess.STDOUT
        )
    return done.returncode


def _close_ready(session: date) -> bool:
    """ADR-468's probe, run from this checkout: exit 0 means READY."""
    script = Path(__file__).with_name("vendor_close_ready.py")
    env = {**os.environ, "PYTHONPATH": str(script.parents[1])}
    command = [sys.executable, str(script), session.isoformat()]
    return subprocess.run(command, env=env, capture_output=True).returncode == 0


def _drop_tree(repo: Path, tree: Path) -> None:
    _git(repo, "worktree", "remove", "--force", str(tree))


def _publish(step: Step, repo: Path, tree: Path) -> str:
    """Commit and push from the step's own tree. A fetch precedes each push, and git rejects the
    push if origin moved in between, so a path another run published is never added twice."""
    _git(tree, "add", "--", *(p for p in step.publish if (tree / p).exists()))
    if _git(tree, "diff", "--cached", "--quiet").returncode:
        commit = _git(tree, "commit", "-q", "-m", step.message)
        if commit.returncode:
            return "unpublished"
    for _ in range(PUSH_ATTEMPTS):
        if _git(tree, "fetch", "-q", "origin", "master").returncode:
            return "unpublished"
        if _on_origin(tree, step.done):
            _drop_tree(repo, tree)
            return "done"
        if _git(tree, "rebase", "-q", "origin/master").returncode:
            _git(tree, "rebase", "--abort")
            return "unpublished"
        if not _git(tree, "push", "-q", "origin", "HEAD:master").returncode:
            _drop_tree(repo, tree)
            return "published"
    return "unpublished"


def run_step(
    step: Step, now: datetime, repo: Path, state: Path, probe: Callable[[date], bool]
) -> str:
    home = state / step.name
    tree, started, finished = home / "tree", home / "started", home / "finished"
    if _git(repo, "fetch", "-q", "origin", "master").returncode:
        return "refused"
    if _on_origin(repo, step.done):
        return "done"
    if step.requires and not _on_origin(repo, (step.requires,)):
        return "not sealed"
    if finished.exists():
        return _publish(step, repo, tree)
    if started.exists() or (step.root and step.root.exists()):
        return "blocked"  # an attempt began and left no finished record: never rerun it
    if step.probe and now.astimezone(UTC).hour < FALLBACK_HOUR and not probe(step.probe):
        return "waiting"
    home.mkdir(parents=True, exist_ok=True)
    if _git(repo, "worktree", "add", "-q", "--detach", str(tree), "origin/master").returncode:
        return "refused"
    started.write_text(now.isoformat())
    _launch(step, tree, home / "output.log")
    if step.root and step.root.exists():
        shutil.copytree(step.root, home / "root", dirs_exist_ok=True)
        if step.copy_to:
            (tree / step.copy_to).mkdir(parents=True, exist_ok=True)
            for name in step.copy_names:
                if (step.root / name).exists():
                    shutil.copy(step.root / name, tree / step.copy_to / name)
    elif not any((tree / path).exists() for path in step.publish):
        _drop_tree(repo, tree)
        started.unlink()
        return "refused"
    finished.write_text(datetime.now(UTC).isoformat())
    return _publish(step, repo, tree)


def run_due(now: datetime, repo: Path, state: Path) -> dict[str, str]:
    steps = due_steps(now)
    if not steps:
        return {}
    state.mkdir(parents=True, exist_ok=True)
    outcomes: dict[str, str] = {}
    with (state / "lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("another runner is active")
            return {}
        for step in steps:
            outcome = run_step(step, now, repo, state, _close_ready)
            outcomes[step.name] = outcome
            print(f"{now:%Y-%m-%dT%H:%MZ} {step.name}: {outcome}", flush=True)
            if outcome in ("refused", "waiting") and now.astimezone(UTC).hour < FALLBACK_HOUR:
                break  # keep the registered order while there is still time to retry
    return outcomes


if __name__ == "__main__":
    run_due(datetime.now(UTC), REPO, STATE)
