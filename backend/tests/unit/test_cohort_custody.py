"""ADR-449 §1: blind weekly price custody for the ADR-448 cohort series."""

import gzip
import hashlib
import json
import subprocess
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.research.cross_sectional import cohort_custody as cc
from app.research.cross_sectional.cohort_series import ENTRIES, labels

BACKEND = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 12, 16, 22, 0, tzinfo=UTC)  # Wednesday 17:00 New York, ISO 2026-W51
ROW = {"date": "2026-12-14", "close": 123.4567, "adj_close": 120.9876, "div": 0.0, "split": 0.0}


def _cohort(eligible: list[str], index: int = 1) -> dict[str, Any]:
    return {"series_index": index, "selection": {"eligible": eligible, "selected": eligible[:1]}}


def _roots(tmp_path: Path) -> dict[str, Path]:
    repo = tmp_path / "repo"
    repo.mkdir(exist_ok=True)
    return {"store_root": tmp_path / "store", "receipt_root": repo / "receipts", "repo_root": repo}


def _run(
    tmp_path: Path,
    fetch: Any,
    *,
    eligible: list[str] | None = None,
    now: datetime = NOW,
    sleeps: list[float] | None = None,
) -> dict[str, int]:
    return cc.run_custody(
        cohort=_cohort(eligible or ["AAA", "BBB", "CCC"]),
        now=now,
        fetch=fetch,
        sleep=(sleeps.append if sleeps is not None else lambda _s: None),
        module_blob="b" * 40,
        yf_version="1.8.0",
        **_roots(tmp_path),
    )


def _ok(symbol: str, start: date, end: date) -> list[dict[str, Any]]:
    return [dict(ROW)]


def _store_file(tmp_path: Path, week: str = "2026-W51") -> Path:
    return tmp_path / "store" / "cohort-1" / f"{week}.json.gz"


def _receipt(tmp_path: Path, week: str = "2026-W51") -> dict[str, Any]:
    path = tmp_path / "repo" / "receipts" / "cohort-1" / f"{week}.json"
    loaded: dict[str, Any] = json.loads(path.read_text())
    return loaded


def test_cohort_custody_import_graph_excludes_returns_account_and_quality_code() -> None:
    forbidden = [
        "app.research.cross_sectional.cohort_series_stats",
        "app.research.cross_sectional.prospective_portfolio",
        "app.research.cross_sectional.published_portfolio",
        "app.research.cross_sectional.second_cohort_evaluator",
        "app.execution",
        "app.research.lab",
        "app.data.quality",
    ]
    code = (
        "import sys, app.research.cross_sectional.cohort_custody\n"
        f"bad = [m for m in sys.modules if any(m == f or m.startswith(f + '.') for f in {forbidden!r})]\n"
        "print(bad)"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], cwd=BACKEND, capture_output=True, text=True, check=True
    )
    assert out.stdout.strip() == "[]"


def test_iso_week_uses_new_york_date() -> None:
    assert cc.iso_week(datetime(2026, 12, 21, 3, 0, tzinfo=UTC)) == "2026-W51"  # Sunday 22:00 NY
    assert cc.iso_week(datetime(2026, 12, 21, 6, 0, tzinfo=UTC)) == "2026-W52"


def test_check_window_given_entry_day_refuses() -> None:
    with pytest.raises(cc.CustodyRefusedError, match="before"):
        cc.check_window(1, datetime(2026, 12, 14, 23, 0, tzinfo=UTC))


def test_check_window_given_day_after_exit_label_refuses() -> None:
    after = date.fromisoformat(labels(1)[-1]).toordinal() + 1
    with pytest.raises(cc.CustodyRefusedError, match="after"):
        cc.check_window(
            1, datetime.combine(date.fromordinal(after), datetime.min.time(), UTC).replace(hour=20)
        )


def test_check_window_given_naive_clock_raises() -> None:
    with pytest.raises(ValueError, match="aware"):
        cc.check_window(1, datetime(2026, 12, 16, 12, 0))


def test_holding_cohorts_lists_only_cohorts_inside_their_holding_period() -> None:
    assert cc.holding_cohorts(NOW) == [1]
    assert cc.holding_cohorts(datetime(2026, 12, 10, 12, 0, tzinfo=UTC)) == []
    assert cc.holding_cohorts(datetime(2027, 3, 18, 20, 0, tzinfo=UTC)) == [2]


def test_check_store_given_store_inside_repo_refuses(tmp_path: Path) -> None:
    with pytest.raises(cc.CustodyRefusedError, match="inside the repo"):
        cc.check_store(tmp_path / "data" / "custody", tmp_path)
    cc.check_store(tmp_path.parent / "elsewhere", tmp_path)


def test_run_custody_requests_every_eligible_name_in_sealed_order_with_bounds(
    tmp_path: Path,
) -> None:
    calls: list[tuple[str, date, date]] = []

    def fetch(symbol: str, start: date, end: date) -> list[dict[str, Any]]:
        calls.append((symbol, start, end))
        return [dict(ROW)]

    totals = _run(tmp_path, fetch, eligible=["ZZZ", "AAA", "MMM"])
    assert [c[0] for c in calls] == ["ZZZ", "AAA", "MMM"]
    assert {c[1:] for c in calls} == {(ENTRIES[0], date(2026, 12, 16))}
    assert totals == {"requested": 3, "failed": 0}


def test_run_custody_paces_between_requests(tmp_path: Path) -> None:
    sleeps: list[float] = []
    _run(tmp_path, _ok, sleeps=sleeps)
    assert sleeps == [cc.PACING_SECONDS] * 2


def test_run_custody_given_one_name_raises_counts_failure_and_continues(tmp_path: Path) -> None:
    def fetch(symbol: str, start: date, end: date) -> list[dict[str, Any]]:
        if symbol == "BBB":
            raise RuntimeError("boom 987.65")
        return [dict(ROW)]

    assert _run(tmp_path, fetch) == {"requested": 3, "failed": 1}
    payload = json.loads(gzip.decompress(_store_file(tmp_path).read_bytes()))
    assert [n["symbol"] for n in payload["names"]] == ["AAA", "BBB", "CCC"]
    assert payload["names"][1]["rows"] is None
    assert payload["names"][0]["rows"] == [ROW]


def test_run_custody_never_prints_prices_or_failing_symbols(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    def fetch(symbol: str, start: date, end: date) -> list[dict[str, Any]]:
        if symbol == "BBB":
            raise RuntimeError("BBB 987.65")
        return [dict(ROW)]

    _run(tmp_path, fetch)
    seen = capsys.readouterr().out + capsys.readouterr().err + caplog.text
    for needle in ("123.45", "120.98", "987.65", "BBB"):
        assert needle not in seen


def test_run_custody_given_second_run_same_week_refuses_without_fetching(tmp_path: Path) -> None:
    _run(tmp_path, _ok)
    calls: list[str] = []

    def fetch(symbol: str, start: date, end: date) -> list[dict[str, Any]]:
        calls.append(symbol)
        return []

    with pytest.raises(cc.CustodyRefusedError, match="already"):
        _run(tmp_path, fetch, now=datetime(2026, 12, 18, 22, 0, tzinfo=UTC))
    assert calls == []


def test_run_custody_given_interrupted_run_lock_still_blocks_the_week(tmp_path: Path) -> None:
    def fetch(symbol: str, start: date, end: date) -> list[dict[str, Any]]:
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        _run(tmp_path, fetch)
    assert not _store_file(tmp_path).exists()
    with pytest.raises(cc.CustodyRefusedError, match="already"):
        _run(tmp_path, _ok)


def test_run_custody_given_receipt_exists_but_store_lost_refuses(tmp_path: Path) -> None:
    _run(tmp_path, _ok)
    for path in (tmp_path / "store" / "cohort-1").iterdir():
        path.unlink()
    with pytest.raises(cc.CustodyRefusedError, match="already"):
        _run(tmp_path, _ok)


def test_run_custody_receipt_hash_matches_store_file_and_load_verifies(tmp_path: Path) -> None:
    _run(tmp_path, _ok)
    receipt = _receipt(tmp_path)
    data = _store_file(tmp_path).read_bytes()
    assert receipt["sha256"] == hashlib.sha256(data).hexdigest()
    loaded = cc.load_custody(_store_file(tmp_path), receipt["sha256"])
    assert loaded is not None
    assert loaded["week"] == "2026-W51"


def test_run_custody_store_file_is_deterministic_gzip(tmp_path: Path) -> None:
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir()
    b.mkdir()
    _run(a, _ok)
    _run(b, _ok)
    assert _store_file(a).read_bytes() == _store_file(b).read_bytes()
    assert _store_file(a).read_bytes()[4:8] == b"\x00\x00\x00\x00"


def test_load_custody_given_tampered_or_missing_file_returns_none(tmp_path: Path) -> None:
    _run(tmp_path, _ok)
    sha = _receipt(tmp_path)["sha256"]
    path = _store_file(tmp_path)
    path.write_bytes(path.read_bytes() + b"x")
    assert cc.load_custody(path, sha) is None
    assert cc.load_custody(tmp_path / "missing.json.gz", sha) is None


def test_write_atomic_never_overwrites_and_leaves_no_temp(tmp_path: Path) -> None:
    target = tmp_path / "f.bin"
    cc.write_atomic(target, b"one")
    with pytest.raises(FileExistsError):
        cc.write_atomic(target, b"two")
    assert target.read_bytes() == b"one"
    assert [p.name for p in tmp_path.iterdir()] == ["f.bin"]


def test_num_maps_nan_to_none_and_keeps_floats() -> None:
    assert cc._num(float("nan")) is None
    assert cc._num(1.5) == 1.5


def test_git_blob_sha_matches_git_hash_object() -> None:
    assert cc.git_blob_sha(b"hello\n") == "ce013625030ba8dba906f756967f9e9ca394464a"


@settings(max_examples=40, deadline=None)
@given(
    eligible=st.lists(
        st.text(alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ", min_size=2, max_size=5),
        min_size=1,
        max_size=8,
        unique=True,
    ),
    fail_mask=st.lists(st.booleans(), min_size=8, max_size=8),
)
def test_receipt_carries_totals_only_never_per_name_fields(
    tmp_path_factory: pytest.TempPathFactory, eligible: list[str], fail_mask: list[bool]
) -> None:
    tmp_path = tmp_path_factory.mktemp("prop")
    failing = {s for s, f in zip(eligible, fail_mask, strict=False) if f}

    def fetch(symbol: str, start: date, end: date) -> list[dict[str, Any]]:
        if symbol in failing:
            raise OSError("x")
        return [dict(ROW)]

    totals = _run(tmp_path, fetch, eligible=eligible)
    receipt = _receipt(tmp_path)
    assert set(receipt) == cc.RECEIPT_FIELDS
    assert (receipt["requested"], receipt["failed"]) == (len(eligible), len(failing))
    assert totals == {"requested": len(eligible), "failed": len(failing)}
    text = json.dumps(receipt)
    assert not any(symbol in text for symbol in eligible)
    assert "123.45" not in text
