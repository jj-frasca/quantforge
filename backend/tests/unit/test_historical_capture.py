"""ADR452: one attempt, fixed cover-only candidate frame and two planned phases."""

import copy
import importlib
import importlib.util
import shutil

import pytest


def api():
    name = "app.research.cross_sectional.historical_capture"
    assert importlib.util.find_spec(name) is not None, "historical capture orchestrator is missing"
    return importlib.import_module(name)


def index_body():
    rows = ["CIK|Company Name|Form Type|Date Filed|Filename", "------"]
    for cik in reversed(range(1, 24)):
        rows.append(f"{cik}|Fixture{cik}|10-K|2020-03-02|edgar/data/{cik}/{cik:010d}-20-000001.txt")
    rows.append("3|Fixture3|10-K|2020-03-02|edgar/data/3/0000000003-20-000002.txt")
    rows.append("99|Amended|10-K/A|2020-03-02|edgar/data/99/0000000099-20-000001.txt")
    return "\n".join(rows).encode()


def test_candidate_frame_excludes_protected_before_one_fixed_selection():
    result = api().select_candidates(index_body(), {2, 4})
    assert [row["cik"] for row in result] == [1, 3, *range(5, 23)]
    assert len(result) == 20
    assert result[1]["accession"] == "0000000003-20-000001"


def test_joint_filing_accession_does_not_make_distinct_issuer_rows_contradictory():
    raw = (
        b"CIK|Company Name|Form Type|Date Filed|Filename\n"
        b"1|One|10-K|2020-03-02|edgar/data/1/0000099999-20-000001.txt\n"
        b"2|Two|10-K|2020-03-02|edgar/data/2/0000099999-20-000001.txt\n"
    )
    assert [r["cik"] for r in api().parse_index(raw)] == [1, 2]


def test_acquisition_and_final_deadlines_are_distinct_and_never_renewed():
    from datetime import UTC, datetime, timedelta

    import pytest

    mod = api()
    start = mod.ClockReading(datetime(2026, 12, 8, 23, tzinfo=UTC), 100.0, "boot-one")
    limits = mod.Limits.from_start(start)
    assert limits.acquisition_end_utc == datetime(2026, 12, 9, tzinfo=UTC)
    assert limits.final_end_utc == start.utc + timedelta(hours=48)
    at_boundary = mod.ClockReading(limits.acquisition_end_utc, 3700.0, "boot-one")
    with pytest.raises(ValueError, match="acquisition"):
        limits.check(at_boundary, acquisition=True)
    limits.check(at_boundary, acquisition=False)
    with pytest.raises(ValueError, match="boot"):
        limits.check(mod.ClockReading(start.utc, 101.0, "new-boot"), acquisition=False)
    with pytest.raises(ValueError, match="monotonic"):
        limits.check(mod.ClockReading(start.utc, 99.0, "boot-one"), acquisition=False)


def clock_fixture():
    from datetime import UTC, datetime, timedelta

    now = [0.0]
    base = datetime(2026, 12, 8, 20, tzinfo=UTC)

    def read():
        return api().ClockReading(base + timedelta(seconds=now[0]), now[0] + 100, "test-boot")

    def sleep(seconds):
        now[0] += seconds

    return now, read, sleep


def test_capture_seals_raw_bytes_before_receipt_and_never_repeats_request(tmp_path):
    import httpx
    import pytest

    mod = api()
    now, read, sleep = clock_fixture()
    calls = []

    def handler(request):
        calls.append(str(request.url))
        return httpx.Response(200, stream=httpx.ByteStream(b"source-entity"))

    session = mod.CaptureSession.create(
        tmp_path / "study", {"synthetic": True, "code": "test"}, read=read, sleep=sleep
    )
    client = httpx.Client(transport=httpx.MockTransport(handler))
    assert session.sec(mod.INDEX_URL, client) == b"source-entity"
    assert (session.root / "sec/0000.body").read_bytes() == b"source-entity"
    assert (session.root / "sec/0000.receipt.json").is_file()
    with pytest.raises(ValueError, match="repeat"):
        session.sec(mod.INDEX_URL, client)
    assert len(calls) == 1
    session.sec(mod.IDENTITY_URL, client)
    assert now[0] == 0.5


def test_partial_stream_overshoot_retained_and_absorbing(tmp_path, monkeypatch):
    import httpx
    import pytest

    mod = api()
    monkeypatch.setattr(mod, "SEC_BODY_CAP", 4)
    _, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(
        tmp_path / "study", {"synthetic": True}, read=read, sleep=sleep
    )
    client = httpx.Client(
        transport=httpx.MockTransport(
            lambda _: httpx.Response(200, stream=httpx.ByteStream(b"123456"))
        )
    )
    with pytest.raises(mod.SourceFailure, match="cap"):
        session.sec(mod.INDEX_URL, client)
    assert (session.root / "sec/0000.body").read_bytes() == b"123456"
    with pytest.raises(ValueError, match="terminal"):
        session.sec(mod.IDENTITY_URL, client)
    assert session.terminal == "UNEVALUABLE"


def test_planned_handoff_keeps_original_clocks_and_requires_ready(tmp_path):
    import pytest

    mod = api()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(
        tmp_path / "study", {"synthetic": True}, read=read, sleep=sleep
    )
    with pytest.raises(ValueError, match="ADMISSION_READY"):
        mod.CaptureSession.continue_stage2(session.root, {}, read=read, sleep=sleep)
    session.seal("ADMISSION_READY", {"candidates": list(range(20))})
    session.seal("ROSTER", {"synthetic": True})
    now[0] = 100
    second = mod.CaptureSession.continue_stage2(
        session.root, {"synthetic": True}, read=read, sleep=sleep
    )
    assert second.limits.started.monotonic == 100
    assert second.limits.acquisition_end_monotonic == 10900
    with pytest.raises(ValueError, match="already"):
        mod.CaptureSession.continue_stage2(
            session.root, {"synthetic": True}, read=read, sleep=sleep
        )


def test_decoded_vendor_table_retains_exact_types_timezone_and_nonfinite():
    import json

    import numpy as np
    import pandas as pd

    mod = api()
    frame = pd.DataFrame(
        {"Close": [0.1, np.nan], "Volume": [2**54 + 1, 0]},
        index=pd.date_range("2021-01-04", periods=2, tz="America/New_York"),
    )
    frame.attrs["notice"] = {"incidental": True}
    raw = mod.serialize_vendor_table(frame)
    packet = json.loads(raw)
    assert packet["timezone"] == "America/New_York"
    assert packet["columns"] == ["Close", "Volume"]
    assert packet["data"][0] == [{"float_hex": (0.1).hex()}, {"int": str(2**54 + 1)}]
    assert packet["data"][1][0] == {"nonfinite": "nan"}
    assert packet["attrs"] == {"notice": {"incidental": True}}


def test_protected_identities_are_projected_only_from_verified_original_seals():
    from pathlib import Path

    packet = api().build_protection(Path(__file__).resolve().parents[3])
    assert packet["projection"] == "Identity only; no scores, prices, ranks or returns"
    assert {320193, 51143, 21344, 1065280, 909832, 104169} <= set(packet["ciks"])
    assert len(packet["ciks"]) >= 468
    assert "SPY" in packet["symbols"]
    assert set(packet) == {"projection", "ciks", "symbols", "sources", "identity_sha256"}


def test_two_independent_cover_reviews_seal_first_five_without_financial_filter():
    import pytest

    rows = [
        {
            "cik": i,
            "symbol": f"T{i}",
            "disposition": "ELIGIBLE",
            "citation": "original cover",
            "sic": "2000",
            "class_identity": "ordinary common",
            "raw_title": "Common Stock, $0.01 par value",
            "exchange": "NYSE",
        }
        for i in range(1, 21)
    ]
    rows[0]["disposition"] = "INELIGIBLE"
    reviews = [
        {
            "role": role,
            "packet_sha256": "a" * 64,
            "started_at": "2026-12-08T20:00:00+00:00",
            "ended_at": "2026-12-08T20:05:00+00:00",
            "rows": rows,
        }
        for role in ("research", "data")
    ]
    selected = api().cover_roster(reviews, list(range(1, 21)), "a" * 64, {999}, {"SPY"})
    assert [r["cik"] for r in selected] == list(range(2, 7))
    reviews[1] = {**reviews[1], "role": "research"}
    with pytest.raises(ValueError, match="independent"):
        api().cover_roster(reviews, list(range(1, 21)), "a" * 64, set(), set())


def test_any_unsupported_cover_candidate_refuses_whole_admission():
    import copy

    import pytest

    rows = [
        {
            "cik": i,
            "symbol": f"T{i}",
            "disposition": "ELIGIBLE",
            "citation": "original cover",
            "sic": "2000",
            "class_identity": "ordinary common",
            "raw_title": "Common Stock, $0.01 par value",
            "exchange": "NYSE",
        }
        for i in range(1, 21)
    ]
    rows[-1]["disposition"] = "UNSUPPORTED"
    reviews = [
        {
            "role": role,
            "packet_sha256": "a" * 64,
            "started_at": "2026-12-08T20:00:00+00:00",
            "ended_at": "2026-12-08T20:05:00+00:00",
            "rows": copy.deepcopy(rows),
        }
        for role in ("research", "data")
    ]
    with pytest.raises(ValueError, match="UNSUPPORTED"):
        api().cover_roster(reviews, list(range(1, 21)), "a" * 64, set(), set())


def test_seal_receipt_contains_only_candidate_identity(tmp_path):
    import json

    mod = api()
    _, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    session.seal("ADMISSION_READY", {"large_payload": "preserved only in candidate"})
    receipt = json.loads((session.root / "ADMISSION_READY.json").read_bytes())
    assert "value" not in receipt
    assert receipt["candidate_sha256"] == mod.digest(
        (session.root / "ADMISSION_READY.candidate.json").read_bytes()
    )
    assert (
        session.read_seal("ADMISSION_READY")["value"]["large_payload"]
        == "preserved only in candidate"
    )


def test_slow_candidate_write_cannot_seal_phase(tmp_path, monkeypatch):
    import pytest

    mod = api()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    original = mod.durable_exclusive

    def delayed(path, raw):
        result = original(path, raw)
        if path.name.endswith("candidate.json"):
            now[0] = 10800
        return result

    monkeypatch.setattr(mod, "durable_exclusive", delayed)
    with pytest.raises(ValueError, match="deadline"):
        session.seal("ADMISSION_READY", {})
    assert (session.root / "ADMISSION_READY.candidate.json").is_file()
    assert not (session.root / "ADMISSION_READY.json").exists()
    assert session.terminal == "INCOMPLETE"


def test_known_storage_error_is_absorbing_even_when_object_survives(tmp_path, monkeypatch):
    import pytest

    mod = api()
    _, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)

    def fail(*args):
        raise OSError("known storage failure")

    monkeypatch.setattr(mod, "durable_exclusive", fail)
    with pytest.raises(OSError):
        session.seal("ADMISSION_READY", {})
    assert session.terminal == "INCOMPLETE"


def test_slow_request_marker_cannot_start_http_after_acquisition_deadline(tmp_path, monkeypatch):
    import httpx
    import pytest

    mod = api()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    original = mod.durable_exclusive
    calls = []

    def slow(path, raw):
        result = original(path, raw)
        if path.name == "0000.started.json":
            now[0] = 10800
        return result

    monkeypatch.setattr(mod, "durable_exclusive", slow)
    client = httpx.Client(transport=httpx.MockTransport(lambda request: calls.append(request)))
    with pytest.raises(ValueError, match="deadline"):
        session.sec(mod.INDEX_URL, client)
    assert calls == []


def test_slow_vendor_marker_cannot_invoke_provider_after_deadline(tmp_path, monkeypatch):
    import pytest

    mod = api()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    session.phase = 2
    original = mod.durable_exclusive
    calls = []

    def slow(path, raw):
        result = original(path, raw)
        if path.name == "0000.started.json":
            now[0] = 10800
        return result

    monkeypatch.setattr(mod, "durable_exclusive", slow)
    with pytest.raises(ValueError, match="deadline"):
        mod.capture_vendor(
            session, "TEST", read().utc, read().utc, lambda *args: calls.append(args)
        )
    assert calls == []


def test_late_vendor_return_retains_received_decoded_table_before_refusing(tmp_path):
    import pandas as pd
    import pytest

    mod = api()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    session.phase = 2
    frame = pd.DataFrame(
        {"Close": [100.0]}, index=pd.date_range("2021-01-04", periods=1, tz="America/New_York")
    )

    def late(*args):
        now[0] = 10800
        return frame

    with pytest.raises(ValueError, match="deadline"):
        mod.capture_vendor(session, "TEST", read().utc, read().utc, late)
    assert (session.root / "vendor/0000.table.json").read_bytes() == mod.serialize_vendor_table(
        frame
    )
    assert not (session.root / "vendor/0000.receipt.json").exists()


def test_update_cover_must_match_original_selected_class_before_quotes():
    import pytest
    from tests.fixtures.historical_pilot import constructed_historical_pilot

    fixture = constructed_historical_pilot()
    doc = fixture.update_submissions[0]
    row = {
        "cik": doc.identity.cik,
        "symbol": "WRONG",
        "class_identity": "ordinary common",
        "raw_title": "Common Stock, $0.01 par value",
        "exchange": "NYSE",
    }
    with pytest.raises(ValueError, match="cover"):
        api().check_update_cover(doc.raw, doc.identity, row)


def test_review_budget_counts_all_intervals_and_binds_packet_chronology():
    from datetime import UTC, datetime, timedelta

    import pytest

    mod = api()
    available = datetime(2026, 12, 8, 20, tzinfo=UTC)
    now = available + timedelta(hours=2)
    review = {
        "intervals": [
            {"started_at": "2026-12-08T20:05:00+00:00", "ended_at": "2026-12-08T20:40:00+00:00"},
            {"started_at": "2026-12-08T21:00:00+00:00", "ended_at": "2026-12-08T21:30:00+00:00"},
        ]
    }
    with pytest.raises(ValueError, match="cumulative"):
        mod.validate_review_schedule(review, 60, available, now, now + timedelta(hours=1))
    review["intervals"] = [
        {"started_at": "2026-12-08T19:59:00+00:00", "ended_at": "2026-12-08T20:10:00+00:00"}
    ]
    with pytest.raises(ValueError, match="packet"):
        mod.validate_review_schedule(review, 60, available, now, now + timedelta(hours=1))


def test_eligible_review_cannot_invent_cover_metadata():
    import pytest
    from tests.fixtures.historical_pilot import constructed_historical_pilot

    from app.data.historical_original import cover_admission_packet

    mod = api()
    doc = constructed_historical_pilot().original_submissions[0]
    packet = mod.evidence(cover_admission_packet(doc.raw, doc.identity))
    row = {
        "cik": doc.identity.cik,
        "symbol": doc.symbol,
        "sic": "3571",
        "raw_title": "INVENTED COMMON",
        "exchange": "NYSE",
    }
    with pytest.raises(ValueError, match="cover"):
        mod.validate_eligible_cover(row, packet)


def _constructed_complete_capture(tmp_path, before_evaluate=None):
    import httpx
    from tests.fixtures.historical_pilot import constructed_historical_pilot

    mod = api()
    fixture = constructed_historical_pilot()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    calls = []

    def fetch(request):
        url = str(request.url)
        calls.append(url)
        return httpx.Response(200, stream=httpx.ByteStream(fixture.sec_payloads[url]))

    client = httpx.Client(transport=httpx.MockTransport(fetch))
    protected = {"ciks": [], "symbols": ["SPY"]}
    ready = mod.capture_admission(session, client, protected)
    assert len(ready["packets"]) == 20
    assert len(calls) == 21
    rows = [
        {
            "cik": doc.identity.cik,
            "symbol": doc.symbol,
            "disposition": "ELIGIBLE",
            "citation": "constructed cover",
            "sic": "3571",
            "class_identity": doc.claim.class_identity,
            "raw_title": "Common Stock, $0.01 par value",
            "exchange": "NYSE",
        }
        for doc in fixture.original_submissions
    ]
    reviews = [
        {
            "role": role,
            "packet_sha256": ready["packet_sha256"],
            "started_at": "2026-12-08T20:01:00+00:00",
            "ended_at": "2026-12-08T20:05:00+00:00",
            "rows": rows,
        }
        for role in ("research", "data")
    ]
    now[0] = 300
    mod.seal_roster(session, reviews, protected)
    second = mod.CaptureSession.continue_stage2(
        session.root, {"synthetic": True}, read=read, sleep=sleep
    )
    vendor_calls = []

    def vendor(symbol, start, end):
        vendor_calls.append((symbol, start, end))
        return fixture.vendor_tables[symbol]

    acquired = mod.capture_final_sources(second, client, vendor)
    assert len(calls) == 28
    assert [v[0] for v in vendor_calls] == [d.symbol for d in fixture.original_submissions[:5]] + [
        "SPY"
    ]
    assert acquired["sec_attempts"] == 28
    assert acquired["vendor_invocations"] == 6
    assert (second.root / "ACQUISITION_COMPLETE.json").is_file()
    blind = mod.prepare_blind_packet(second)
    assert len(blind["originals"]) == 10
    serialized = mod.encode_json(blind)
    assert b'"Close"' not in serialized
    assert b'"Adj Close"' not in serialized
    assert b"combined_score" not in serialized
    assert len(blind["action_ledgers"]) == 5
    claims = [
        s.claim.model_dump(mode="json")
        for pair in zip(fixture.original_submissions[:5], fixture.update_submissions, strict=True)
        for s in pair
    ]
    claim_sha = mod.digest(mod.encode_json(claims))
    reviews = [
        {
            "role": role,
            "packet_sha256": mod.digest(serialized),
            "claims_sha256": claim_sha,
            "decision": "APPROVE",
            "started_at": "2026-12-08T20:06:00+00:00",
            "ended_at": "2026-12-08T20:10:00+00:00",
            "reference": f"constructed-{role}-audit",
        }
        for role in ("research", "data")
    ]
    now[0] = 600
    mod.seal_financial_claims(second, claims, reviews)
    if before_evaluate is not None:
        before_evaluate(mod, second, now)
    result = mod.evaluate_once(second, fixture.bundle.calendar, "constructed sealed calendar")
    assert len(result["observations"]) == 10
    assert len(result["segments"]) == 2
    assert result["financial_gates"] == "NOT MEASURED"
    assert result["verdict"] == "NOT_SUPPORTED"
    assert (second.root / "RESULT.json").is_file()

    import pytest

    with pytest.raises(ValueError, match="already"):
        mod.evaluate_once(second, fixture.bundle.calendar, "constructed sealed calendar")
    return second


@pytest.fixture(scope="module")
def finished_capture(tmp_path_factory):
    """One complete run, about 40 s. Tests change only their own copy of it."""
    return _constructed_complete_capture(tmp_path_factory.mktemp("finished"))


@pytest.fixture
def session(finished_capture, tmp_path):
    copied = copy.copy(finished_capture)
    copied.root = tmp_path / "s"
    shutil.copytree(finished_capture.root, copied.root)
    return copied


@pytest.mark.long(50, shared="finished capture")
def test_constructed_two_source_stages_cover_admission_and_capture_order(session):
    assert api().read_result(session)["verdict"] == "NOT_SUPPORTED"


@pytest.mark.long(48)
def test_late_economic_candidate_is_preserved_but_has_no_completion_receipt(tmp_path, monkeypatch):
    import pytest

    def delay(mod, session, now):
        original = mod.durable_exclusive

        def delayed(path, raw):
            sha = original(path, raw)
            if path.name == "RESULT.candidate.json":
                now[0] = 172800
            return sha

        monkeypatch.setattr(mod, "durable_exclusive", delayed)

    with pytest.raises(ValueError, match="final economic deadline"):
        _constructed_complete_capture(tmp_path, delay)
    root = tmp_path / "s"
    assert (root / "RESULT.candidate.json").is_file()
    assert not (root / "RESULT.json").exists()


@pytest.mark.long(50, shared="finished capture")
def test_result_reader_rejects_extra_receipt_fields_and_changed_candidate(session):
    import json

    import pytest

    result = api().read_result(session)
    assert result["verdict"] == "NOT_SUPPORTED"
    path = session.root / "RESULT.json"
    receipt = json.loads(path.read_bytes())
    path.write_bytes(api().encode_json({**receipt, "result": {"forged": "economics"}}))
    with pytest.raises(ValueError, match="receipt"):
        api().read_result(session)
    path.write_bytes(api().encode_json(receipt))
    (session.root / "RESULT.candidate.json").write_text("{}")
    with pytest.raises(ValueError, match="candidate"):
        api().read_result(session)


@pytest.mark.long(50, shared="finished capture")
@pytest.mark.parametrize("kind", ["empty", "contradictory"])
def test_result_reader_binds_complete_economics_and_verdict_even_with_matching_hash(session, kind):
    import json

    mod = api()
    candidate_path = session.root / "RESULT.candidate.json"
    candidate = json.loads(candidate_path.read_bytes())
    if kind == "empty":
        candidate = {"observations": [{}] * 10, "segments": [{}] * 2, "verdict": "SUPPORT"}
    else:
        candidate["verdict"] = "SUPPORT"
    raw = mod.encode_json(candidate)
    candidate_path.write_bytes(raw)
    receipt_path = session.root / "RESULT.json"
    receipt = json.loads(receipt_path.read_bytes())
    receipt["candidate_sha256"] = mod.digest(raw)
    receipt_path.write_bytes(mod.encode_json(receipt))
    with pytest.raises(ValueError):
        mod.read_result(session)


@pytest.mark.long(48)
def test_known_receipt_fsync_error_removes_only_invalid_completion_metadata(tmp_path, monkeypatch):
    import pytest

    def fail_receipt(mod, session, now):
        original = mod.durable_exclusive

        def fail_after_write(path, raw):
            sha = original(path, raw)
            if path.name == "RESULT.json":
                raise OSError("constructed known receipt fsync error")
            return sha

        monkeypatch.setattr(mod, "durable_exclusive", fail_after_write)

    with pytest.raises(OSError, match="known receipt"):
        _constructed_complete_capture(tmp_path, fail_receipt)
    assert (tmp_path / "s/RESULT.candidate.json").is_file()
    assert not (tmp_path / "s/RESULT.json").exists()


@pytest.mark.long(50, shared="finished capture")
@pytest.mark.parametrize("missing", ["ADMISSION_READY.json", "ROSTER.json", "sec/0020.body"])
def test_result_reader_requires_complete_upstream_admission_evidence(session, missing):
    (session.root / missing).unlink()
    with pytest.raises((ValueError, OSError)):
        api().read_result(session)


def test_global_audit_expiry_before_claim_seal_is_unevaluable_not_economics(tmp_path):
    import json

    import pytest

    mod = api()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    now[0] = 172800
    with pytest.raises(mod.SourceFailure, match="audit expired"):
        session.check_audit()
    assert session.terminal == "UNEVALUABLE"
    assert json.loads((session.root / "TERMINAL.json").read_bytes())["status"] == "UNEVALUABLE"
    assert not (session.root / "evaluation.started.json").exists()


def test_audit_deadline_does_not_reclassify_boot_lineage_failure(tmp_path):
    import pytest

    mod = api()
    _, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    original = read()
    session.read = lambda: mod.ClockReading(original.utc, original.monotonic, "wrong-boot")
    with pytest.raises(ValueError, match="boot identity"):
        session.check_audit()
    assert session.terminal == "INCOMPLETE"


def test_slow_sec_reservation_does_not_consume_actual_start_spacing(tmp_path, monkeypatch):
    import httpx

    mod = api()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    original = mod.durable_exclusive
    starts = []

    def slow_first(path, raw):
        sha = original(path, raw)
        if path.name == "0000.started.json":
            now[0] += 1
        return sha

    def provider(request):
        starts.append(read().monotonic)
        return httpx.Response(200, stream=httpx.ByteStream(b"received"))

    monkeypatch.setattr(mod, "durable_exclusive", slow_first)
    client = httpx.Client(transport=httpx.MockTransport(provider))
    session.sec(mod.INDEX_URL, client)
    session.sec(mod.IDENTITY_URL, client)
    assert starts[1] - starts[0] >= 0.5


def test_slow_vendor_reservation_does_not_consume_actual_start_spacing(tmp_path, monkeypatch):
    import pandas as pd

    mod = api()
    now, read, sleep = clock_fixture()
    session = mod.CaptureSession.create(tmp_path / "s", {"synthetic": True}, read=read, sleep=sleep)
    session.phase = 2
    original = mod.durable_exclusive
    starts = []

    def slow_first(path, raw):
        sha = original(path, raw)
        if path.name == "0000.started.json":
            now[0] += 3
        return sha

    def provider(*args):
        starts.append(read().monotonic)
        return pd.DataFrame(
            {"Close": [100.0]}, index=pd.date_range("2021-01-04", periods=1, tz="America/New_York")
        )

    monkeypatch.setattr(mod, "durable_exclusive", slow_first)
    mod.capture_vendor(session, "ONE", read().utc, read().utc, provider)
    mod.capture_vendor(session, "TWO", read().utc, read().utc, provider)
    assert starts[1] - starts[0] >= 2
