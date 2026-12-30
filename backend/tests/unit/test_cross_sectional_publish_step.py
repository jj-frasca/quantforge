"""ADR-473: the hunt workflow's real publish script, run against a temporary git remote."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

from app.research.cross_sectional.pieces import PiecedCrossSectionalStore
from app.research.cross_sectional.search import CrossSectionalExperiment
from app.research.cross_sectional.store import JsonFileCrossSectionalStore
from app.research.lab.gate import GateConfig

ROOT = Path(__file__).resolve().parents[3]
TAGS = "refs/tags/xs-pool/"
pytestmark = pytest.mark.long(30)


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


def _steps() -> list[dict[str, Any]]:
    workflow = yaml.safe_load((ROOT / ".github/workflows/cross-sectional-hunt.yml").read_text())
    steps: list[dict[str, Any]] = workflow["jobs"]["hunt"]["steps"]
    return steps


def _step(prefix: str) -> dict[str, Any]:
    return next(s for s in _steps() if s.get("name", "").startswith(prefix))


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


def _publish(work: Path, during_check: str = "") -> subprocess.CompletedProcess[str]:
    """Run the real step. ``during_check`` is shell run once, while the first commit is checked."""
    shims = work.parent / "bin"
    shims.mkdir(exist_ok=True)
    tool = ROOT / "backend/scripts/cross_sectional_pool.py"
    pool = work / "data/cross_sectional_pool.json"
    once = work.parent / "once.sh"
    once.write_text(during_check)
    shim = shims / "uv"
    shim.write_text(
        "#!/bin/sh\n"
        f'if [ -n "$5" ] && [ -s "{once}" ]; then\n'
        f'  mv "{once}" "{once}.run" && sh -e "{once}.run" >/dev/null 2>&1 || exit 97\n'
        "fi\n"
        'action="$4"; shift 4\n'
        f'[ "$#" -gt 0 ] || set -- "{pool}"\n'
        f'PYTHONPATH="{ROOT / "backend"}" exec "{sys.executable}" "{tool}" "$action" "$@"\n'
    )
    shim.chmod(0o755)
    (work.parent / "output").write_text("")
    env = {
        **os.environ,
        "PATH": f"{shims}{os.pathsep}{os.environ['PATH']}",
        "GITHUB_OUTPUT": str(work.parent / "output"),
    }
    script = _step("Commit cross-sectional")["run"].replace("sleep 5", "sleep 0")
    return subprocess.run(
        ["bash", "-e", "-c", script], cwd=work, env=env, capture_output=True, text=True
    )


def _result(work: Path) -> str:
    return (work.parent / "output").read_text()


def _remote_head(work: Path) -> str:
    return _git(work, "ls-remote", "origin", "master").split()[0]


def _tags(work: Path) -> dict[str, str]:
    """Each publication's tag on the remote, and the commit it points at."""
    lines = _git(work, "ls-remote", "origin", f"{TAGS}*").splitlines()
    return {name.removeprefix(TAGS): commit for commit, name in map(str.split, lines)}


def _upstream_commit(work: Path, kind: str) -> Path:
    """A second clone holding one unpushed commit made by another writer."""
    other = work.parent / "other"
    _git(work.parent, "clone", "-q", "origin.git", "other")
    if kind == "legacy write":
        JsonFileCrossSectionalStore(other / "data/cross_sectional_pool.json").add(_exp(15))
    elif kind == "conflicting piece":
        PiecedCrossSectionalStore(other / "data/cross_sectional_pool.json").add(_exp(15))
    else:
        (other / "unrelated.txt").write_text("safe")
    _git(other, "add", ".")
    _git(other, "commit", "-q", "-m", kind)
    return other


def _published(work: Path) -> list[str]:
    return _git(work, "diff", "--name-only", "origin/master~1", "origin/master").splitlines()


def test_a_hunt_without_a_result_publishes_nothing(repo):
    before = _git(repo, "rev-parse", "origin/master")
    done = _publish(repo)
    assert done.returncode == 0 and "nothing to publish" in done.stdout
    assert _git(repo, "rev-parse", "origin/master") == before
    assert _result(repo) == "result=nothing to publish, the hunt stored no result\n"


def test_each_hunt_publishes_one_new_piece_and_the_manifest(repo):
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    for lifetime in (20, 30):
        store.add(_exp(lifetime))
        done = _publish(repo)
        assert done.returncode == 0, done.stdout + done.stderr
        assert _result(repo) == f"result=published as {_remote_head(repo)}\n"
        changed = _published(repo)
        if lifetime == 20:
            assert changed.pop(0) == "data/cross_sectional_pool.frozen.json"
        piece, manifest = changed
        assert piece.startswith("data/cross_sectional_pool/0000") and piece.endswith(".json.gz")
        assert manifest == "data/cross_sectional_pool/manifest.json"
    assert store.prior_trials() == 30


@pytest.mark.parametrize(
    "damage", ["orphan piece", "frozen file changed", "folder gone", "no piece listed"]
)
def test_a_damaged_pool_is_never_published(repo, damage):
    pool = repo / "data/cross_sectional_pool.json"
    PiecedCrossSectionalStore(pool).add(_exp(20))
    if damage == "orphan piece":
        (repo / "data/cross_sectional_pool/00003-x.json.gz").write_bytes(b"")
    elif damage == "folder gone":
        assert _publish(repo).returncode == 0
        shutil.rmtree(repo / "data/cross_sectional_pool")
    elif damage == "no piece listed":
        assert _publish(repo).returncode == 0
        _truncate(repo, 0)
    else:
        JsonFileCrossSectionalStore(pool).add(_exp(30))
    before = _git(repo, "rev-parse", "origin/master")
    done = _publish(repo)
    assert done.returncode == 1 and "DAMAGED" in done.stdout
    assert _remote_head(repo) == before
    assert "result=NOT PUBLISHED" in _result(repo)


def _truncate(work: Path, keep: int) -> None:
    """Drop the later pieces and their listing together, so the folder still agrees with itself."""
    folder = work / "data/cross_sectional_pool"
    manifest = json.loads((folder / "manifest.json").read_text())
    for entry in manifest["pieces"][keep:]:
        (folder / entry["file"]).unlink()
    del manifest["pieces"][keep:]
    (folder / "manifest.json").write_text(json.dumps(manifest))


def _lose_the_pieces(work: Path) -> None:
    """Another writer deletes the folder and the seal in one published commit."""
    _git(work, "rm", "-rq", "data/cross_sectional_pool", "data/cross_sectional_pool.frozen.json")
    _git(work, "commit", "-q", "-m", "lose the pieces")
    _git(work, "push", "-q", "origin", "HEAD:master")


def test_every_publication_is_tagged_and_no_tag_moves(repo):
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    store.add(_exp(20))
    assert _publish(repo).returncode == 0
    first = _remote_head(repo)
    assert _tags(repo) == {"00002": first}
    store.add(_exp(30))
    assert _publish(repo).returncode == 0
    assert _tags(repo) == {"00002": first, "00003": _remote_head(repo)}


def test_a_hunt_is_refused_after_the_folder_and_the_seal_are_both_lost(repo):
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    store.add(_exp(20))
    assert _publish(repo).returncode == 0
    _lose_the_pieces(repo)
    before = _remote_head(repo)
    assert store.prior_trials() == 10  # the silent fallback that the tags exist to catch
    store.add(_exp(11))
    done = _publish(repo)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "result=NOT PUBLISHED, earlier pieces are missing from master" in _result(repo)
    assert _remote_head(repo) == before


def test_a_hunt_that_replaces_a_published_piece_is_refused(repo):
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    for lifetime in (20, 30):
        store.add(_exp(lifetime))
        assert _publish(repo).returncode == 0
    before = _remote_head(repo)
    _truncate(repo, 1)
    store.add(_exp(25))
    done = _publish(repo)
    assert done.returncode == 1 and "does not start with" in done.stdout, done.stdout + done.stderr
    assert _remote_head(repo) == before


def test_a_pool_restarted_by_another_writer_is_refused(repo):
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    store.add(_exp(20))
    assert _publish(repo).returncode == 0
    _git(repo, "rm", "-rq", "data/cross_sectional_pool", "data/cross_sectional_pool.frozen.json")
    store.add(_exp(12))
    _git(repo, "add", "data")
    _git(repo, "commit", "-q", "-m", "start again")
    _git(repo, "push", "-q", "origin", "HEAD:master")
    before = _remote_head(repo)
    store.add(_exp(13))
    done = _publish(repo)
    assert done.returncode == 1 and "does not start with" in done.stdout, done.stdout + done.stderr
    assert _remote_head(repo) == before


def test_a_hunt_is_refused_after_another_writer_drops_the_newest_piece(repo):
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    for lifetime in (20, 30):
        store.add(_exp(lifetime))
        assert _publish(repo).returncode == 0
    _truncate(repo, 1)
    _git(repo, "add", "data")
    _git(repo, "commit", "-q", "-m", "drop the newest piece")
    _git(repo, "push", "-q", "origin", "HEAD:master")
    before = _remote_head(repo)
    assert store.prior_trials() == 20
    store.add(_exp(21))
    done = _publish(repo)
    assert done.returncode == 1 and "does not start with" in done.stdout, done.stdout + done.stderr
    assert _remote_head(repo) == before


def test_a_hunt_is_refused_after_the_frozen_file_and_its_seal_change_together(repo):
    pool = repo / "data/cross_sectional_pool.json"
    PiecedCrossSectionalStore(pool).add(_exp(20))
    assert _publish(repo).returncode == 0
    pool.write_text(pool.read_text().replace('"lifetime_trials":10', '"lifetime_trials":1'))
    seal = repo / "data/cross_sectional_pool.frozen.json"
    described = json.loads(seal.read_text())
    described["frozen"]["sha256"] = hashlib.sha256(pool.read_bytes()).hexdigest()
    seal.write_text(json.dumps(described))
    _git(repo, "commit", "-q", "-a", "-m", "rewrite the frozen file")
    _git(repo, "push", "-q", "origin", "HEAD:master")
    before = _remote_head(repo)
    store = PiecedCrossSectionalStore(pool)
    assert [e.lifetime_trials for e in store.all()] == [1, 20]
    store.add(_exp(21))
    done = _publish(repo)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "result=NOT PUBLISHED, the frozen file or its seal changed" in _result(repo)
    assert _remote_head(repo) == before


def test_pieces_can_start_again_after_a_rollback_that_removes_the_tags(repo):
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    store.add(_exp(20))
    assert _publish(repo).returncode == 0
    _lose_the_pieces(repo)
    _git(repo, "push", "-q", "origin", f":{TAGS}00002")
    store.add(_exp(30))
    done = _publish(repo)
    assert done.returncode == 0, done.stdout + done.stderr
    assert _tags(repo) == {"00002": _remote_head(repo)}


def test_the_written_rollback_stops_before_any_change_if_the_export_is_too_large(repo):
    text = (ROOT / "docs/adr/ADR-473-cross-sectional-pool-pieces.md").read_text()
    block = text.split("## How to reverse")[1].split("```")[1]
    assert block.count("104857600") == 1
    export = repo.parent / "export.json"
    block = block.replace("104857600", "10").replace("/tmp/xs-export.json", str(export))
    store = PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json")
    store.add(_exp(20))
    assert _publish(repo).returncode == 0
    head, tags = _remote_head(repo), _tags(repo)
    env = {**os.environ, "PATH": f"{repo.parent / 'bin'}{os.pathsep}{os.environ['PATH']}"}
    # Pasted into a shell, so nothing but the block itself can stop it.
    script = block.replace("<merge commit>", "HEAD") + "\necho AFTER"
    done = subprocess.run(["bash", "-c", script], cwd=repo, env=env, capture_output=True, text=True)
    assert export.exists() and "STOP" in done.stdout, done.stdout + done.stderr
    assert _git(repo, "status", "--porcelain") == ""
    assert (_remote_head(repo), _tags(repo), _git(repo, "rev-parse", "HEAD")) == (head, tags, head)


def test_unreadable_tags_are_not_taken_for_absent_ones(repo):
    PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json").add(_exp(20))
    before = _remote_head(repo)
    git = shutil.which("git")
    shim = repo.parent / "bin" / "git"
    shim.parent.mkdir()
    shim.write_text(f'#!/bin/sh\n[ "$1" = ls-remote ] && exit 128\nexec "{git}" "$@"\n')
    shim.chmod(0o755)
    done = _publish(repo)
    shim.unlink()
    assert done.returncode == 1 and "result=NOT PUBLISHED" in _result(repo)
    assert _remote_head(repo) == before


@pytest.mark.parametrize("when", ["before the publish step", "while the commit is checked"])
@pytest.mark.parametrize("kind", ["legacy write", "conflicting piece", "unrelated"])
def test_the_tree_is_checked_again_after_every_rebase(repo, kind, when):
    other = _upstream_commit(repo, kind)
    theirs = _git(other, "rev-parse", "HEAD")
    PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json").add(_exp(20))
    if when == "before the publish step":
        _git(other, "push", "-q", "origin", "HEAD:master")
        done = _publish(repo)
    else:
        done = _publish(repo, during_check=f'git -C "{other}" push -q origin HEAD:master')
    assert _git(repo, "merge-base", theirs, "origin/master") == theirs
    if kind == "unrelated":
        assert done.returncode == 0, done.stdout + done.stderr
        assert _result(repo) == f"result=published as {_remote_head(repo)}\n"
        _git(repo.parent, "clone", "-q", "origin.git", "fresh")
        fresh = PiecedCrossSectionalStore(repo.parent / "fresh/data/cross_sectional_pool.json")
        assert fresh.prior_trials() == 20
        return
    assert done.returncode == 1, done.stdout + done.stderr
    assert _remote_head(repo) == theirs
    assert "result=NOT PUBLISHED" in _result(repo)
    assert not (repo / ".git/rebase-merge").exists()


def test_the_report_is_sent_after_publishing_and_states_the_result():
    names = [s.get("name", "") for s in _steps()]
    report, publish = _step("Slack the summary"), _step("Commit cross-sectional")
    assert names.index(publish["name"]) < names.index(report["name"])
    assert f"steps.{publish['id']}.outputs.result ||" in report["env"]["PUBLICATION"]
    assert "NOT PUBLISHED" in report["env"]["PUBLICATION"]
    assert "$PUBLICATION" in report["run"]
