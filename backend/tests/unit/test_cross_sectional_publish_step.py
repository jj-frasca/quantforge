"""ADR-473: the hunt workflow's real publish script, run against a temporary git remote."""

import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from app.research.cross_sectional.pieces import PiecedCrossSectionalStore
from app.research.cross_sectional.search import CrossSectionalExperiment
from app.research.cross_sectional.store import JsonFileCrossSectionalStore
from app.research.lab.gate import GateConfig

ROOT = Path(__file__).resolve().parents[3]


def _git(cwd: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    done = subprocess.run(["git", *identity, *args], cwd=cwd, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


def _exp(lifetime: int) -> CrossSectionalExperiment:
    return CrossSectionalExperiment(
        universe_symbols=["A", "B"],
        strategy_names=["xs_momentum"],
        gate_config=GateConfig(),
        trials=[],
        lifetime_trials=lifetime,
    )


def _script() -> str:
    workflow = yaml.safe_load((ROOT / ".github/workflows/cross-sectional-hunt.yml").read_text())
    steps = workflow["jobs"]["hunt"]["steps"]
    return next(s["run"] for s in steps if s.get("name", "").startswith("Commit cross-sectional"))


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q", "--bare", "-b", "master", "origin.git")
    _git(tmp_path, "clone", "-q", "origin.git", "work")
    work = tmp_path / "work"
    (work / "backend").mkdir()
    (work / "backend" / "keep").write_text("")
    (work / "data").mkdir()
    JsonFileCrossSectionalStore(work / "data/cross_sectional_pool.json").add(_exp(10))
    _git(work, "add", ".")
    _git(work, "commit", "-q", "-m", "seed")
    _git(work, "push", "-q", "origin", "HEAD:master")
    return work


def _publish(work: Path) -> subprocess.CompletedProcess[str]:
    shims = work.parent / "bin"
    shims.mkdir(exist_ok=True)
    tool = ROOT / "backend/scripts/cross_sectional_pool.py"
    pool = work / "data/cross_sectional_pool.json"
    shim = shims / "uv"
    shim.write_text(
        f'#!/bin/sh\nPYTHONPATH="{ROOT / "backend"}" exec "{sys.executable}" "{tool}" "$4" "{pool}"\n'
    )
    shim.chmod(0o755)
    env = {**os.environ, "PATH": f"{shims}{os.pathsep}{os.environ['PATH']}"}
    return subprocess.run(
        ["bash", "-e", "-c", _script()], cwd=work, env=env, capture_output=True, text=True
    )


def _published(work: Path) -> list[str]:
    return _git(work, "diff", "--name-only", "HEAD~1", "origin/master").splitlines()


def test_a_hunt_without_a_result_publishes_nothing(repo):
    before = _git(repo, "rev-parse", "origin/master")
    done = _publish(repo)
    assert done.returncode == 0 and "no cross-sectional pool change" in done.stdout
    assert _git(repo, "rev-parse", "origin/master") == before


def test_each_hunt_publishes_one_new_piece_and_the_manifest(repo):
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    for lifetime in (20, 30):
        store.add(_exp(lifetime))
        done = _publish(repo)
        assert done.returncode == 0, done.stdout + done.stderr
        piece, manifest = _published(repo)
        assert piece.startswith("data/cross_sectional_pool/0000") and piece.endswith(".json.gz")
        assert manifest == "data/cross_sectional_pool/manifest.json"
    assert store.prior_trials() == 30


@pytest.mark.parametrize("damage", ["orphan piece", "frozen file changed"])
def test_a_damaged_pool_is_never_published(repo, damage):
    pool = repo / "data/cross_sectional_pool.json"
    PiecedCrossSectionalStore(pool).add(_exp(20))
    if damage == "orphan piece":
        (repo / "data/cross_sectional_pool/00003-x.json.gz").write_bytes(b"")
    else:
        JsonFileCrossSectionalStore(pool).add(_exp(30))
    before = _git(repo, "rev-parse", "origin/master")
    done = _publish(repo)
    assert done.returncode == 1 and "DAMAGED" in done.stdout
    assert _git(repo, "ls-remote", "origin", "master").split()[0] == before
