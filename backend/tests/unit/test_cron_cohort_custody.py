"""ADR-462: the custody runner publishes receipts even after a bot pushed first."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "cron_cohort_custody.sh"
RECEIPT = "docs/evidence/ADR-448/custody/cohort-1/2026-W52.json"


class Sandbox:
    def __init__(self, root: Path) -> None:
        self.home = root / "home"
        self.origin = root / "origin.git"
        self.repo = root / "repo"
        self.bot = root / "bot"
        self.tmp = root / "tmp"
        self.tmp.mkdir()
        stub = self.home / ".local" / "bin" / "uv"
        stub.parent.mkdir(parents=True)
        stub.write_text(
            "#!/usr/bin/env bash\n"
            f'receipt="$PWD/../{RECEIPT}"\n'
            '[[ -e "$receipt" ]] && { echo "already ran"; exit 1; }\n'
            'mkdir -p "$(dirname "$receipt")" && echo \'{"requested": 1}\' > "$receipt"\n'
        )
        stub.chmod(0o755)
        self.env = {
            "HOME": str(self.home),
            "PATH": os.environ["PATH"],
            "TMPDIR": str(self.tmp),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.invalid",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.invalid",
        }
        self.git(root, "init", "-q", "--bare", "-b", "master", str(self.origin))
        self.git(root, "clone", "-q", str(self.origin), str(self.repo))
        self.git(self.repo, "checkout", "-q", "-B", "master")
        script = self.repo / "backend" / "scripts" / SCRIPT.name
        script.parent.mkdir(parents=True)
        shutil.copy(SCRIPT, script)
        (self.repo / "shared.txt").write_text("base\n")
        self.git(self.repo, "add", "-A")
        self.git(self.repo, "commit", "-q", "-m", "base")
        self.git(self.repo, "push", "-q", "-u", "origin", "master")
        self.git(root, "clone", "-q", str(self.origin), str(self.bot))

    def git(self, cwd: Path, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=cwd, env=self.env, check=True, capture_output=True, text=True
        ).stdout

    def bot_pushes(self, name: str = "bot.txt") -> None:
        (self.bot / name).write_text("bot\n")
        self.git(self.bot, "add", "-A")
        self.git(self.bot, "commit", "-q", "-m", "bot")
        self.git(self.bot, "push", "-q", "origin", "HEAD:master")

    def run(self) -> str:
        script = self.repo / "backend" / "scripts" / SCRIPT.name
        done = subprocess.run(
            ["/bin/bash", str(script)], env=self.env, capture_output=True, text=True, check=False
        )
        return done.stdout + done.stderr

    def published(self) -> list[str]:
        return self.git(self.origin, "ls-tree", "-r", "--name-only", "master").split()


@pytest.fixture
def sandbox(tmp_path: Path) -> Sandbox:
    return Sandbox(tmp_path)


def test_fast_forward_publishes_receipt(sandbox: Sandbox) -> None:
    sandbox.run()
    assert RECEIPT in sandbox.published()


def test_receipt_is_published_when_a_bot_pushed_first(sandbox: Sandbox) -> None:
    sandbox.bot_pushes()
    out = sandbox.run()
    assert {RECEIPT, "bot.txt"} <= set(sandbox.published()), out


def test_fallback_leaves_peer_work_and_local_branch_alone(sandbox: Sandbox) -> None:
    (sandbox.repo / "peer.txt").write_text("peer\n")
    sandbox.git(sandbox.repo, "add", "peer.txt")
    sandbox.git(sandbox.repo, "commit", "-q", "-m", "peer commit, not pushed")
    (sandbox.repo / "shared.txt").write_text("peer edit in progress\n")
    (sandbox.repo / "staged.txt").write_text("staged\n")
    sandbox.git(sandbox.repo, "add", "staged.txt")
    sandbox.bot_pushes()

    out = sandbox.run()

    published = sandbox.published()
    assert RECEIPT in published, out
    assert "peer.txt" not in published
    assert "staged.txt" not in published
    assert (sandbox.repo / "shared.txt").read_text() == "peer edit in progress\n"
    assert sandbox.git(sandbox.repo, "diff", "--cached", "--name-only").split() == ["staged.txt"]
    assert "peer commit, not pushed" in sandbox.git(sandbox.repo, "log", "--format=%s")
    assert len(sandbox.git(sandbox.repo, "worktree", "list").splitlines()) == 1


def test_later_run_does_not_publish_the_same_receipt_twice(sandbox: Sandbox) -> None:
    sandbox.bot_pushes()
    sandbox.run()
    before = sandbox.git(sandbox.origin, "rev-parse", "master")
    sandbox.run()
    assert sandbox.git(sandbox.origin, "rev-parse", "master") == before


def test_unpublished_receipt_is_retried_after_an_outage(sandbox: Sandbox) -> None:
    sandbox.bot_pushes()
    away = sandbox.origin.with_name("away.git")
    sandbox.origin.rename(away)
    sandbox.run()
    away.rename(sandbox.origin)
    assert RECEIPT not in sandbox.published()
    sandbox.run()
    assert RECEIPT in sandbox.published()
    assert len(sandbox.git(sandbox.repo, "worktree", "list").splitlines()) == 1
