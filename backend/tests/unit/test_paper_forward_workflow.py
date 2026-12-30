"""Static safety contract for ADR-151's queued paper accrual."""

from pathlib import Path

WORKFLOW_PATH = Path(__file__).resolve().parents[3] / ".github" / "workflows" / "paper-forward.yml"


def _workflow() -> str:
    return WORKFLOW_PATH.read_text(encoding="utf-8")


def test_paper_forward_resolves_current_master_after_concurrency_wait() -> None:
    workflow = _workflow()

    assert "group: paper-forward" in workflow
    assert "cancel-in-progress: false" in workflow
    checkout = workflow.split("- uses: actions/checkout@v5", 1)[1].split("\n\n", 1)[0]
    assert "ref: master" in checkout


def test_weekday_launch_uses_new_york_clock_and_guards_rebase() -> None:
    workflow = _workflow()
    assert 'cron: "27 16 * * 1-5"\n      timezone: "America/New_York"' in workflow
    assert "if: github.ref == 'refs/heads/master'" in workflow
    assert workflow.index(
        "prior=$(git rev-parse HEAD^:data/paper_portfolio.json)"
    ) < workflow.index("git pull --rebase")
    assert (
        workflow.index("git pull --rebase")
        < workflow.index('= "$prior" || exit 1')
        < workflow.index("git push origin")
    )
