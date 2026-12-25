"""Exercise both workflow commands against synthetic Git objects, without a remote."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
BOOK = "data/paper_portfolio.json"
REPO = "jj-frasca/quantforge"
WORKFLOW = ".github/workflows/paper-forward.yml"


@pytest.mark.parametrize(
    "case",
    [
        "published",
        "unrelated descendant",
        "rebased",
        "skip",
        "no change",
        "no change dirty",
        "no change executable",
        "no change output failure",
        "no change symlink",
        "no change descendant",
        "output failure",
        "failed",
        "wrong attempt",
        "wrong run",
        "missing proof",
        "duplicate trailer",
        "malformed",
        "duplicate commit",
        "moved book",
        "dirty checkout",
        "fork",
        "other workflow",
        "other branch",
        "unrelated head",
        "missing attempt",
    ],
)
def test_publication(tmp_path: Path, case: str) -> None:
    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=tmp_path, text=True).strip()

    git("init", "-q", "-b", "master")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    book = tmp_path / BOOK
    book.parent.mkdir()
    book.write_text("old")
    if case == "no change executable":
        book.chmod(0o755)
    git("add", BOOK)
    git("commit", "-qm", "base")
    base = git("rev-parse", "HEAD")
    if case == "rebased":
        git("checkout", "-qb", "writer")
    if not case.startswith("no change") and case != "skip":
        book.write_text("new")

    source = (ROOT / WORKFLOW).read_text()
    command = source.split("      - name: Commit accrued portfolio (if changed)", 1)[1]
    command = command.split("        run: |\n", 1)[1]
    # Exercise the actual publisher. Replace only remote operations; keep real local Git.
    shim = 'git() { case "$1" in pull|push) return 0;; *) command git "$@";; esac; };\n'
    subprocess.run(
        ["bash", "-eo", "pipefail", "-c", shim + command],
        cwd=tmp_path,
        env={**os.environ, "GITHUB_RUN_ID": "12", "GITHUB_RUN_ATTEMPT": "1"},
        check=True,
    )
    if case.startswith("no change") or case == "skip":
        assert git("rev-parse", "HEAD") == base
    if case == "rebased":
        git("checkout", "-q", "master")
        git("commit", "--allow-empty", "-qm", "unrelated")
        git("checkout", "-q", "writer")
        git("rebase", "master")
    if case in ("unrelated descendant", "duplicate commit"):
        msg = git("log", "-1", "--format=%B") if case == "duplicate commit" else "notes"
        git("commit", "--allow-empty", "-qm", msg)
    if case in ("missing proof", "duplicate trailer", "malformed"):
        msg = git("log", "-1", "--format=%B")
        msg = {
            "missing proof": "plain",
            "duplicate trailer": msg + "\nPaper-Attempt: 12/1",
            "malformed": msg + "x",
        }[case]
        git("commit", "--amend", "-qm", msg)
    if case in ("dirty checkout", "moved book"):
        book.write_text("other")
        if case == "moved book":
            git("commit", "-qam", "replacement")
    if case == "no change dirty":
        book.write_text("dirty")
    if case == "no change symlink":
        book.unlink()
        target = tmp_path / "target"
        target.write_text("old")
        book.symlink_to(target)
    if case == "no change descendant":
        git("commit", "--allow-empty", "-qm", "unrelated")
    workflow = {"id": 7, "path": WORKFLOW}
    run = {
        "id": 13 if case == "wrong run" else 12,
        "run_attempt": 2 if case == "wrong attempt" else 1,
        "head_sha": "a" * 40 if case == "unrelated head" else base,
        "workflow_id": 8 if case == "other workflow" else 7,
        "path": WORKFLOW,
        "head_repository": {"full_name": "fork/repo" if case == "fork" else REPO},
        "head_branch": "topic" if case == "other branch" else "master",
        "event": "schedule",
        "status": "completed",
        "conclusion": "failure" if case == "failed" else "success",
    }
    if case == "missing attempt":
        del run["run_attempt"]
    event = tmp_path / "event.json"
    event.write_text(
        json.dumps(
            {
                "action": "completed",
                "workflow": workflow,
                "workflow_run": run,
                "repository": {"full_name": REPO, "default_branch": "master"},
            }
        )
    )
    output = tmp_path / "output"
    if case in ("output failure", "no change output failure"):
        output.mkdir()
    result = subprocess.run(
        [sys.executable, "-I", ROOT / ".github/scripts/verify_paper_publication.py"],
        cwd=tmp_path,
        env={
            **os.environ,
            "GITHUB_EVENT_PATH": str(event),
            "GITHUB_EVENT_NAME": "workflow_run",
            "GITHUB_REPOSITORY": REPO,
            "GITHUB_OUTPUT": str(output),
        },
        capture_output=True,
        text=True,
    )
    authorized = case in ("published", "unrelated descendant", "rebased")
    no_publication = case in ("no change", "skip")
    assert (result.returncode == 0) == (authorized or no_publication)
    if no_publication:
        assert "NO_PUBLICATION: unchanged HEAD; automatic broker not authorized" in result.stdout
    if authorized or no_publication:
        assert output.read_text() == f"authorized={str(authorized).lower()}\n"
    elif output.is_file():
        assert "authorized=true" not in output.read_text()


MANUAL = ["published", "later commit", "by hand", "by hand after", "dirty", "wrong blob", "extra"]


@pytest.mark.parametrize("case", MANUAL)
def test_a_manual_run_needs_the_book_that_the_accrual_published(tmp_path: Path, case: str) -> None:
    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=tmp_path, text=True).strip()

    def publish(text: str, message: str = "") -> None:
        book.write_text(text)
        git("add", BOOK)
        blob = "b" * 40 if case == "wrong blob" else git("rev-parse", f":{BOOK}")
        proof = f"chore(paper): publish accrued book\n\nPaper-Attempt: 12/1\nPaper-Book: {blob}"
        git("commit", "-qm", message or proof)

    git("init", "-q", "-b", "master")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    book = tmp_path / BOOK
    book.parent.mkdir()
    publish("old", "base")
    if case == "extra":
        (tmp_path / "other").write_text("x")
        git("add", "other")
    publish("new", "edited by hand" if case == "by hand" else "")
    if case == "later commit":
        git("commit", "--allow-empty", "-qm", "unrelated")
    if case == "by hand after":
        publish("newer", "edited by hand")
    if case == "dirty":
        book.write_text("dirty")
    output = tmp_path / "output"
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"ref": "refs/heads/master"}))
    result = subprocess.run(
        [sys.executable, "-I", ROOT / ".github/scripts/verify_paper_publication.py"],
        cwd=tmp_path,
        env={
            **os.environ,
            "GITHUB_EVENT_PATH": str(event),
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REPOSITORY": REPO,
            "GITHUB_OUTPUT": str(output),
        },
        capture_output=True,
        text=True,
    )
    authorized = case in ("published", "later commit")
    assert (result.returncode == 0) == authorized, result.stderr
    assert output.is_file() == authorized
    if authorized:
        assert output.read_text() == "authorized=true\n"


def test_verification_precedes_setup_for_every_run() -> None:
    source = (ROOT / ".github/workflows/paper-broker.yml").read_text()
    assert (
        source.index("id: publication")
        < source.index("Install uv")
        < source.index("ALPACA_API_KEY")
    )
    verify = source.split("- name: Verify triggering book publication", 1)[1].split("\n\n", 1)[0]
    assert "if:" not in verify
    assert "workflow_dispatch: {}" in source
    for name in ("paper-forward", "paper-broker"):
        workflow = (ROOT / f".github/workflows/{name}.yml").read_text()
        step = next(step for step in workflow.split("      - ") if " | tee " in step)
        assert "shell: bash" in step
        cmd = step.split("run: ", 1)[1].strip()
        result = subprocess.run(
            [
                "bash",
                "-eo",
                "pipefail",
                "-c",
                "uv() { return 37; }; "
                + cmd.replace('"$GITHUB_WORKSPACE/paper_out.txt"', "/dev/null").replace(
                    '"$GITHUB_WORKSPACE/broker_out.txt"', "/dev/null"
                ),
            ]
        )
        assert result.returncode == 37


def test_every_post_verification_step_requires_explicit_authorization() -> None:
    source = (ROOT / ".github/workflows/paper-broker.yml").read_text()
    downstream = source.split("      - name: Install uv", 1)[1]
    steps = ["      - name: Install uv" + downstream.split("      - name:", 1)[0]]
    steps.extend("      - name:" + step for step in downstream.split("      - name:")[1:])
    assert len(steps) == 5
    for step in steps:
        condition = next(
            line.strip() for line in step.splitlines() if line.strip().startswith("if:")
        )
        assert "workflow_dispatch" not in condition
        assert "steps.publication.outputs.authorized == 'true'" in condition
        if "always()" in condition:
            assert (
                "steps.publication.outcome == 'success' && steps.publication.outputs.authorized"
                in condition
            )
