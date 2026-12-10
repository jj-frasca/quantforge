"""Actual admission prerequisite checks, with local constructed receipts only."""

import gzip
import importlib
from datetime import UTC, datetime

import pytest


def api():
    return importlib.import_module("app.research.cross_sectional.historical_preflight")


def test_admission_refuses_outside_original_window_before_any_root(tmp_path, monkeypatch):
    module = api()
    root = tmp_path / "never-created"
    monkeypatch.setattr(module, "ACTUAL_ROOT", root)
    reading = module.ClockReading(datetime(2026, 12, 12, tzinfo=UTC), 100.0, "test-boot")
    with pytest.raises(ValueError, match="admission window"):
        module.admit_actual(tmp_path, read=lambda: reading, sleep=lambda _: None)
    assert not root.exists()


@pytest.fixture
def prerequisites(tmp_path, monkeypatch):
    import json

    module = api()
    root = tmp_path / "actual-root"
    monkeypatch.setattr(module, "ACTUAL_ROOT", root)
    directory = tmp_path / module.APPROVAL_DIRECTORY
    directory.mkdir(parents=True)
    core = {
        "protocol": "ADR-452",
        "synthetic": False,
        "git_revision": "a" * 40,
        "git_committed_at": "2026-12-08T00:00:00+00:00",
        "implementer_ids": ["implementer"],
        "file_sha256": {"backend/app/frozen.py": "b" * 64},
        "environment": {"fixture": 1},
    }
    monkeypatch.setattr(module, "build_manifest", lambda repo: core)
    raw = module.encode_json(core)
    (directory / "manifest.json").write_bytes(raw)
    manifest_sha = module.digest(raw)
    interval = {"started_at": "2026-12-09T01:00:00+00:00", "ended_at": "2026-12-09T02:00:00+00:00"}
    for name, command in (
        ("conformance", "ADR452 complete constructed conformance"),
        ("full-gate", "make check-all"),
    ):
        log = f"CONSTRUCTED {name}: closed0  \nexact trailing tab\t".encode()
        (directory / f"{name}.log.gz").write_bytes(gzip.compress(log, mtime=0))
        receipt = {
            "manifest_sha256": manifest_sha,
            "closed": True,
            "exit_code": 0,
            "command": command,
            "log_sha256": module.digest(log),
            **interval,
        }
        (directory / f"{name}.json").write_bytes(module.encode_json(receipt))
    conformance_sha = module.digest((directory / "conformance.json").read_bytes())
    for role in ("research", "data"):
        review = {
            "role": role,
            "decision": "APPROVE",
            "reviewer_id": f"independent-{role}",
            "nonimplementing": True,
            "manifest_sha256": manifest_sha,
            "conformance_sha256": conformance_sha,
            "reference": "CONSTRUCTED local review",
            **interval,
        }
        (directory / f"final-review-{role}.json").write_bytes(module.encode_json(review))
    reading = module.ClockReading(datetime(2026, 12, 10, 4, tzinfo=UTC), 100.0, "test-boot")

    def change(name, **values):
        path = directory / name
        parsed = json.loads(path.read_bytes())
        parsed.update(values)
        path.write_bytes(module.encode_json(parsed))

    return module, tmp_path, root, directory, core, reading, change


@pytest.mark.parametrize(
    "case",
    [
        "missing_review",
        "missing_gate",
        "open_gate",
        "red_gate",
        "boolean_exit",
        "wrong_manifest",
        "wrong_conformance",
        "implementer_review",
        "same_reviewer",
        "changed_application",
        "changed_log",
        "future_review",
        "root_present",
    ],
)
def test_every_prerequisite_refuses_before_root_or_client(prerequisites, monkeypatch, case):
    module, repo, root, directory, core, reading, change = prerequisites
    if case == "missing_review":
        (directory / "final-review-data.json").unlink()
    elif case == "missing_gate":
        (directory / "full-gate.json").unlink()
    elif case == "open_gate":
        change("full-gate.json", closed=False)
    elif case == "red_gate":
        change("full-gate.json", exit_code=1)
    elif case == "boolean_exit":
        change("full-gate.json", exit_code=False)
    elif case == "wrong_manifest":
        change("final-review-data.json", manifest_sha256="0" * 64)
    elif case == "wrong_conformance":
        change("final-review-data.json", conformance_sha256="0" * 64)
    elif case == "implementer_review":
        change("final-review-data.json", reviewer_id="implementer")
    elif case == "same_reviewer":
        change("final-review-data.json", reviewer_id="independent-research")
    elif case == "changed_application":
        core["file_sha256"]["backend/app/frozen.py"] = "c" * 64
    elif case == "changed_log":
        (directory / "full-gate.log.gz").write_bytes(gzip.compress(b"changed", mtime=0))
    elif case == "future_review":
        change("final-review-data.json", ended_at="2026-12-11T00:00:00+00:00")
    elif case == "root_present":
        root.mkdir()

    def forbidden():
        pytest.fail("a failed prerequisite cannot construct a source client")

    monkeypatch.setattr(module, "CaptureSession", forbidden)
    with pytest.raises((ValueError, FileNotFoundError)):
        module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    assert root.exists() is (case == "root_present")
    assert not (root / "START.json").exists()


def test_admission_pins_reviewed_core_plus_exact_prerequisite_files(prerequisites):
    import json

    module, repo, root, directory, core, reading, _ = prerequisites
    session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    start = json.loads((root / "START.json").read_bytes())
    assert start["clock"] == {
        "utc": reading.utc.isoformat(),
        "monotonic": 100.0,
        "boot_id": "test-boot",
    }
    assert start["manifest"]["git_revision"] == core["git_revision"]
    hashes = start["manifest"]["prerequisite_sha256"]
    assert hashes["manifest.json"] == module.digest((directory / "manifest.json").read_bytes())
    assert hashes["final-review-data.json"] == module.digest(
        (directory / "final-review-data.json").read_bytes()
    )
    for name in ("conformance", "full-gate"):
        container = (directory / f"{name}.log.gz").read_bytes()
        assert hashes[f"{name}.log.gz"] == module.digest(container)
        receipt = json.loads((directory / f"{name}.json").read_bytes())
        assert receipt["log_sha256"] == module.digest(gzip.decompress(container))
        assert hashes[f"{name}.log.gz"] != receipt["log_sha256"]
        assert not (directory / f"{name}.log").exists()
    assert session.limits.started == reading
    assert (root / "stage1.started.json").is_file()
    with pytest.raises(ValueError, match="already present"):
        module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)


def test_window_is_rechecked_after_prerequisite_work(prerequisites):
    module, repo, root, _, _, reading, _ = prerequisites
    readings = iter(
        (reading, module.ClockReading(datetime(2026, 12, 12, tzinfo=UTC), 101.0, "test-boot"))
    )
    with pytest.raises(ValueError, match="admission window"):
        module.admit_actual(repo, read=lambda: next(readings), sleep=lambda _: None)
    assert not root.exists()


@pytest.mark.parametrize("case", ["tracked_change", "unlisted_new", "registered_new"])
def test_only_explicit_registered_new_code_can_differ_from_head(tmp_path, monkeypatch, case):
    module = api()
    known = module.REGISTERED_NEW_PATHS[0]

    def git(repo, *args):
        if args[0] == "ls-tree":
            return b"backend/app/existing.py\n"
        if args[0] == "diff":
            return b"backend/app/existing.py\n" if case == "tracked_change" else b""
        return (known + "\n").encode() if case == "registered_new" else b"backend/app/surprise.py\n"

    monkeypatch.setattr(module, "_git", git)
    if case == "registered_new":
        module._assert_application_clean(tmp_path)
    else:
        with pytest.raises(ValueError, match=r"tracked application|unlisted new"):
            module._assert_application_clean(tmp_path)


def test_cli_missing_prerequisites_constructs_no_client(prerequisites, monkeypatch, capsys):
    module, repo, root, directory, _, _, _ = prerequisites
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    (directory / "final-review-data.json").unlink()
    monkeypatch.setattr(driver, "REPO", repo)
    # Bind actual default clock to a real in-window fixture without invoking any OS/source API.
    monkeypatch.setattr(
        module, "admit_actual", lambda repo: (_ for _ in ()).throw(ValueError("missing approval"))
    )
    monkeypatch.setattr(
        driver.capture, "sec_client", lambda: pytest.fail("no client before prerequisites")
    )
    assert driver.main(["admission"]) == 1
    assert '"status":"REFUSED"' in capsys.readouterr().out
    assert not root.exists()


@pytest.mark.parametrize("platform_name", ["linux", "darwin"])
def test_actual_clock_uses_stable_os_boot_identity(monkeypatch, platform_name):
    module = api()
    monkeypatch.setattr(module.sys, "platform", platform_name)
    if platform_name == "linux":
        monkeypatch.setattr(
            module.Path, "read_text", lambda _: "12345678-1234-1234-1234-123456789abc\n"
        )
    else:
        monkeypatch.setattr(
            module.subprocess,
            "check_output",
            lambda *args, **kwargs: "{ sec = 12345, usec = 99 } Wed Dec 9\n",
        )
    first = module.actual_clock()
    second = module.actual_clock()
    assert first.boot_id == second.boot_id
    assert first.monotonic <= second.monotonic
    assert first.utc.tzinfo is UTC


def test_continuation_cannot_regress_below_durable_seal_decision_clock(prerequisites):
    from datetime import timedelta

    module, repo, _, _, _, reading, _ = prerequisites
    session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    later = iter(
        (
            module.ClockReading(reading.utc + timedelta(seconds=1), 101.0, "test-boot"),
            module.ClockReading(reading.utc + timedelta(seconds=2), 102.0, "test-boot"),
        )
    )
    session.read = lambda: next(later)
    session.seal("ADMISSION_READY", {"constructed": True})
    regressed = module.ClockReading(reading.utc + timedelta(seconds=3), 101.5, "test-boot")
    with pytest.raises(ValueError, match="monotonic"):
        module.load_continuation(
            repo, acquisition=True, read=lambda: regressed, sleep=lambda _: None
        )


def test_manifest_pins_new_untracked_bytes_defaults_environment_and_head(tmp_path, monkeypatch):
    from types import SimpleNamespace

    module = api()
    names = (
        *module.REGISTERED_NEW_PATHS,
        "backend/pyproject.toml",
        "backend/uv.lock",
        "Makefile",
        module.PROTOCOL,
        "docs/evidence/ADR-453/prereview-research.md",
        "docs/evidence/ADR-453/prereview-data.md",
        "docs/evidence/ADR-453/preregistered-proposal.md",
        "docs/evidence/ADR-453/quarantine.md",
        "docs/evidence/ADR-453/quarantine-policy-reviews-research.md",
        "docs/evidence/ADR-453/quarantine-policy-reviews-data.md",
        "docs/evidence/ADR-453/reusable-pretarget-paths.json",
    )
    for name in names:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"CONSTRUCTED original source bytes")
    monkeypatch.setattr(module, "_assert_application_clean", lambda repo: None)

    def git(repo, *args):
        if args[0] == "ls-tree":
            return b""
        if args[0] == "rev-parse":
            return b"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n"
        return b"2026-12-08T00:00:00+00:00\n"

    monkeypatch.setattr(module, "_git", git)
    monkeypatch.setattr(
        module, "build_protection", lambda repo: {"sources": {}, "ciks": [1], "symbols": ["OLD"]}
    )
    versions = [SimpleNamespace(metadata={"Name": "constructed-package"}, version="1.0")]
    monkeypatch.setattr(module.importlib.metadata, "distributions", lambda: versions)
    first = module.build_manifest(tmp_path)
    assert first["git_revision"] == "a" * 40
    assert first["defaults"]["quality"]["stale_max_repeats"] == 5
    assert first["defaults"]["retry"]["attempts"] == 1
    assert first["defaults"]["funded_cost_per_side"] == "0.001"
    assert first["clock_policy"]["acquisition_seconds"] == 10800
    module.encode_json(
        first
    )  # Decimal/default/environment identity must be finite serializable JSON.
    changed_name = module.REGISTERED_NEW_PATHS[0]
    (tmp_path / changed_name).write_bytes(b"changed registered new implementation")
    second = module.build_manifest(tmp_path)
    assert second["file_sha256"][changed_name] != first["file_sha256"][changed_name]
    versions[0].version = "2.0"
    third = module.build_manifest(tmp_path)
    assert third["environment"]["dependencies"] != second["environment"]["dependencies"]


@pytest.mark.parametrize(
    "kind", ["new_boot", "expired", "changed_manifest", "stage2_marker", "partial_request"]
)
def test_original_continuation_never_resets_boot_deadline_sources_or_manifest(prerequisites, kind):
    from datetime import timedelta

    module, repo, root, _, core, reading, _ = prerequisites
    session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    session.seal("ADMISSION_READY", {"constructed": True})
    resumed = reading
    if kind == "new_boot":
        resumed = module.ClockReading(reading.utc, 101.0, "new-boot")
    elif kind == "expired":
        resumed = module.ClockReading(reading.utc + timedelta(hours=3), 10900.0, "test-boot")
    elif kind == "changed_manifest":
        core["environment"]["fixture"] = 2
    elif kind == "stage2_marker":
        (root / "stage2.started.json").write_bytes(b"{}")
    elif kind == "partial_request":
        (root / "sec").mkdir()
        (root / "sec/0000.started.json").write_bytes(b"{}")
    with pytest.raises(ValueError):
        module.load_continuation(repo, acquisition=True, read=lambda: resumed, sleep=lambda _: None)


def test_driver_seals_roster_and_reserves_stage2_before_client(prerequisites, monkeypatch):
    from contextlib import contextmanager

    module, repo, _, _, _, reading, _ = prerequisites
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    original = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    original.last_monotonic = 110.0
    resumed = module.CaptureSession(
        original.root, original.start, read=lambda: reading, sleep=lambda _: None
    )
    events = []
    monkeypatch.setattr(driver, "REPO", repo)
    monkeypatch.setattr(module, "load_continuation", lambda *args, **kwargs: original)
    monkeypatch.setattr(driver, "_cover_roster", lambda session: events.append("roster"))

    def reserve(*args, **kwargs):
        assert events == ["roster"]
        events.append("reserve")
        return resumed

    @contextmanager
    def client():
        assert resumed.last_monotonic == 110.0
        assert events == ["roster", "reserve", "deadline"]
        events.append("client")
        yield object()

    monkeypatch.setattr(driver.capture.CaptureSession, "continue_stage2", reserve)
    monkeypatch.setattr(resumed, "check", lambda **kwargs: events.append("deadline"))
    monkeypatch.setattr(driver.capture, "sec_client", client)
    monkeypatch.setattr(
        driver.capture, "capture_final_sources", lambda *args: events.append("capture")
    )
    monkeypatch.setattr(
        driver.capture, "prepare_blind_packet", lambda *args: events.append("blind")
    )
    assert driver.main(["stage2"]) == 0
    assert events == ["roster", "reserve", "deadline", "client", "capture", "blind"]


def test_driver_offline_claims_seal_precedes_once_evaluation_and_never_client(
    prerequisites, monkeypatch
):
    module, repo, root, _, _, reading, _ = prerequisites
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    for name in (
        "financial-claims.json",
        "financial-review-research.json",
        "financial-review-data.json",
    ):
        (root / name).write_bytes(b"[]" if name == "financial-claims.json" else b"{}")
    events = []
    monkeypatch.setattr(driver, "REPO", repo)
    monkeypatch.setattr(module, "load_continuation", lambda *args, **kwargs: session)
    monkeypatch.setattr(driver, "_calendar", lambda: ())
    monkeypatch.setattr(
        driver.capture,
        "sec_client",
        lambda: pytest.fail("offline evaluation cannot construct client"),
    )
    monkeypatch.setattr(
        driver.capture, "seal_financial_claims", lambda *args: events.append("claims")
    )
    monkeypatch.setattr(driver.capture, "evaluate_once", lambda *args: events.append("evaluate"))
    assert driver.main(["evaluate"]) == 0
    assert events == ["claims", "evaluate"]


@pytest.mark.parametrize(
    "kind,status", [("source", "UNEVALUABLE"), ("os", "INCOMPLETE"), ("method", "UNEVALUABLE")]
)
def test_driver_records_source_os_and_method_failures_without_retry(
    prerequisites, monkeypatch, capsys, kind, status
):
    import json
    from contextlib import contextmanager

    module, repo, root, _, _, reading, _ = prerequisites
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    monkeypatch.setattr(module, "admit_actual", lambda repo: session)
    monkeypatch.setattr(driver, "REPO", repo)
    calls = []

    @contextmanager
    def client():
        calls.append("client")
        yield object()

    def capture(*args):
        calls.append("capture")
        print("CONSTRUCTED private target identity")
        if kind == "source":
            raise driver.capture.SourceFailure("constructed unsupported source")
        if kind == "os":
            raise OSError("constructed interrupted storage")
        raise TypeError("constructed method defect")

    monkeypatch.setattr(driver.capture, "sec_client", client)
    monkeypatch.setattr(driver.capture, "capture_admission", capture)
    # Add only the source-free protection object needed before entering the fake capture.
    session.start["manifest"]["protection"] = {"ciks": [], "symbols": []}
    assert driver.main(["admission"]) == 1
    assert calls == ["client", "capture"]
    public_output = capsys.readouterr().out
    assert "constructed unsupported source" not in public_output
    assert "constructed interrupted storage" not in public_output
    assert "constructed method defect" not in public_output
    assert "CONSTRUCTED private target identity" not in public_output
    assert "CONSTRUCTED private target identity" in (root / "execution.private.log").read_text()
    assert json.loads((root / "TERMINAL.json").read_bytes())["status"] == status
    assert (root / "INVALID_METHOD.json").exists() is (kind == "method")


def test_driver_vendor_has_exact_single_controlled_history_invocation(prerequisites, monkeypatch):
    import sys
    from types import SimpleNamespace

    import pandas as pd

    module, repo, root, _, _, reading, _ = prerequisites
    module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    (root / "stage2.started.json").write_bytes(b"{}")
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    monkeypatch.setattr(driver, "_VENDOR_CACHE_LOCATION", None)
    calls = []
    frame = pd.DataFrame({"Close": [1.0]})

    def history(**kwargs):
        calls.append(kwargs)
        return frame

    def ticker(symbol):
        calls.append(symbol)
        return SimpleNamespace(history=history)

    monkeypatch.setitem(
        sys.modules,
        "yfinance",
        SimpleNamespace(Ticker=ticker, set_tz_cache_location=lambda path: None),
    )
    start, end = datetime(2017, 1, 1, tzinfo=UTC), datetime(2026, 12, 11, tzinfo=UTC)
    assert driver.vendor_fetch("CONSTRUCTED", start, end) is frame
    assert calls == [
        "CONSTRUCTED",
        {"start": start, "end": end, "auto_adjust": False, "actions": True, "timeout": 30},
    ]


def test_driver_rejects_source_root_and_window_override_arguments(monkeypatch):
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    monkeypatch.setattr(
        driver.preflight, "admit_actual", lambda repo: pytest.fail("parser must refuse overrides")
    )
    with pytest.raises(SystemExit) as exc:
        driver.main(["admission", "--root", "/tmp/alternate"])
    assert exc.value.code == 2


def test_expired_offline_audit_before_claims_is_unevaluable(prerequisites):
    from datetime import timedelta

    module, repo, _, _, _, reading, _ = prerequisites
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    for name in ("ADMISSION_READY", "ROSTER", "ACQUISITION_COMPLETE"):
        session.seal(name, {"constructed": True})
    expired = module.ClockReading(reading.utc + timedelta(hours=48), 172900.0, "test-boot")
    with pytest.raises(driver.capture.SourceFailure, match="audit"):
        module.load_continuation(
            repo, acquisition=False, read=lambda: expired, sleep=lambda _: None
        )


def test_driver_audit_source_failure_does_not_become_incomplete_from_deadline_word(prerequisites):
    import json

    module, repo, root, _, _, reading, _ = prerequisites
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    driver._failure(
        session, driver.capture.SourceFailure("audit deadline expired before claims approval")
    )
    assert json.loads((root / "TERMINAL.json").read_bytes())["status"] == "UNEVALUABLE"


def test_vendor_cache_is_quarantined_before_any_ticker_or_history(prerequisites, monkeypatch):
    import sys
    from types import SimpleNamespace

    import pandas as pd

    module, repo, root, _, _, reading, _ = prerequisites
    module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    (root / "stage2.started.json").write_bytes(b"{}")
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    monkeypatch.setattr(driver, "_VENDOR_CACHE_LOCATION", None)
    events = []
    frame = pd.DataFrame({"Close": [1.0]})

    def location(path):
        events.append(("cache", path))

    def ticker(symbol):
        assert events == [("cache", str(root / "runtime-private/yfinance-cache"))]
        events.append(("ticker", symbol))
        return SimpleNamespace(history=lambda **kwargs: frame)

    monkeypatch.setitem(
        sys.modules, "yfinance", SimpleNamespace(Ticker=ticker, set_tz_cache_location=location)
    )
    assert driver.vendor_fetch("CONSTRUCTED", reading.utc, reading.utc) is frame
    assert (root / "runtime-private/yfinance-cache").is_dir()


@pytest.mark.parametrize("phase", ["claims", "evaluation"])
def test_expired_economic_phase_remains_incomplete(prerequisites, phase):
    from datetime import timedelta

    module, repo, root, _, _, reading, _ = prerequisites
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    for name in ("ADMISSION_READY", "ROSTER", "ACQUISITION_COMPLETE"):
        session.seal(name, {"constructed": True})
    if phase == "claims":
        session.seal("CLAIMS", {"constructed": True})
    else:
        (root / "evaluation.started.json").write_bytes(b"{}")
    expired = module.ClockReading(reading.utc + timedelta(hours=48), 172900.0, "test-boot")
    with pytest.raises(ValueError, match="final economic deadline") as error:
        module.load_continuation(
            repo, acquisition=False, read=lambda: expired, sleep=lambda _: None
        )
    assert not isinstance(error.value, driver.capture.SourceFailure)


def test_vendor_cache_cannot_create_unadmitted_study_root(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    module = api()
    root = tmp_path / "must-stay-absent"
    monkeypatch.setattr(module, "ACTUAL_ROOT", root)
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    monkeypatch.setattr(driver, "_VENDOR_CACHE_LOCATION", None)
    monkeypatch.setitem(
        sys.modules,
        "yfinance",
        SimpleNamespace(Ticker=lambda symbol: pytest.fail("no ticker before START")),
    )
    with pytest.raises(ValueError, match="original START"):
        driver.vendor_fetch(
            "CONSTRUCTED", datetime(2026, 12, 10, tzinfo=UTC), datetime(2026, 12, 11, tzinfo=UTC)
        )
    assert not root.exists()


@pytest.mark.parametrize(
    "case",
    [
        "plain",
        "empty",
        "truncated",
        "invalid_deflate",
        "decoded_hash",
        "none_hash",
        "number_hash",
        "list_hash",
        "uppercase_hash",
    ],
)
def test_gzip_prerequisite_log_contract_refuses_before_root(prerequisites, case):
    module, repo, root, directory, _, reading, change = prerequisites
    path = directory / "full-gate.log.gz"
    if case == "plain":
        path.write_bytes(b"not gzip")
    elif case == "empty":
        path.write_bytes(b"")
    elif case == "truncated":
        path.write_bytes(path.read_bytes()[:-1])
    elif case == "invalid_deflate":
        path.write_bytes(b"\x1f\x8b\x08\x00" + b"\x00" * 6 + b"\x07invalid deflate")
    else:
        invalid = {
            "decoded_hash": "0" * 64,
            "none_hash": None,
            "number_hash": 1,
            "list_hash": [],
            "uppercase_hash": "A" * 64,
        }[case]
        change("full-gate.json", log_sha256=invalid)
    with pytest.raises(ValueError, match=r"gzip|log hash"):
        module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    assert not root.exists()


def test_changed_gzip_container_with_identical_decoded_log_cannot_continue(prerequisites):
    module, repo, _, directory, _, reading, _ = prerequisites
    module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    path = directory / "full-gate.log.gz"
    original = path.read_bytes()
    decoded = gzip.decompress(original)
    replacement = gzip.compress(decoded, compresslevel=1, mtime=0)
    assert replacement != original
    assert gzip.decompress(replacement) == decoded
    path.write_bytes(replacement)
    with pytest.raises(ValueError, match="original START"):
        module.load_continuation(repo, acquisition=True, read=lambda: reading, sleep=lambda _: None)


@pytest.mark.parametrize("site", ["ticker", "history"])
@pytest.mark.parametrize("kind", ["yf", "rate", "os", "curl"])
def test_known_vendor_boundary_failures_are_expected_source_failures(
    prerequisites, monkeypatch, site, kind
):
    import sys
    from types import SimpleNamespace

    from curl_cffi.requests.exceptions import RequestException
    from yfinance.exceptions import YFException, YFRateLimitError

    module, repo, root, _, _, reading, _ = prerequisites
    module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    (root / "stage2.started.json").write_bytes(b"{}")
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    monkeypatch.setattr(driver, "_VENDOR_CACHE_LOCATION", None)
    exception = {
        "yf": YFException("constructed"),
        "rate": YFRateLimitError(),
        "os": OSError("constructed history transport"),
        "curl": RequestException("constructed transport"),
    }[kind]

    def history(**kwargs):
        raise exception

    def ticker(symbol):
        if site == "ticker":
            raise exception
        return SimpleNamespace(history=history)

    monkeypatch.setitem(
        sys.modules,
        "yfinance",
        SimpleNamespace(Ticker=ticker, set_tz_cache_location=lambda path: None),
    )
    with pytest.raises(driver.capture.SourceFailure):
        driver.vendor_fetch("CONSTRUCTED", reading.utc, reading.utc)


def test_installed_spy_lazy_history_never_bootstraps_current_timezone_or_info(
    prerequisites, monkeypatch
):
    import pandas as pd
    import yfinance as yf
    from yfinance import base, cache
    from yfinance.scrapers.history import PriceHistory

    module, repo, root, _, _, reading, _ = prerequisites
    module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    (root / "stage2.started.json").write_bytes(b"{}")
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    monkeypatch.setattr(driver, "_VENDOR_CACHE_LOCATION", None)
    # Isolate the ACTUAL installed cache and Ticker lazy-loader, not a fake history method.
    monkeypatch.setattr(cache._TzCacheManager, "_tz_cache", None)
    monkeypatch.setattr(cache._TzDBManager, "_db", None)
    old_locations = [
        manager.get_location()
        for manager in (cache._TzDBManager, cache._CookieDBManager, cache._ISINDBManager)
    ]

    def forbidden(*args, **kwargs):
        pytest.fail("current SPY timezone chart/info bootstrap is forbidden")

    monkeypatch.setattr(base.TickerBase, "_fetch_ticker_tz", forbidden)
    monkeypatch.setattr(base.TickerBase, "get_info", forbidden)
    frame = pd.DataFrame({"Close": [100.0]})
    calls = []

    def historical(self, **kwargs):
        assert self.ticker == "SPY" and self.tz == "America/New_York"
        calls.append(kwargs)
        return frame

    monkeypatch.setattr(PriceHistory, "history", historical)
    start, end = datetime(2021, 1, 4, tzinfo=UTC), datetime(2023, 1, 4, tzinfo=UTC)
    try:
        assert driver.vendor_fetch("SPY", start, end) is frame
        assert cache.get_tz_cache().lookup("SPY") == "America/New_York"
        assert calls == [
            {"start": start, "end": end, "auto_adjust": False, "actions": True, "timeout": 30}
        ]
        assert cache._TzDBManager.get_location() == str(root / "runtime-private/yfinance-cache")
        assert yf.Ticker is not forbidden  # The real Ticker's lazy loading path ran.
    finally:
        for manager, location in zip(
            (cache._TzDBManager, cache._CookieDBManager, cache._ISINDBManager),
            old_locations,
            strict=True,
        ):
            manager.set_location(location)


@pytest.mark.parametrize("kind", ["history_type", "cache_os"])
def test_vendor_boundary_preserves_method_and_private_filesystem_failures(
    prerequisites, monkeypatch, kind
):
    import sys
    from types import SimpleNamespace

    module, repo, root, _, _, reading, _ = prerequisites
    module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
    (root / "stage2.started.json").write_bytes(b"{}")
    driver = importlib.import_module("scripts.historical_original_portfolio_study")
    monkeypatch.setattr(driver, "_VENDOR_CACHE_LOCATION", None)

    def location(path):
        if kind == "cache_os":
            raise OSError("constructed private cache filesystem")

    def history(**kwargs):
        raise TypeError("constructed method defect")

    def ticker(symbol):
        assert kind != "cache_os", "cache filesystem failure must precede Ticker"
        return SimpleNamespace(history=history)

    monkeypatch.setitem(
        sys.modules, "yfinance", SimpleNamespace(Ticker=ticker, set_tz_cache_location=location)
    )
    expected = TypeError if kind == "history_type" else OSError
    with pytest.raises(expected) as error:
        driver.vendor_fetch("CONSTRUCTED", reading.utc, reading.utc)
    assert not isinstance(error.value, driver.capture.SourceFailure)
