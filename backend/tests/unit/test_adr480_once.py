"""ADR-480's run-once wrapper (§2.10), on a synthetic repository only."""

import gzip
import hashlib
import json
import zipfile
from itertools import pairwise
from pathlib import Path

import pandas as pd
import pytest

from app.research.cross_sectional import adr480_once as once
from app.research.cross_sectional.adr454_calendar import SessionCalendar
from app.research.cross_sectional.adr480_runner import Adr480Inputs, Adr480Result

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


class _Spy:
    def __init__(self) -> None:
        self.calls: list[Adr480Inputs] = []

    def __call__(self, inputs: Adr480Inputs) -> Adr480Result:
        self.calls.append(inputs)
        return Adr480Result(verdict="NOT_RUN_SHORT", reason="synthetic", n_months=24)


def _run(root: Path, pins: dict[str, str], spy: _Spy) -> Adr480Result:
    return once.run_once(
        root,
        pins,
        root / "result.json",
        calendar=CALENDAR,
        fsds_store=root / "fsds",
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


def _freeze(root: Path, pins: dict[str, str], adr_sha: str | None = None) -> None:
    adr = root / once.ADR
    _write(adr, b"synthetic ADR-480")
    sha = adr_sha or hashlib.sha256(adr.read_bytes()).hexdigest()
    _write(root / once.PINS, json.dumps({"adr480_sha256": sha, "pins": pins}).encode())


def _launch(root: Path, spy: _Spy) -> Adr480Result:
    return once.launch(
        root, root / "fsds", root / "results", calendar=lambda _: CALENDAR, evaluate=spy
    )


def test_launch_refuses_before_the_freeze(tmp_path: Path) -> None:
    _repo(tmp_path)
    spy = _Spy()
    with pytest.raises(ValueError, match="not frozen"):
        _launch(tmp_path, spy)
    assert spy.calls == []
    assert not (tmp_path / "results").exists()


def test_launch_refuses_when_the_adr_differs_from_its_frozen_hash(tmp_path: Path) -> None:
    _freeze(tmp_path, _repo(tmp_path), adr_sha="0" * 64)
    with pytest.raises(ValueError, match="ADR-480"):
        _launch(tmp_path, _Spy())


def test_launch_runs_once_on_the_frozen_pins(tmp_path: Path) -> None:
    _freeze(tmp_path, _repo(tmp_path))
    spy = _Spy()
    assert _launch(tmp_path, spy).verdict == "NOT_RUN_SHORT"
    receipt = json.loads((tmp_path / "results" / "result.json").read_text())
    assert receipt["state"] == "complete"
    with pytest.raises(FileExistsError):
        _launch(tmp_path, spy)
    assert len(spy.calls) == 1
