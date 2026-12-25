"""Rehearse merging ADR-473, publishing hunts, and rolling back, in throwaway clones.

Usage: rollback_rehearsal.py REPO BRANCH_COMMIT MASTER_COMMIT BACKEND_PYTHON [RECORDS]

Runs the real publish script of both workflow versions against a temporary remote, with each
version's own code. RECORDS (default 1) keeps only the newest real records, which takes about a minute;
"all" uses the whole pool and takes over ten minutes. Hunts are synthetic. No network is used.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

REPO, BRANCH, MASTER, PYTHON = sys.argv[1:5]
RECORDS = sys.argv[5] if len(sys.argv) > 5 else "1"
POOL = "data/cross_sectional_pool.json"
FOLDER, SEAL = "data/cross_sectional_pool", "data/cross_sectional_pool.frozen.json"
TAGS = "refs/tags/xs-pool/"
RECORD = "docs/adr/ADR-473-cross-sectional-pool-pieces.md"
ADD = """
import sys
from uuid import UUID
from app.research.cross_sectional.search import CrossSectionalExperiment
from app.research.lab.gate import GateConfig
if sys.argv[1] == "pieces":
    from app.research.cross_sectional.pieces import PiecedCrossSectionalStore as Store
else:
    from app.research.cross_sectional.store import JsonFileCrossSectionalStore as Store
store = Store(sys.argv[2])
rows = store.all()
prior = max(r.lifetime_trials for r in rows)
for n in map(int, sys.argv[3:]):
    prior += n
    store.add(CrossSectionalExperiment(experiment_id=UUID(int=n), created_at="2026-12-22T00:00:00Z",
        universe_symbols=["TESTA", "TESTB"], strategy_names=["xs_momentum"],
        gate_config=GateConfig(), trials=[], lifetime_trials=prior))
if len(sys.argv) == 3:
    print(len(rows), prior)
"""


def run(cwd, *args, ok=True, env=None):
    done = subprocess.run(
        args, check=False, cwd=cwd, capture_output=True, text=True, env=env
    )
    if ok and done.returncode:
        raise SystemExit(f"{args[:4]} failed: {done.stdout[-800:]}{done.stderr[-800:]}")
    return done


def git(cwd, *args, ok=True):
    ident = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    return run(cwd, "git", *ident, *args, ok=ok)


def store(work, kind, path, *n):
    env = {**os.environ, "PYTHONPATH": "."}
    out = run(
        work / "backend", PYTHON, "-c", ADD, kind, str(path), *map(str, n), env=env
    )
    return tuple(map(int, out.stdout.split()))


def publish(work, bin_dir):
    flow = yaml.safe_load(
        (work / ".github/workflows/cross-sectional-hunt.yml").read_text()
    )
    step = next(
        s
        for s in flow["jobs"]["hunt"]["steps"]
        if s.get("name", "").startswith("Commit cross-sectional")
    )
    env = {
        **os.environ,
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "GITHUB_OUTPUT": str(work.parent / "output"),
    }
    return run(
        work,
        "bash",
        "-e",
        "-c",
        step["run"].replace("sleep 5", "sleep 0"),
        ok=False,
        env=env,
    )


def clone(top, name):
    git(top, "clone", "-q", "--shared", "--no-checkout", "origin.git", name)
    git(
        top / name,
        "sparse-checkout",
        "set",
        "--no-cone",
        "/backend/",
        "/.github/",
        "/data/cross_*",
        f"/{RECORD}",
    )
    git(top / name, "checkout", "-q", "master")
    return top / name


def head(top):
    return git(top / "origin.git", "rev-parse", "master").stdout.strip()


def tagged(top):
    lines = git(top, "ls-remote", "origin.git", f"{TAGS}*").stdout.splitlines()
    return len(lines)


def check(label, condition):
    print("PASS" if condition else "FAIL", label, flush=True)
    if not condition:
        raise SystemExit(1)


with tempfile.TemporaryDirectory(prefix="qf-adr473-") as name:
    top = Path(name).resolve()
    bin_dir = top / "bin"
    bin_dir.mkdir()
    (bin_dir / "uv").write_text(f'#!/bin/sh\nshift 2\nexec "{PYTHON}" "$@"\n')
    (bin_dir / "uv").chmod(0o755)
    git(top, "clone", "-q", "--bare", "--shared", REPO, "origin.git")
    git(top / "origin.git", "update-ref", "refs/heads/master", MASTER)
    git(top / "origin.git", "symbolic-ref", "HEAD", "refs/heads/master")

    early = clone(top, "early")
    if RECORDS != "all":
        rows = json.loads((early / POOL).read_bytes())[-int(RECORDS) :]
        (early / POOL).write_text(json.dumps(rows, separators=(",", ":")) + "\n")
        git(early, "commit", "-q", "--no-verify", "-m", "trim", "--", POOL)
        git(early, "push", "-q", "origin", "HEAD:master")
    start = head(top)
    base = store(early, "legacy", early / POOL)
    control = top / "control.json"
    control.write_bytes((early / POOL).read_bytes())
    print(
        "base",
        *base,
        control.stat().st_size,
        hashlib.sha256(control.read_bytes()).hexdigest(),
    )

    work = clone(top, "work")
    git(work, "merge", "-q", "--squash", BRANCH)
    git(work, "commit", "-q", "--no-verify", "-m", "merge PR 130")
    merge = git(work, "rev-parse", "HEAD").stdout.strip()
    git(work, "push", "-q", "origin", "HEAD:master")

    store(early, "legacy", early / POOL, 11)
    store(early, "legacy", control, 11, 13, 17)
    check(
        "a hunt that started before the merge still publishes",
        publish(early, bin_dir).returncode == 0,
    )
    git(work, "pull", "-q", "--rebase", "origin", "master")
    for n in (13, 17):
        store(work, "pieces", work / POOL, n)
        check(
            f"new workflow publishes hunt {n}", publish(work, bin_dir).returncode == 0
        )
    check("each of the two hunts has a tag", tagged(top) == 2)
    full = store(work, "pieces", work / POOL)
    check("all hunts counted after the merge", full == (base[0] + 3, base[1] + 41))

    late = clone(top, "late")
    store(late, "pieces", late / POOL, 19)

    wrong = clone(top, "wrong")
    git(wrong, "revert", "--no-edit", merge)
    seen = store(wrong, "legacy", wrong / POOL)
    check(
        f"code-only revert is silent and loses hunts: sees {seen}, true {full}",
        seen == (full[0] - 2, full[1] - 30),
    )

    back = clone(top, "back")
    block = (back / RECORD).read_text().split("## How to reverse")[1].split("```")[1]
    block = block.replace("<merge commit>", merge)
    block = block.replace("/tmp/xs-export.json", str(top / "export.json"))
    for key, value in (("user.name", "t"), ("user.email", "t@example.invalid")):
        git(back, "config", key, value)
    git(back, "config", "core.hooksPath", "/dev/null")
    run(
        back,
        "bash",
        "-c",
        block,
        env={**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"},
    )
    check("the written rollback ran and removed the tags", tagged(top) == 0)
    check(
        "rolled-back file equals one the old writer would have made",
        (back / POOL).read_bytes() == control.read_bytes(),
    )
    check("old code counts every hunt", store(back, "legacy", back / POOL) == full)
    left = git(back, "diff", "--name-only", start, "HEAD").stdout.split()
    check(f"only the pool differs from the old master: {left}", left == [POOL])

    before = head(top)
    result = publish(late, bin_dir)
    check(
        "a new-format hunt finishing after the rollback is refused",
        result.returncode != 0 and head(top) == before,
    )

    store(back, "legacy", back / POOL, 23)
    store(back, "legacy", control, 23)
    check(
        "old workflow publishes the next hunt", publish(back, bin_dir).returncode == 0
    )
    fresh = clone(top, "fresh")
    check(
        "a fresh clone has every hunt, byte for byte",
        (fresh / POOL).read_bytes() == control.read_bytes()
        and store(fresh, "legacy", fresh / POOL) == (full[0] + 1, full[1] + 23),
    )
    print("final", (fresh / POOL).stat().st_size)
