"""ADR-480's run-once wrapper (§2.10), on a synthetic repository only."""

import gzip
import hashlib
import json
import subprocess
import zipfile
from collections.abc import Callable, Sequence
from itertools import pairwise
from pathlib import Path
from typing import BinaryIO

import pandas as pd
import pytest

from app.research.cross_sectional import adr480_once as once
from app.research.cross_sectional.adr454_calendar import SessionCalendar
from app.research.cross_sectional.adr480_runner import (
    Adr480Inputs,
    Adr480Result,
    SizeDecision,
)
from app.research.cross_sectional.fixed_b_test import fixed_b_reference

SESSIONS = pd.bdate_range("2011-06-01", "2013-07-31")
CALENDAR = SessionCalendar(sessions=SESSIONS, start=SESSIONS[0], end=SESSIONS[-1])
CIKS = [f"{i + 1:010d}" for i in range(50)]
MONTHS = list(pd.period_range("2011-06", "2013-07", freq="M").strftime("%Y-%m"))


def _write(path: Path, raw: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def _store(root: Path, sic: str) -> str:
    sub = "adsh\tcik\tname\tsic\tform\tperiod\tfy\tfp\tfiled\n" + "".join(
        f"{c}-a\t{int(c)}\tSYNTHETIC\t{sic}\t10-K\t20101231\t2010\tFY\t20110301\n" for c in CIKS
    )
    num = "adsh\ttag\tversion\tcoreg\tddate\tqtrs\tuom\tvalue\tfootnote\n"
    path = root / "fsds" / "2011q1.zip"
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("sub.txt", sub)
        archive.writestr("num.txt", num)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return json.dumps({"quarters": {"2011q1": {"sha256": digest}}})


def _repo(root: Path, sic: str = "2834") -> dict[str, str]:
    rows = [[f"T{i:02d}", cik, "synthetic"] for i, cik in enumerate(CIKS)]
    keys = [f"{cik}:T{i:02d}" for i, cik in enumerate(CIKS)]
    steps = "class_key,after,by,months,gross,split,separation,dividends,ending,flags\n" + "".join(
        f"{k},{a},{b},1,0.01000000,,,,0,\n" for k in keys for a, b in pairwise(MONTHS)
    )
    marks = "class_key,month,price,band,families\n" + "".join(
        f"{k},{y}-06,10,0,dws+tiaa\n" for k in keys for y in (2011, 2012, 2013)
    )
    files = {
        once.MEMBERSHIP: json.dumps(
            {"years": {str(y): {"rows": rows} for y in (2011, 2012, 2013)}}
        ),
        once.CLASS_LINKS: json.dumps({"links": []}),
        once.TERMINALS: json.dumps({"terminals": [], "pending": []}),
        once.FSDS_MANIFEST: _store(root, sic),
    }
    for path in once.PINNED:
        raw = files.get(path, f"synthetic {path}").encode()
        if path in once.STEPS:
            raw = gzip.compress(
                steps.encode() if path == once.STEPS[0] else steps.split("\n")[0].encode() + b"\n"
            )
        if path in once.MARKS:
            raw = gzip.compress(
                marks.encode() if path == once.MARKS[0] else marks.split("\n")[0].encode() + b"\n"
            )
        _write(root / path, raw)
    return {path: hashlib.sha256((root / path).read_bytes()).hexdigest() for path in once.PINNED}


def _decided(calendar: SessionCalendar) -> SizeDecision:
    outcome = Adr480Result(verdict="", n_months=24, size_calibration={"0.0/t5": 0.05})
    return SizeDecision(calendar, outcome, fixed_b_reference(24, draws=100, seed=454))


class _Spy:
    def __init__(self) -> None:
        self.calls: list[Adr480Inputs] = []

    def __call__(self, inputs: Adr480Inputs, decision: SizeDecision) -> Adr480Result:
        assert decision.calendar is inputs.calendar
        self.calls.append(inputs)
        return Adr480Result(verdict="NOT_RUN_SHORT", reason="synthetic", n_months=24)


def _run(root: Path, pins: dict[str, str], spy: _Spy) -> Adr480Result:
    return once.run_once(
        root,
        pins,
        root / "result.json",
        calendar=CALENDAR,
        fsds_store=root / "fsds",
        decide=_decided,
        evaluate=spy,
    )


def test_run_once_writes_the_result_with_its_pins(tmp_path: Path) -> None:
    pins = _repo(tmp_path)
    spy = _Spy()
    result = _run(tmp_path, pins, spy)
    assert result.verdict == "NOT_RUN_SHORT"
    assert len(spy.calls) == 1
    assert len(spy.calls[0].members_by_formation[pd.Timestamp("2012-06-29")]) == 50
    written = json.loads((tmp_path / "result.json").read_text())
    assert written["result"]["verdict"] == "NOT_RUN_SHORT"
    assert written["pins"] == pins
    manifest = json.loads((tmp_path / once.FSDS_MANIFEST).read_text())
    assert written["fsds_snapshots"] == [
        {"quarter": q, "sha256": row["sha256"]} for q, row in sorted(manifest["quarters"].items())
    ]


def test_run_once_given_a_changed_input_refuses_before_reading(tmp_path: Path) -> None:
    pins = _repo(tmp_path)
    (tmp_path / once.TERMINALS).write_text("changed")
    spy = _Spy()
    with pytest.raises(ValueError, match=r"ADR-478/terminals\.json"):
        _run(tmp_path, pins, spy)
    assert spy.calls == []
    assert not (tmp_path / "result.json").exists()


def test_run_once_given_pins_that_omit_an_input_refuses(tmp_path: Path) -> None:
    pins = _repo(tmp_path)
    del pins[once.STEPS[1]]
    with pytest.raises(ValueError, match="pins"):
        _run(tmp_path, pins, _Spy())


def test_run_once_never_runs_twice(tmp_path: Path) -> None:
    pins = _repo(tmp_path)
    _run(tmp_path, pins, _Spy())
    spy = _Spy()
    with pytest.raises(FileExistsError):
        _run(tmp_path, pins, spy)
    assert spy.calls == []


def test_run_once_records_an_assembly_failure_as_not_run_input(tmp_path: Path) -> None:
    pins = _repo(tmp_path, sic="")
    spy = _Spy()
    result = _run(tmp_path, pins, spy)
    assert result.verdict == "NOT_RUN_INPUT"
    assert "input limit" in result.reason
    assert spy.calls == []
    assert (
        json.loads((tmp_path / "result.json").read_text())["result"]["verdict"] == "NOT_RUN_INPUT"
    )


def test_run_once_given_a_changed_fsds_zip_refuses_before_reading(tmp_path: Path) -> None:
    pins = _repo(tmp_path)
    with zipfile.ZipFile(tmp_path / "fsds" / "2011q1.zip", "a") as archive:
        archive.writestr("extra.txt", "x")
    spy = _Spy()
    with pytest.raises(ValueError, match="2011q1"):
        _run(tmp_path, pins, spy)
    assert spy.calls == []
    assert not (tmp_path / "result.json").exists()


def test_run_once_given_a_failure_after_the_claim_leaves_an_interrupted_receipt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Dot (QF-ADR474-PRICE-QA-01): a post-claim failure must not leave an empty, ambiguous file."""
    pins = _repo(tmp_path)

    def broken(_: object) -> object:
        raise FileNotFoundError("synthetic read failure")

    monkeypatch.setattr(once, "_read_fsds", broken)
    with pytest.raises(FileNotFoundError):
        _run(tmp_path, pins, _Spy())
    receipt = json.loads((tmp_path / "result.json").read_text())
    assert receipt["state"] == "interrupted"
    assert "FileNotFoundError" in receipt["error"]
    assert receipt["pins"] == pins
    assert "result" not in receipt
    spy = _Spy()
    with pytest.raises(FileExistsError):
        _run(tmp_path, pins, spy)
    assert spy.calls == []


READERS = (
    "_read_fsds",
    "read_membership",
    "load_class_links",
    "read_steps",
    "read_june_families",
    "read_acquired",
    "build_adr480_inputs",
)


@pytest.mark.parametrize("verdict", ["NOT_RUN_SIZE", "NOT_RUN_SHORT"])
def test_run_once_given_a_refused_size_decision_reads_no_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, verdict: str
) -> None:
    """FINDING-404: the size decision binds before any financial reader, after the claim."""
    pins = _repo(tmp_path)
    out = tmp_path / "result.json"
    for name in READERS:
        monkeypatch.setattr(once, name, lambda *_, **__: pytest.fail("an input was read"))

    def refuse(calendar: SessionCalendar) -> SizeDecision:
        assert json.loads(out.read_text())["state"] == "claimed"
        outcome = Adr480Result(verdict=verdict, size_calibration={"0.0/t5": 0.07})
        return SizeDecision(calendar, outcome, None)

    spy = _Spy()
    result = once.run_once(
        tmp_path,
        pins,
        out,
        calendar=CALENDAR,
        fsds_store=tmp_path / "fsds",
        decide=refuse,
        evaluate=spy,
    )
    assert result.verdict == verdict
    assert spy.calls == []
    receipt = json.loads(out.read_text())
    assert receipt["state"] == "complete"
    assert receipt["result"]["verdict"] == verdict
    assert receipt["size_check"] == {"0.0/t5": 0.07}
    with pytest.raises(FileExistsError):
        _run(tmp_path, pins, spy)


def test_run_once_by_default_decides_from_the_pinned_calendar_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pins = _repo(tmp_path)
    for name in READERS:
        monkeypatch.setattr(once, name, lambda *_, **__: pytest.fail("an input was read"))
    result = once.run_once(
        tmp_path,
        pins,
        tmp_path / "result.json",
        calendar=CALENDAR,
        fsds_store=tmp_path / "fsds",
    )
    assert result.verdict == "NOT_RUN_SHORT"
    assert result.n_months == 24


def test_run_once_saves_a_passing_size_decision_before_the_first_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pins = _repo(tmp_path, sic="")
    out = tmp_path / "result.json"
    read_fsds = once._read_fsds
    seen: list[dict[str, object]] = []

    def first_read(
        snapshots: Sequence[once._FsdsSnapshot],
    ) -> tuple[list[once.AnnualFiling], list[once.SicRecord]]:
        seen.append(json.loads(out.read_text()))
        return read_fsds(snapshots)

    monkeypatch.setattr(once, "_read_fsds", first_read)
    result = _run(tmp_path, pins, _Spy())
    assert [r["state"] for r in seen] == ["claimed"]
    assert seen[0]["size_check"] == {"0.0/t5": 0.05}
    assert result.verdict == "NOT_RUN_INPUT"
    assert result.size_calibration == {"0.0/t5": 0.05}


def test_run_once_given_a_crash_in_the_size_check_leaves_an_interrupted_receipt(
    tmp_path: Path,
) -> None:
    pins = _repo(tmp_path)

    def crash(_: SessionCalendar) -> SizeDecision:
        raise MemoryError("synthetic")

    with pytest.raises(MemoryError):
        once.run_once(
            tmp_path,
            pins,
            tmp_path / "result.json",
            calendar=CALENDAR,
            fsds_store=tmp_path / "fsds",
            decide=crash,
        )
    receipt = json.loads((tmp_path / "result.json").read_text())
    assert receipt["state"] == "interrupted"
    assert "size_check" not in receipt


def test_run_once_binds_the_calendar_identity_to_the_receipt(tmp_path: Path) -> None:
    pins = _repo(tmp_path)
    _run(tmp_path, pins, _Spy())
    receipt = json.loads((tmp_path / "result.json").read_text())
    assert receipt["state"] == "complete"
    calendar = receipt["calendar"]
    assert calendar["sessions"] == len(SESSIONS)
    assert (calendar["start"], calendar["end"]) == ("2011-06-01", "2013-07-31")
    joined = "\n".join(d.strftime("%Y-%m-%d") for d in SESSIONS)
    assert calendar["sha256"] == hashlib.sha256(joined.encode()).hexdigest()
    assert once.CALENDAR in once.PINNED


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _hosted(
    tmp_path: Path, *, adr_sha: str | None = None, build: str | None = None
) -> tuple[Path, str]:
    """A synthetic checkout: inputs built in one commit, pins.json frozen in the next, both hosted."""
    repo = tmp_path / "repo"
    repo.mkdir()
    pins = _repo(repo)
    _write(repo / once.ADR, b"synthetic ADR-480")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "build")
    built = _git(repo, "rev-parse", "HEAD")
    _write(
        repo / once.PINS,
        json.dumps(
            {
                "adr480_sha256": adr_sha or hashlib.sha256(b"synthetic ADR-480").hexdigest(),
                "building_commit": build or built,
                "pins": pins,
            }
        ).encode(),
    )
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "freeze")
    freeze = _git(repo, "rev-parse", "HEAD")
    _git(repo, "update-ref", "refs/remotes/origin/master", freeze)
    return repo, freeze


def _synced(_: Path) -> None:
    return None


def _launch(
    repo: Path, freeze: str, spy: _Spy, environment: Callable[[Path], None] = _synced
) -> Adr480Result:
    return once.launch(
        repo,
        repo / "fsds",
        repo.parent / "results",
        freeze=freeze,
        code_root=Path(once.__file__).resolve().parents[2],
        environment=environment,
        calendar=lambda _: CALENDAR,
        decide=_decided,
        evaluate=spy,
    )


def _refuses(repo: Path, freeze: str, match: str) -> None:
    spy = _Spy()
    with pytest.raises(ValueError, match=match):
        _launch(repo, freeze, spy)
    assert spy.calls == []
    assert not (repo.parent / "results").exists()


def test_launch_refuses_before_the_freeze(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _repo(repo)
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "build")
    head = _git(repo, "rev-parse", "HEAD")
    _git(repo, "update-ref", "refs/remotes/origin/master", head)
    _refuses(repo, head, "not frozen")


def test_launch_refuses_when_the_adr_differs_from_its_frozen_hash(tmp_path: Path) -> None:
    _refuses(*_hosted(tmp_path, adr_sha="0" * 64), "ADR-480")


def test_launch_given_an_uncommitted_matching_pins_file_refuses(tmp_path: Path) -> None:
    """The matching pins file sits in the checkout, ignored and clean, but the freeze lacks it."""
    repo, _ = _hosted(tmp_path)
    _git(repo, "rm", "-q", "--cached", once.PINS)
    _git(repo, "commit", "-qm", "unpin")
    (repo / ".git" / "info" / "exclude").write_text(once.PINS + "\n")
    head = _git(repo, "rev-parse", "HEAD")
    _git(repo, "update-ref", "refs/remotes/origin/master", head)
    _refuses(repo, head, "not committed")


def test_launch_given_a_dirty_evaluator_with_unchanged_data_refuses(tmp_path: Path) -> None:
    repo, freeze = _hosted(tmp_path)
    _write(repo / "backend/app/research/cross_sectional/adr480_runner.py", b"edited")
    _refuses(repo, freeze, "clean")


def test_launch_given_a_head_other_than_the_freeze_refuses(tmp_path: Path) -> None:
    repo, freeze = _hosted(tmp_path)
    _write(repo / "backend/app/other.py", b"later")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "later")
    _git(repo, "update-ref", "refs/remotes/origin/master", _git(repo, "rev-parse", "HEAD"))
    _refuses(repo, freeze, "HEAD")


def test_launch_given_a_freeze_not_on_origin_master_refuses(tmp_path: Path) -> None:
    repo, freeze = _hosted(tmp_path)
    _git(repo, "update-ref", "refs/remotes/origin/master", f"{freeze}~1")
    _refuses(repo, freeze, "origin/master")


def test_launch_given_a_wrong_building_commit_refuses(tmp_path: Path) -> None:
    _refuses(*_hosted(tmp_path, build="f" * 40), "not an ancestor")


def test_launch_given_inputs_changed_after_the_building_commit_refuses(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _repo(repo)
    _write(repo / once.ADR, b"synthetic ADR-480")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "build")
    built = _git(repo, "rev-parse", "HEAD")
    pins = _repo(repo, sic="6022")
    _write(
        repo / once.PINS,
        json.dumps(
            {
                "adr480_sha256": hashlib.sha256(b"synthetic ADR-480").hexdigest(),
                "building_commit": built,
                "pins": pins,
            }
        ).encode(),
    )
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "freeze")
    freeze = _git(repo, "rev-parse", "HEAD")
    _git(repo, "update-ref", "refs/remotes/origin/master", freeze)
    _refuses(repo, freeze, "inputs differ")


def test_launch_given_code_imported_from_elsewhere_refuses(tmp_path: Path) -> None:
    repo, freeze = _hosted(tmp_path)
    spy = _Spy()
    with pytest.raises(ValueError, match="imported"):
        once.launch(
            repo,
            repo / "fsds",
            repo.parent / "results",
            freeze=freeze,
            calendar=lambda _: CALENDAR,
            evaluate=spy,
        )
    assert spy.calls == []


def test_launch_runs_once_on_the_approved_clean_tree_and_records_its_identity(
    tmp_path: Path,
) -> None:
    repo, freeze = _hosted(tmp_path)
    spy = _Spy()
    assert _launch(repo, freeze, spy).verdict == "NOT_RUN_SHORT"
    receipt = json.loads((tmp_path / "results" / "result.json").read_text())
    assert receipt["state"] == "complete"
    identity = receipt["identity"]
    assert identity["freeze_commit"] == freeze
    assert identity["tree"] == _git(repo, "rev-parse", f"{freeze}^{{tree}}")
    assert identity["pins_blob"] == _git(repo, "rev-parse", f"{freeze}:{once.PINS}")
    assert identity["building_commit"] == _git(repo, "rev-parse", f"{freeze}~1")
    with pytest.raises(FileExistsError):
        _launch(repo, freeze, spy)
    assert len(spy.calls) == 1


def test_launch_given_an_environment_out_of_sync_with_the_lock_refuses(tmp_path: Path) -> None:
    repo, freeze = _hosted(tmp_path)
    seen: list[Path] = []

    def stale(project: Path) -> None:
        seen.append(project)
        raise ValueError("environment differs from uv.lock")

    spy = _Spy()
    with pytest.raises(ValueError, match=r"uv\.lock"):
        _launch(repo, freeze, spy, environment=stale)
    assert seen == [repo / "backend"]
    assert spy.calls == []
    assert not (tmp_path / "results").exists()


def test_verify_environment_given_no_locked_project_raises(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match=r"uv\.lock"):
        once.verify_environment(tmp_path)


@pytest.mark.parametrize("mutation", ["replace", "overwrite"])
def test_run_once_parses_verified_bytes_despite_later_staging_mutation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mutation: str
) -> None:
    """Dot's custody case: parser input must survive either change to the staging archive."""
    pins = _repo(tmp_path)
    path = tmp_path / "fsds" / "2011q1.zip"
    original = path.read_bytes()
    changed_store = tmp_path / "changed"
    _store(changed_store, "")  # Without SIC this invented input fails assembly.
    changed = changed_store / "fsds" / "2011q1.zip"
    read_fsds = once._read_fsds

    def mutate_then_read(
        snapshots: Sequence[once._FsdsSnapshot],
    ) -> tuple[list[once.AnnualFiling], list[once.SicRecord]]:
        if mutation == "replace":
            changed.replace(path)
        else:
            path.write_bytes(changed.read_bytes())
        return read_fsds(snapshots)

    monkeypatch.setattr(once, "_read_fsds", mutate_then_read)
    spy = _Spy()
    result = _run(tmp_path, pins, spy)
    assert result.verdict == "NOT_RUN_SHORT"
    assert len(spy.calls) == 1
    assert len(spy.calls[0].members_by_formation[pd.Timestamp("2012-06-29")]) == 50
    assert path.read_bytes() != original
    receipt = json.loads((tmp_path / "result.json").read_text())
    assert receipt["fsds_snapshots"] == [
        {"quarter": "2011q1", "sha256": hashlib.sha256(original).hexdigest()}
    ]


def test_run_once_given_a_wrong_snapshot_never_claims_or_parses(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pins = _repo(tmp_path)
    _store(tmp_path, "")

    def forbidden(_: object) -> object:
        pytest.fail("mismatched snapshot reached parser")

    monkeypatch.setattr(once, "_read_fsds", forbidden)
    spy = _Spy()
    with pytest.raises(ValueError, match="2011q1"):
        _run(tmp_path, pins, spy)
    assert not (tmp_path / "result.json").exists()
    assert spy.calls == []


@pytest.mark.parametrize("outcome", ["success", "mismatch", "copy_error", "claimed", "interrupted"])
def test_run_once_closes_private_snapshots_on_every_exit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outcome: str
) -> None:
    pins = _repo(tmp_path)
    opened: list[BinaryIO] = []
    create = once.tempfile.TemporaryFile

    def tracked(mode: str) -> BinaryIO:
        handle = create(mode=mode)
        opened.append(handle)
        return handle

    monkeypatch.setattr(once.tempfile, "TemporaryFile", tracked)
    if outcome == "mismatch":
        # Fail on a later quarter, after one snapshot is already verified.
        manifest_path = tmp_path / once.FSDS_MANIFEST
        manifest = json.loads(manifest_path.read_text())
        (tmp_path / "fsds" / "2011q2.zip").write_bytes(
            (tmp_path / "fsds" / "2011q1.zip").read_bytes()
        )
        manifest["quarters"]["2011q2"] = {"sha256": "0" * 64}
        manifest_path.write_text(json.dumps(manifest))
        pins[once.FSDS_MANIFEST] = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    elif outcome == "claimed":
        (tmp_path / "result.json").write_text('{"state":"claimed"}')
    elif outcome == "interrupted":

        def broken(_: object) -> object:
            raise RuntimeError("synthetic parser failure")

        monkeypatch.setattr(once, "_read_fsds", broken)
    elif outcome == "copy_error":

        def full(source: BinaryIO, target: BinaryIO, *, length: int) -> None:
            raise OSError("synthetic disk full")

        monkeypatch.setattr(once.shutil, "copyfileobj", full)

    spy = _Spy()
    if outcome == "success":
        assert _run(tmp_path, pins, spy).verdict == "NOT_RUN_SHORT"
    else:
        expected = {
            "mismatch": ValueError,
            "copy_error": OSError,
            "claimed": FileExistsError,
            "interrupted": RuntimeError,
        }
        with pytest.raises(expected[outcome]):
            _run(tmp_path, pins, spy)
        assert spy.calls == []
    assert opened
    assert all(handle.closed for handle in opened)
    if outcome in {"mismatch", "copy_error"}:
        assert not (tmp_path / "result.json").exists()
    elif outcome == "interrupted":
        receipt = json.loads((tmp_path / "result.json").read_text())
        assert receipt["state"] == "interrupted"
        assert len(receipt["fsds_snapshots"]) == 1
