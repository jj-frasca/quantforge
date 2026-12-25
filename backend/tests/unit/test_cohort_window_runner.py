"""ADR-470: the launchd runner for one-shot seal and evaluation windows."""

import fcntl
import subprocess
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import pytest
from scripts import cohort_window_runner as runner

OUT = "docs/evidence/X/out.json"
EARLY = datetime(2027, 3, 18, 9, 0, tzinfo=UTC)
LATE = datetime(2027, 3, 18, 21, 0, tzinfo=UTC)
WRITE = (
    "import pathlib; p = pathlib.Path('../docs/evidence/X/out.json');"
    "p.parent.mkdir(parents=True, exist_ok=True); p.write_text('{}'); print('SECRET 1.23%')"
)


def names(now: datetime) -> list[str]:
    return [step.name for step in runner.due_steps(now)]


def test_nothing_is_due_on_an_ordinary_day() -> None:
    assert names(datetime(2026, 12, 16, 16, 0, tzinfo=UTC)) == []


def test_seal_is_due_only_inside_its_window() -> None:
    assert names(datetime(2027, 3, 10, 20, 59, tzinfo=UTC)) == []
    assert names(datetime(2027, 3, 10, 21, 0, tzinfo=UTC)) == ["seal-2"]
    assert names(datetime(2027, 3, 17, 13, 29, tzinfo=UTC)) == ["seal-2"]
    assert names(datetime(2027, 3, 17, 13, 30, tzinfo=UTC)) == []


def test_adr442_runs_before_cohort_one_on_the_shared_day() -> None:
    assert names(datetime(2027, 3, 18, 0, 0, tzinfo=UTC)) == ["evaluate-adr442", "evaluate-1"]
    assert names(datetime(2027, 3, 18, 23, 59, tzinfo=UTC)) == ["evaluate-adr442", "evaluate-1"]
    assert names(datetime(2027, 3, 19, 0, 0, tzinfo=UTC)) == []


def test_evaluation_days_match_the_runbook_calendar() -> None:
    days = ["2027-06-17", "2027-09-17", "2027-12-16", "2028-03-17", "2028-06-16"]
    for index, day in enumerate([*days, "2028-09-18", "2028-12-15"], start=2):
        noon = datetime.fromisoformat(f"{day}T12:00:00+00:00")
        assert f"evaluate-{index}" in names(noon)


def test_evaluation_waits_for_the_exit_close() -> None:
    step = runner.due_steps(EARLY)[1]
    assert step.probe == date(2027, 3, 17)
    assert step.requires == "docs/evidence/ADR-448/cohort-1.json.gz"


class Sandbox:
    def __init__(self, root: Path) -> None:
        self.origin = root / "origin.git"
        self.repo = root / "repo"
        self.bot = root / "bot"
        self.state = root / "state"
        self.root = root / "eval-root"
        self.git(root, "init", "-q", "--bare", "-b", "master", str(self.origin))
        self.git(root, "clone", "-q", str(self.origin), str(self.repo))
        self.git(self.repo, "checkout", "-q", "-B", "master")
        (self.repo / "backend").mkdir()
        (self.repo / "backend" / "keep.txt").write_text("base\n")
        self.git(self.repo, "add", "-A")
        self.git(self.repo, "commit", "-q", "-m", "base")
        self.git(self.repo, "push", "-q", "-u", "origin", "master")
        self.git(root, "clone", "-q", str(self.origin), str(self.bot))

    def git(self, cwd: Path, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
        ).stdout

    def bot_pushes(self, name: str) -> None:
        path = self.bot / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("bot\n")
        self.git(self.bot, "add", "-A")
        self.git(self.bot, "commit", "-q", "-m", "bot")
        self.git(self.bot, "push", "-q", "origin", "HEAD:master")

    def step(self, code: str = WRITE, **changes: object) -> runner.Step:
        values: dict[str, object] = {
            "name": "step",
            "command": (sys.executable, "-c", code),
            "publish": (OUT,),
            "done": (OUT,),
            "message": "docs(evidence): step",
        }
        return runner.Step(**{**values, **changes})  # type: ignore[arg-type]

    def run(self, step: runner.Step, now: datetime = EARLY, ready: bool = True) -> str:
        return runner.run_step(step, now, self.repo, self.state, probe=lambda _: ready)

    def published(self) -> list[str]:
        return self.git(self.origin, "ls-tree", "-r", "--name-only", "master").split()

    def commits(self, path: str) -> int:
        return len(self.git(self.origin, "log", "--format=%H", "master", "--", path).split())


@pytest.fixture
def box(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Sandbox:
    for key in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{key}_NAME", "t")
        monkeypatch.setenv(f"GIT_{key}_EMAIL", "t@example.invalid")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    return Sandbox(tmp_path)


def test_publishes_the_output_once(box: Sandbox) -> None:
    assert box.run(box.step()) == "published"
    assert OUT in box.published()
    assert box.run(box.step()) == "done"
    assert box.commits(OUT) == 1
    assert len(box.git(box.repo, "worktree", "list").splitlines()) == 1


def test_shared_tree_is_untouched(box: Sandbox) -> None:
    (box.repo / "backend" / "keep.txt").write_text("peer edit\n")
    (box.repo / "staged.txt").write_text("staged\n")
    box.git(box.repo, "add", "staged.txt")
    before = box.git(box.repo, "rev-parse", "HEAD")
    assert box.run(box.step()) == "published"
    assert box.git(box.repo, "rev-parse", "HEAD") == before
    assert (box.repo / "backend" / "keep.txt").read_text() == "peer edit\n"
    assert box.git(box.repo, "diff", "--cached", "--name-only").split() == ["staged.txt"]
    assert "staged.txt" not in box.published()


def test_waits_for_the_close_until_the_fallback_hour(box: Sandbox) -> None:
    step = box.step(probe=date(2027, 3, 17))
    assert box.run(step, EARLY, ready=False) == "waiting"
    assert OUT not in box.published()
    assert box.run(step, LATE, ready=False) == "published"


def test_refusal_writes_nothing_and_may_be_retried(box: Sandbox) -> None:
    assert box.run(box.step("raise SystemExit('refuse')")) == "refused"
    assert box.run(box.step()) == "published"


def test_existing_root_is_never_run_again(box: Sandbox) -> None:
    box.root.mkdir()
    assert box.run(box.step(root=box.root)) == "blocked"
    assert OUT not in box.published()


def test_interrupted_run_is_never_run_again(box: Sandbox, monkeypatch: pytest.MonkeyPatch) -> None:
    def killed(*_: object) -> int:
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(runner, "_launch", killed)
        with pytest.raises(KeyboardInterrupt):
            box.run(box.step())
    assert box.run(box.step()) == "blocked"
    assert OUT not in box.published()


def test_root_without_output_is_archived_not_retried(box: Sandbox) -> None:
    code = f"import pathlib; r = pathlib.Path({str(box.root)!r}); r.mkdir();"
    code += "(r / 'START.json').write_text('{}'); raise SystemExit(1)"
    target = "docs/evidence/Y/evaluation"
    step = box.step(
        code,
        root=box.root,
        copy_to=target,
        copy_names=("START.json", "result.json"),
        publish=(target,),
        done=(f"{target}/START.json",),
    )
    assert box.run(step) == "published"
    assert f"{target}/START.json" in box.published()
    assert box.run(step) == "done"


def test_bot_push_does_not_block_publication(box: Sandbox) -> None:
    box.git(box.repo, "fetch", "-q")
    box.bot_pushes("bot.txt")
    assert box.run(box.step()) == "published"
    assert {OUT, "bot.txt"} <= set(box.published())


def test_output_published_by_another_run_is_not_committed_twice(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    launch = runner._launch

    def raced(step: runner.Step, tree: Path, log: Path) -> int:
        code = launch(step, tree, log)
        box.bot_pushes(OUT)
        return code

    monkeypatch.setattr(runner, "_launch", raced)
    assert box.run(box.step()) == "done"
    assert box.commits(OUT) == 1


def test_failed_push_is_retried_without_running_again(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    launch = runner._launch
    away = box.origin.with_name("away.git")

    def outage(step: runner.Step, tree: Path, log: Path) -> int:
        code = launch(step, tree, log)
        box.origin.rename(away)
        return code

    with monkeypatch.context() as patch:
        patch.setattr(runner, "_launch", outage)
        assert box.run(box.step()) == "unpublished"
    away.rename(box.origin)
    assert box.run(box.step("raise SystemExit('must not run')")) == "published"
    assert OUT in box.published()


def test_unsealed_cohort_is_not_evaluated(box: Sandbox) -> None:
    assert box.run(box.step(requires="docs/evidence/ADR-448/cohort-9.json.gz")) == "not sealed"


def test_outcomes_stay_out_of_the_shared_log(
    box: Sandbox, capsys: pytest.CaptureFixture[str]
) -> None:
    box.run(box.step())
    assert "SECRET" not in capsys.readouterr().out
    assert "SECRET" in (box.state / "step" / "output.log").read_text()


@pytest.mark.parametrize(("now", "expected"), [(EARLY, ["a"]), (LATE, ["a", "b"])])
def test_later_steps_wait_for_an_unfinished_earlier_one(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch, now: datetime, expected: list[str]
) -> None:
    ran: list[str] = []

    def refuse(step: runner.Step, *_: object) -> str:
        ran.append(step.name)
        return "refused"

    monkeypatch.setattr(runner, "due_steps", lambda _: [box.step(name="a"), box.step(name="b")])
    monkeypatch.setattr(runner, "run_step", refuse)
    assert runner.run_due(now, box.repo, box.state) == dict.fromkeys(expected, "refused")
    assert ran == expected


def test_only_one_runner_at_a_time(box: Sandbox, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "due_steps", lambda _: [box.step()])
    box.state.mkdir()
    with (box.state / "lock").open("w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        assert runner.run_due(EARLY, box.repo, box.state) == {}
    assert OUT not in box.published()


@pytest.mark.parametrize(("code", "ready"), [(0, True), (1, False)])
def test_close_check_runs_the_adr468_probe(
    monkeypatch: pytest.MonkeyPatch, code: int, ready: bool
) -> None:
    seen: list[list[str]] = []

    def fake(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        seen.append(command)
        return subprocess.CompletedProcess(command, code)

    monkeypatch.setattr(runner.subprocess, "run", fake)
    assert runner._close_ready(date(2027, 3, 17)) is ready
    assert Path(seen[0][1]).is_file()
    assert seen[0][2:] == ["2027-03-17"]
