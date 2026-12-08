"""ADR445: durable economic candidate before the final completion decision."""

import json
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from tests.unit.test_second_cohort_evaluator import OPEN, REPO, _provider

from app.research.cross_sectional import second_cohort_evaluator as ev


def test_delayed_economic_write_cannot_commit_complete(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plan = ev.prepare(REPO)
    provider, _ = _provider(plan)
    moment = [OPEN]
    original = ev.write_json

    def delayed(path: Path, value: Any) -> str:
        result = original(path, value)
        # The old full result and new candidate are both economic writes.
        if path.name in {"result.json", "candidate.json"} and "accounts" in value:
            moment[0] = ev.WINDOW_END
        return result

    monkeypatch.setattr(ev, "write_json", delayed)
    root = tmp_path / "attempt"
    result = ev.evaluate_synthetic(
        plan, root, provider_factory=lambda: provider, clock=lambda: moment[0]
    )
    assert result["status"] == "INCOMPLETE"
    assert "accounts" not in result and "screen_passed" not in result


def _stage(root: Path) -> dict[str, Any]:
    """Construct ONLY publication-stage metadata; not financial conformance evidence."""
    root.mkdir()
    start_hash = ev.write_json(
        root / "START.json",
        {
            "protocol": "ADR-442/444",
            "synthetic": True,
            "cohort_sha256": ev.COHORT_SHA,
            "identity": {"test": "publication-stage-only"},
        },
    )
    return {
        "protocol": "ADR-442/444",
        "synthetic": True,
        "cohort_sha256": ev.COHORT_SHA,
        "start_sha256": start_hash,
        "source_hashes": {},
        "authority": "UNCOMMITTED_ECONOMIC_CANDIDATE",
        "accounts": {"test": "already-computed-before-publication"},
    }


def test_metadata_observation_may_be_late_without_new_finance(tmp_path: Path) -> None:
    root = tmp_path / "metadata"
    candidate = _stage(root)
    ticks = iter([OPEN, ev.WINDOW_END])
    result = ev._publish_candidate(root, candidate, clock=lambda: next(ticks))
    assert result["status"] == "COMPLETE"
    assert result["decision_at"] == OPEN.isoformat()
    assert result["metadata_write_observed_at"] == ev.WINDOW_END.isoformat()
    assert "accounts" not in result
    assert ev.read_result(root) == result
    assert ev.completed_candidate(root) == candidate


def test_delayed_metadata_write_preserves_timely_decision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "late-metadata"
    candidate = _stage(root)
    moment = [OPEN]
    original = ev.write_json

    def write(path: Path, value: Any) -> str:
        if path.name == "result.json":
            assert "accounts" not in value
            moment[0] = ev.WINDOW_END
        return original(path, value)

    monkeypatch.setattr(ev, "write_json", write)
    result = ev._publish_candidate(root, candidate, clock=lambda: moment[0])
    assert result["status"] == "COMPLETE" and moment[0] == ev.WINDOW_END
    assert "not its fsync" in result["metadata_observation_basis"]
    assert ev.completed_candidate(root) == candidate


def test_clock_error_after_decision_does_not_fabricate_observation(tmp_path: Path) -> None:
    root = tmp_path / "bad-clock"
    candidate = _stage(root)

    def clock() -> datetime:
        if not hasattr(clock, "called"):
            clock.called = True  # type: ignore[attr-defined]
            return OPEN
        raise RuntimeError("clock stopped")

    with pytest.raises(RuntimeError, match="clock stopped"):
        ev._publish_candidate(root, candidate, clock=clock)
    assert (root / "candidate.json").exists() and not (root / "result.json").exists()


@pytest.mark.parametrize("moment", [ev.WINDOW_END, OPEN.replace(tzinfo=None)])
def test_late_or_naive_final_sample_keeps_candidate_uncommitted(
    tmp_path: Path, moment: datetime
) -> None:
    root = tmp_path / "uncommitted"
    candidate = _stage(root)
    result = ev._publish_candidate(root, candidate, clock=lambda: moment)
    assert result["status"] == "INCOMPLETE" and "accounts" not in result
    assert json.loads((root / "candidate.json").read_text()) == candidate
    assert ev.read_result(root) == result
    with pytest.raises(ValueError, match="no committed"):
        ev.completed_candidate(root)


@pytest.mark.parametrize("moment", [OPEN.replace(tzinfo=None)])
def test_naive_metadata_observation_propagates_without_commit(
    tmp_path: Path, moment: datetime
) -> None:
    root = tmp_path / "naive-observation"
    candidate = _stage(root)
    ticks = iter([OPEN, moment])
    with pytest.raises(ValueError, match="metadata"):
        ev._publish_candidate(root, candidate, clock=lambda: next(ticks))
    assert not (root / "result.json").exists()


@pytest.mark.parametrize(
    "target", ["candidate-file", "candidate-directory", "commit-file", "commit-directory"]
)
def test_file_or_directory_fsync_failure_never_returns_complete(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, target: str
) -> None:
    root = tmp_path / "fsync"
    candidate = _stage(root)
    original = ev.os.fsync
    calls = [0]
    position = {
        "candidate-file": 1,
        "candidate-directory": 2,
        "commit-file": 3,
        "commit-directory": 4,
    }[target]

    def fsync(fd: int) -> None:
        calls[0] += 1
        if calls[0] == position:
            raise OSError(f"{target} failed")
        original(fd)

    monkeypatch.setattr(ev.os, "fsync", fsync)
    with pytest.raises(OSError, match=target):
        ev._publish_candidate(root, candidate, clock=lambda: OPEN)
    assert not (root / "result.json").exists()
    with pytest.raises(ValueError, match="missing or corrupt"):
        ev.completed_candidate(root)


def test_known_failed_commit_with_failed_cleanup_is_forensic_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "failed-cleanup"
    candidate = _stage(root)
    original_sync = ev.os.fsync
    calls = [0]

    def fsync(fd: int) -> None:
        calls[0] += 1
        if calls[0] == 3:
            raise OSError("commit fsync failed")
        original_sync(fd)

    original_unlink = Path.unlink

    def unlink(path: Path, *args: Any, **kwargs: Any) -> None:
        if path == root / "result.json":
            raise OSError("cannot invalidate receipt")
        original_unlink(path, *args, **kwargs)

    monkeypatch.setattr(ev.os, "fsync", fsync)
    monkeypatch.setattr(Path, "unlink", unlink)
    with pytest.raises(OSError, match="commit fsync failed") as caught:
        ev._publish_candidate(root, candidate, clock=lambda: OPEN)
    assert any("Receipt invalidation failed" in x for x in caught.value.__notes__)
    # A structural reader cannot prove past fsync success. The observed writer
    # error above authoritatively leaves this attempt INCOMPLETE, not successful.
    assert (root / "result.json").exists()
    assert ev.completed_candidate(root) == candidate


def test_existing_receipt_is_not_unlinked_on_exclusive_write_refusal(tmp_path: Path) -> None:
    root = tmp_path / "occupied"
    candidate = _stage(root)
    (root / "result.json").write_text("existing-owner")
    with pytest.raises(FileExistsError):
        ev._publish_candidate(root, candidate, clock=lambda: OPEN)
    assert (root / "result.json").read_text() == "existing-owner"


@pytest.mark.parametrize(
    "mutation",
    [
        "receipt-list",
        "status-list",
        "receipt-protocol",
        "receipt-cohort",
        "receipt-synthetic",
        "receipt-start",
        "receipt-economic",
        "decision-outside",
        "decision-naive",
        "metadata-naive",
        "candidate-hash",
        "candidate-authority",
        "candidate-identity",
        "missing-candidate",
        "corrupt-candidate",
        "missing-receipt",
    ],
)
def test_structural_reader_refuses_corrupt_or_unbound_completion(
    tmp_path: Path, mutation: str
) -> None:
    root = tmp_path / "reader"
    candidate = _stage(root)
    ev._publish_candidate(root, candidate, clock=lambda: OPEN)
    receipt_path = root / "result.json"
    candidate_path = root / "candidate.json"
    receipt = json.loads(receipt_path.read_text())
    if mutation == "receipt-list":
        receipt_path.write_text("[]")
    elif mutation == "missing-receipt":
        receipt_path.unlink()
    elif mutation == "missing-candidate":
        candidate_path.unlink()
    elif mutation == "corrupt-candidate":
        candidate_path.write_text("[")
    elif mutation == "candidate-hash":
        candidate_path.write_text(candidate_path.read_text() + " ")
    else:
        if mutation == "status-list":
            receipt["status"] = []
        elif mutation == "receipt-protocol":
            receipt["protocol"] = "changed"
        elif mutation == "receipt-cohort":
            receipt["cohort_sha256"] = "0" * 64
        elif mutation == "receipt-synthetic":
            receipt["synthetic"] = False
        elif mutation == "receipt-start":
            receipt["start_sha256"] = "0" * 64
        elif mutation == "receipt-economic":
            receipt["accounts"] = {}
        elif mutation == "decision-outside":
            receipt["decision_at"] = ev.WINDOW_END.isoformat()
        elif mutation == "decision-naive":
            receipt["decision_at"] = OPEN.replace(tzinfo=None).isoformat()
        elif mutation == "metadata-naive":
            receipt["metadata_write_observed_at"] = OPEN.replace(tzinfo=None).isoformat()
        else:
            candidate["authority" if mutation == "candidate-authority" else "protocol"] = "changed"
            raw = json.dumps(candidate).encode()
            candidate_path.write_bytes(raw)
            receipt["candidate_sha256"] = ev.sha(raw)
        receipt_path.write_text(json.dumps(receipt))
    with pytest.raises(ValueError):
        ev.completed_candidate(root)


@pytest.mark.parametrize("status", ["INCOMPLETE", "UNEVALUABLE"])
def test_noncomplete_receipt_cannot_expose_unlisted_economic_fields(
    tmp_path: Path, status: str
) -> None:
    root = tmp_path / "failure-reader"
    candidate = _stage(root)
    receipt = ev._publish_candidate(root, candidate, clock=lambda: OPEN)
    receipt["status"] = status
    receipt["exact_net_returns"] = {"top_quintile": "1/2"}
    (root / "result.json").write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match="metadata"):
        ev.read_result(root)


@given(offset=st.integers(min_value=-10, max_value=10))
@settings(max_examples=20, deadline=None)
def test_durable_candidate_decision_upper_endpoint_property(offset: int) -> None:
    moment = ev.WINDOW_END + timedelta(microseconds=offset)
    with TemporaryDirectory(prefix="qf-445-temporal-") as directory:
        root = Path(directory) / "publication"
        candidate = _stage(root)
        status = ev._publish_candidate(root, candidate, clock=lambda: moment)
        assert (status["status"] == "COMPLETE") == (offset < 0)
        if offset < 0:
            assert ev.completed_candidate(root) == candidate
        else:
            with pytest.raises(ValueError, match="no committed"):
                ev.completed_candidate(root)
