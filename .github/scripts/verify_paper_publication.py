"""Verify a completed accrual attempt against the book in the trusted master checkout."""

import json
import os
import re
import subprocess
from pathlib import Path

BOOK = "data/paper_portfolio.json"
REPO = "jj-frasca/quantforge"
WORKFLOW = ".github/workflows/paper-forward.yml"


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args])


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def main() -> None:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    run = event["workflow_run"]
    workflow = event["workflow"]
    run_id, attempt = run["id"], run["run_attempt"]
    require(
        os.environ["GITHUB_EVENT_NAME"] == "workflow_run"
        and os.environ["GITHUB_REPOSITORY"] == REPO
        and event["action"] == "completed"
        and event["repository"]["full_name"]
        == run["head_repository"]["full_name"]
        == REPO
        and event["repository"]["default_branch"] == run["head_branch"] == "master"
        and workflow["path"] == run["path"] == WORKFLOW
        and type(workflow["id"]) is int
        and workflow["id"] > 0
        and run["workflow_id"] == workflow["id"]
        and run["event"] in ("schedule", "workflow_dispatch")
        and run["status"] == "completed"
        and run["conclusion"] == "success"
        and all(type(n) is int and n > 0 for n in (run_id, attempt)),
        "Unexpected accrual event",
    )
    base = run["head_sha"]
    require(bool(re.fullmatch("[0-9a-f]{40}", base)), "Invalid run SHA")
    require(
        git("rev-parse", "--is-shallow-repository").strip() == b"false",
        "Incomplete history",
    )
    subprocess.run(["git", "merge-base", "--is-ancestor", base, "HEAD"], check=True)
    commit = (
        git("log", "-1", "--first-parent", "--format=%H", "HEAD", "--", BOOK)
        .decode()
        .strip()
    )
    require(bool(commit), "Missing book publication")
    marker = f"Paper-Attempt: {run_id}/{attempt}"
    matches = (
        git("log", "--format=%H", "--grep=^" + marker + "$", f"{base}..HEAD")
        .decode()
        .splitlines()
    )
    require(matches == [commit], "Missing, superseded or ambiguous publication")
    require(
        len(git("rev-list", "--parents", "-1", commit).split()) == 2, "Unexpected merge"
    )
    require(
        git("diff-tree", "--no-commit-id", "--name-only", "-r", commit).splitlines()
        == [BOOK.encode()],
        "Unexpected publication paths",
    )
    blob = git("rev-parse", f"{commit}:{BOOK}").decode().strip()
    message = git("show", "-s", "--format=%B", commit).decode().rstrip("\n")
    require(
        message
        == f"chore(paper): publish accrued book\n\n{marker}\nPaper-Book: {blob}",
        "Invalid publication message",
    )
    require(
        git("ls-tree", "HEAD", "--", BOOK).startswith(f"100644 blob {blob}\t".encode()),
        "Checkout tree differs from publication",
    )
    path = Path(BOOK)
    require(
        not path.is_symlink()
        and path.is_file()
        and path.read_bytes() == git("cat-file", "blob", blob),
        "Working book differs from publication",
    )
    print(f"Verified paper publication {commit} / blob {blob}")


if __name__ == "__main__":
    main()
