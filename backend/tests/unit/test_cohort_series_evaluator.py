"""ADR-450 §2: environment refusals, the on-time seal proof and the custody inventory."""

import gzip
import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import Any

import pytest

from app.research.cross_sectional import cohort_series_evaluator as ev

PROTOCOL_TEXT = b"# ADR-448 protocol\n"
LABELS = ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-21"]


def _git(root: Path, *args: str, when: str = "2026-12-08T08:00:00Z") -> str:
    env = {**os.environ, "GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}
    return subprocess.run(
        ["git", *args], cwd=root, env=env, check=True, capture_output=True, text=True
    ).stdout.strip()


def _commit(root: Path, files: dict[str, bytes], when: str, message: str = "c") -> str:
    for rel, data in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        _git(root, "add", "--", rel)
    _git(root, "commit", "-q", "-m", message, when=when)
    return _git(root, "rev-parse", "HEAD")


def _publish(root: Path) -> str:
    head = _git(root, "rev-parse", "HEAD")
    _git(root, "update-ref", "refs/remotes/origin/master", head)
    return head


def _cohort(index: int = 1) -> dict[str, Any]:
    return {
        "series_index": index,
        "protocol_sha256": hashlib.sha256(PROTOCOL_TEXT).hexdigest(),
        "geometry": {
            "deadline_utc": "2026-12-14T14:30:00Z",
            "evaluation_day_utc": "2026-12-22",
            "labels": LABELS,
        },
        "selection": {"eligible": ["AAA", "BBB"], "selected": ["AAA"]},
    }


def _artifact(cohort: dict[str, Any]) -> bytes:
    return gzip.compress(json.dumps(cohort, sort_keys=True).encode(), mtime=0)


@pytest.fixture
def repo(tmp_path: Path) -> ev.GitRepo:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-q", "-b", "master")
    _git(root, "config", "user.email", "t@example.invalid")
    _git(root, "config", "user.name", "t")
    _commit(
        root,
        {ev.PROTOCOL: PROTOCOL_TEXT, ev.CUSTODY_MODULE: b"# custody v1\n"},
        "2026-12-08T07:00:00Z",
    )
    return ev.GitRepo(root)


def _seal(repo: ev.GitRepo, cohort: dict[str, Any] | None = None) -> str:
    sealed = _commit(
        repo.root,
        {f"{ev.EVIDENCE}/cohort-1.json.gz": _artifact(cohort or _cohort())},
        "2026-12-08T08:15:00Z",
    )
    _publish(repo.root)
    return sealed


def _run(
    head: str, created: str, conclusion: str = "success", event: str = "push"
) -> dict[str, Any]:
    return {
        "databaseId": 1,
        "headSha": head,
        "createdAt": created,
        "conclusion": conclusion,
        "event": event,
    }


def test_check_environment_given_no_origin_master_refuses(repo: ev.GitRepo) -> None:
    with pytest.raises(ev.EnvironmentRefusalError):
        ev.check_environment(repo)
    _publish(repo.root)
    ev.check_environment(repo)


def test_check_environment_given_shallow_clone_refuses(repo: ev.GitRepo, tmp_path: Path) -> None:
    _commit(repo.root, {"x.txt": b"x"}, "2026-12-08T07:30:00Z")
    shallow = tmp_path / "shallow"
    subprocess.run(
        ["git", "clone", "-q", "--depth", "1", f"file://{repo.root}", str(shallow)], check=True
    )
    with pytest.raises(ev.EnvironmentRefusalError, match="shallow"):
        ev.check_environment(ev.GitRepo(shallow))


def test_prove_seal_given_single_on_time_commit_with_green_ci_returns_record(
    repo: ev.GitRepo,
) -> None:
    sealed = _seal(repo)
    cohort, record = ev.prove_seal(repo, 1, [_run(sealed, "2026-12-08T08:20:00Z")])
    assert cohort["series_index"] == 1
    assert record["seal_commit"] == sealed
    assert record["ci_run"]["createdAt"] == "2026-12-08T08:20:00Z"


def test_prove_seal_accepts_ci_on_a_descendant_commit(repo: ev.GitRepo) -> None:
    _seal(repo)
    later = _commit(repo.root, {"y.txt": b"y"}, "2026-12-08T09:00:00Z")
    _publish(repo.root)
    ev.prove_seal(repo, 1, [_run(later, "2026-12-08T09:05:00Z")])


@pytest.mark.parametrize(
    ("run_kw", "reason"),
    [
        ({"created": "2026-12-14T15:00:00Z"}, "after the deadline"),
        ({"created": "2026-12-08T08:20:00Z", "conclusion": "failure"}, "red CI"),
        ({"created": "2026-12-08T08:20:00Z", "event": "workflow_dispatch"}, "not a push"),
    ],
)
def test_prove_seal_without_server_side_proof_is_a_defect(
    repo: ev.GitRepo, run_kw: dict[str, str], reason: str
) -> None:
    sealed = _seal(repo)
    with pytest.raises(ev.SealDefectError, match="CI"):
        ev.prove_seal(repo, 1, [_run(sealed, **run_kw)])


def test_prove_seal_given_artifact_touched_twice_is_a_defect(repo: ev.GitRepo) -> None:
    _seal(repo)
    changed = _cohort()
    changed["selection"]["selected"] = ["BBB"]
    head = _commit(
        repo.root, {f"{ev.EVIDENCE}/cohort-1.json.gz": _artifact(changed)}, "2026-12-08T09:00:00Z"
    )
    _publish(repo.root)
    with pytest.raises(ev.SealDefectError, match="exactly one"):
        ev.prove_seal(repo, 1, [_run(head, "2026-12-08T09:05:00Z")])


def test_prove_seal_given_head_bytes_differ_is_a_defect(repo: ev.GitRepo) -> None:
    sealed = _seal(repo)
    (repo.root / ev.EVIDENCE / "cohort-1.json.gz").write_bytes(b"working tree only")
    ev.prove_seal(repo, 1, [_run(sealed, "2026-12-08T08:20:00Z")])  # HEAD, not the working tree
    _commit(repo.root, {f"{ev.EVIDENCE}/cohort-1.json.gz": b"local commit"}, "2026-12-08T09:00:00Z")
    with pytest.raises(ev.SealDefectError, match="HEAD bytes"):
        ev.prove_seal(repo, 1, [_run(sealed, "2026-12-08T08:20:00Z")])


def test_prove_seal_checks_protocol_at_seal_commit_not_head(repo: ev.GitRepo) -> None:
    sealed = _seal(repo)
    _commit(repo.root, {ev.PROTOCOL: PROTOCOL_TEXT + b"editorial\n"}, "2026-12-09T00:00:00Z")
    _publish(repo.root)
    ev.prove_seal(repo, 1, [_run(sealed, "2026-12-08T08:20:00Z")])


def test_prove_seal_given_wrong_protocol_hash_is_a_defect(repo: ev.GitRepo) -> None:
    bad = _cohort()
    bad["protocol_sha256"] = "0" * 64
    sealed = _seal(repo, bad)
    with pytest.raises(ev.SealDefectError, match="protocol"):
        ev.prove_seal(repo, 1, [_run(sealed, "2026-12-08T08:20:00Z")])


def test_prove_seal_given_wrong_series_index_is_a_defect(repo: ev.GitRepo) -> None:
    sealed = _seal(repo, _cohort(index=2))
    with pytest.raises(ev.SealDefectError, match="series_index"):
        ev.prove_seal(repo, 1, [_run(sealed, "2026-12-08T08:20:00Z")])


def test_holding_weeks_cover_days_after_entry_through_exit() -> None:
    assert ev.holding_weeks(_cohort()) == {"2026-W51", "2026-W52"}


def _receipt(repo: ev.GitRepo, file_week: str, data: bytes, **over: Any) -> dict[str, Any]:
    blob = _git(repo.root, "rev-parse", f"HEAD:{ev.CUSTODY_MODULE}")
    receipt = {
        "schema": "adr449-custody-receipt-v1",
        "cohort_index": 1,
        "week": file_week,
        "fetched_at_utc": "2026-12-16T22:00:00Z",
        "bounds": {"start": "2026-12-14", "end_exclusive": "2026-12-16"},
        "module_blob": blob,
        "yfinance_version": "1.8.0",
        "sha256": hashlib.sha256(data).hexdigest(),
        "requested": 2,
        "failed": 0,
    }
    receipt.update(over)
    return receipt


def _put_receipt(repo: ev.GitRepo, week: str, receipt: dict[str, Any], when: str) -> str:
    rel = f"{ev.EVIDENCE}/custody/cohort-1/{week}.json"
    head = _commit(repo.root, {rel: json.dumps(receipt).encode()}, when)
    _publish(repo.root)
    return head


def _store(tmp_path: Path, week: str, data: bytes) -> Path:
    store = tmp_path / "store"
    (store / "cohort-1").mkdir(parents=True, exist_ok=True)
    (store / "cohort-1" / f"{week}.json.gz").write_bytes(data)
    (store / "cohort-1" / f"week-{week}.lock").write_bytes(b"")
    return store


def test_custody_inventory_given_on_time_receipt_and_matching_store_is_usable(
    repo: ev.GitRepo, tmp_path: Path
) -> None:
    _seal(repo)
    data = b"payload-51"
    head = _put_receipt(repo, "2026-W51", _receipt(repo, "2026-W51", data), "2026-12-16T22:30:00Z")
    inventory = ev.custody_inventory(
        repo, _cohort(), [_run(head, "2026-12-16T22:31:00Z")], _store(tmp_path, "2026-W51", data)
    )
    assert inventory.counts["usable"] == 1
    assert inventory.usable[0]["week"] == "2026-W51"
    assert inventory.usable[0]["sha256"] == hashlib.sha256(data).hexdigest()


def test_custody_inventory_given_ci_after_window_open_is_late(
    repo: ev.GitRepo, tmp_path: Path
) -> None:
    _seal(repo)
    data = b"p"
    head = _put_receipt(repo, "2026-W51", _receipt(repo, "2026-W51", data), "2026-12-16T22:30:00Z")
    inventory = ev.custody_inventory(
        repo, _cohort(), [_run(head, "2026-12-22T00:10:00Z")], _store(tmp_path, "2026-W51", data)
    )
    assert inventory.counts == {**dict.fromkeys(inventory.counts, 0), "late": 1}


def test_custody_inventory_classifies_corrupt_missing_unreceipted_and_aborted(
    repo: ev.GitRepo, tmp_path: Path
) -> None:
    _seal(repo)
    store = _store(tmp_path, "2026-W51", b"real")  # receipt hash will not match -> corrupt
    _put_receipt(repo, "2026-W51", _receipt(repo, "2026-W51", b"other"), "2026-12-16T22:30:00Z")
    head = _put_receipt(
        repo, "2026-W52", _receipt(repo, "2026-W52", b"gone"), "2026-12-21T22:30:00Z"
    )
    (store / "cohort-1" / "2026-W50.json.gz").write_bytes(b"stray")
    (store / "cohort-1" / "week-2026-W49.lock").write_bytes(b"")
    inventory = ev.custody_inventory(repo, _cohort(), [_run(head, "2026-12-21T22:40:00Z")], store)
    assert inventory.counts["corrupt"] == 1
    assert inventory.counts["missing"] == 1
    assert inventory.counts["unreceipted"] == 1
    assert inventory.counts["aborted"] == 1
    assert inventory.usable == []


@pytest.mark.parametrize(
    "over",
    [{"cohort_index": 2}, {"module_blob": "f" * 40}, {"week": "2026-W52"}, {"extra": 1}],
)
def test_custody_inventory_given_bad_receipt_fields_is_corrupt(
    repo: ev.GitRepo, tmp_path: Path, over: dict[str, Any]
) -> None:
    _seal(repo)
    data = b"p"
    head = _put_receipt(
        repo, "2026-W51", _receipt(repo, "2026-W51", data, **over), "2026-12-16T22:30:00Z"
    )
    inventory = ev.custody_inventory(
        repo, _cohort(), [_run(head, "2026-12-16T22:31:00Z")], _store(tmp_path, "2026-W51", data)
    )
    assert inventory.counts["corrupt"] == 1


def test_custody_inventory_given_week_outside_holding_is_corrupt(
    repo: ev.GitRepo, tmp_path: Path
) -> None:
    _seal(repo)
    data = b"p"
    head = _put_receipt(repo, "2026-W50", _receipt(repo, "2026-W50", data), "2026-12-16T22:30:00Z")
    inventory = ev.custody_inventory(
        repo, _cohort(), [_run(head, "2026-12-16T22:31:00Z")], _store(tmp_path, "2026-W50", data)
    )
    assert inventory.counts["corrupt"] == 1


def test_custody_inventory_given_receipt_touched_twice_or_unparseable_is_corrupt(
    repo: ev.GitRepo, tmp_path: Path
) -> None:
    _seal(repo)
    data = b"p"
    _put_receipt(repo, "2026-W51", _receipt(repo, "2026-W51", data), "2026-12-16T22:30:00Z")
    _put_receipt(
        repo, "2026-W51", _receipt(repo, "2026-W51", data, failed=1), "2026-12-16T23:00:00Z"
    )
    head = _commit(
        repo.root,
        {f"{ev.EVIDENCE}/custody/cohort-1/2026-W52.json": b"{not json"},
        "2026-12-21T22:00:00Z",
    )
    _publish(repo.root)
    inventory = ev.custody_inventory(
        repo, _cohort(), [_run(head, "2026-12-21T22:05:00Z")], _store(tmp_path, "2026-W51", data)
    )
    assert inventory.counts["corrupt"] == 2


def test_custody_inventory_given_no_receipts_or_store_is_empty(
    repo: ev.GitRepo, tmp_path: Path
) -> None:
    _seal(repo)
    inventory = ev.custody_inventory(repo, _cohort(), [], tmp_path / "none")
    assert inventory.usable == []
    assert set(inventory.counts.values()) == {0}


def test_git_show_given_missing_path_is_an_environment_refusal(repo: ev.GitRepo) -> None:
    with pytest.raises(ev.EnvironmentRefusalError):
        repo.show("HEAD", "no/such/file")


def test_custody_inventory_ignores_non_receipt_files_in_the_receipt_dir(
    repo: ev.GitRepo, tmp_path: Path
) -> None:
    _seal(repo)
    _commit(
        repo.root,
        {f"{ev.EVIDENCE}/custody/cohort-1/README.md": b"skips log\n"},
        "2026-12-16T00:00:00Z",
    )
    _publish(repo.root)
    inventory = ev.custody_inventory(repo, _cohort(), [], tmp_path / "none")
    assert set(inventory.counts.values()) == {0}


def test_rules_in_force_hashes_protocol_docs_and_module_blobs(repo: ev.GitRepo) -> None:
    for rel in ev.RULE_DOCS + ev.RULE_MODULES:
        path = repo.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(rel.encode())
    rules = ev.rules_in_force(repo.root)
    assert set(rules["docs_sha256"]) == set(ev.RULE_DOCS)
    assert rules["docs_sha256"][ev.PROTOCOL] == hashlib.sha256(ev.PROTOCOL.encode()).hexdigest()
    blob = (
        subprocess.run(
            ["git", "hash-object", "--stdin"],
            input=ev.RULE_MODULES[0].encode(),
            capture_output=True,
            check=True,
        )
        .stdout.decode()
        .strip()
    )
    assert rules["module_blobs"][ev.RULE_MODULES[0]] == blob


def test_archive_copies_root_only_and_never_overwrites(tmp_path: Path) -> None:
    root = tmp_path / "root"
    root.mkdir()
    (root / "result.json").write_text("{}")
    dest = tmp_path / "repo" / "cohort-1-evaluation"
    ev.archive(root, dest)
    assert (dest / "result.json").read_text() == "{}"
    assert not (dest / "custody").exists()
    with pytest.raises(FileExistsError):
        ev.archive(root, dest)


def test_check_rule_paths_clean_refuses_dirty_rule_files_only(repo: ev.GitRepo) -> None:
    _publish(repo.root)
    (repo.root / "unrelated.txt").write_text("peer work in progress")
    ev.check_rule_paths_clean(repo)
    (repo.root / ev.PROTOCOL).write_bytes(PROTOCOL_TEXT + b"dirty\n")
    with pytest.raises(ev.EnvironmentRefusalError, match="uncommitted"):
        ev.check_rule_paths_clean(repo)


def test_find_runs_scans_forward_in_chunks_until_a_proof_or_the_limit(repo: ev.GitRepo) -> None:
    sealed = _seal(repo)
    spans: list[str] = []

    def list_runs(span: str) -> list[dict[str, Any]]:
        spans.append(span)
        return [_run(sealed, "2026-12-12T10:00:00Z")] if span.startswith("2026-12-12") else []

    deadline = ev._utc("2026-12-14T14:30:00Z")
    runs = ev.find_runs(repo, sealed, deadline, list_runs, need_success=True)
    assert spans == ["2026-12-08..2026-12-09", "2026-12-10..2026-12-11", "2026-12-12..2026-12-13"]
    assert ev.ci_proof(repo, sealed, runs, deadline, need_success=True) is not None
    spans.clear()
    assert (
        ev.find_runs(
            repo,
            sealed,
            ev._utc("2026-12-11T00:00:00Z"),
            lambda s: spans.append(s) or [],
            need_success=True,
        )
        == []
    )
    assert spans[-1].endswith("2026-12-11")


def test_cohort_digest_is_canonical() -> None:
    a = {"b": 1, "a": [1, 2]}
    assert ev.cohort_digest(a) == ev.cohort_digest({"a": [1, 2], "b": 1})
    assert ev.cohort_digest(a) != ev.cohort_digest({"a": [2, 1], "b": 1})


def test_archive_custody_refuses_inside_window_then_copies_only_used_verified_files(
    tmp_path: Path,
) -> None:
    cohort = _cohort()
    dest = tmp_path / "dest"
    dest.mkdir()
    store = tmp_path / "store"
    (store / "cohort-1").mkdir(parents=True)
    (store / "cohort-1" / "2026-W51.json.gz").write_bytes(b"used")
    (store / "cohort-1" / "2026-W52.json.gz").write_bytes(b"not used")
    used = [{"week": "2026-W51", "sha256": hashlib.sha256(b"used").hexdigest()}]
    (dest / "candidate.json").write_text(json.dumps({"custody_used": used}))
    inside = ev._utc("2026-12-22T12:00:00Z")
    with pytest.raises(ValueError, match="window"):
        ev.archive_custody(dest, cohort, store, inside)
    ev.archive_custody(dest, cohort, store, ev._utc("2026-12-23T00:00:00Z"))
    assert sorted(p.name for p in (dest / "custody").iterdir()) == ["2026-W51.json.gz"]


def test_archive_custody_given_payload_changed_since_evaluation_raises(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    dest.mkdir()
    store = tmp_path / "store"
    (store / "cohort-1").mkdir(parents=True)
    (store / "cohort-1" / "2026-W51.json.gz").write_bytes(b"changed")
    used = [{"week": "2026-W51", "sha256": hashlib.sha256(b"used").hexdigest()}]
    (dest / "candidate.json").write_text(json.dumps({"custody_used": used}))
    with pytest.raises(ValueError, match="no longer matches"):
        ev.archive_custody(dest, _cohort(), store, ev._utc("2026-12-23T00:00:00Z"))
