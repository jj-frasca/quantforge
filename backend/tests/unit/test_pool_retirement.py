"""ADR-435: pool rows of issuers absent from SEC's ticker map move to an append-only retired file."""

import importlib
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from app.data.sources.edgar import SecEdgarFundamentalsSource
from app.research.fundamentals.record import FundamentalRecord, retire_absent_issuers


def _record(symbol: str, cik: int) -> FundamentalRecord:
    return FundamentalRecord(
        symbol=symbol,
        cik=cik,
        fiscal_year=2025,
        quality_score=0.5,
        value_score=None,
        combined_score=None,
        f_score=5,
        gross_profitability=0.2,
    )


def _pool(n: int) -> list[FundamentalRecord]:
    return [_record(f"S{i}", i) for i in range(1, n + 1)]


def test_retire_absent_issuers_moves_only_absent_ciks() -> None:
    kept, retired = retire_absent_issuers(_pool(20), set(range(1, 20)), max_absent_fraction=0.10)
    assert [r.cik for r in retired] == [20]
    assert [r.cik for r in kept] == list(range(1, 20))


def test_retire_absent_issuers_refuses_above_safety_bound() -> None:
    records = _pool(20)
    kept, retired = retire_absent_issuers(records, set(range(1, 17)), max_absent_fraction=0.10)
    assert retired == [] and kept == records


def test_retire_absent_issuers_refuses_on_empty_map() -> None:
    records = _pool(5)
    assert retire_absent_issuers(records, set(), max_absent_fraction=0.10) == (records, [])


def test_retire_absent_issuers_at_exact_bound_retires() -> None:
    kept, retired = retire_absent_issuers(_pool(10), set(range(1, 10)), max_absent_fraction=0.10)
    assert len(retired) == 1 and len(kept) == 9


def test_retire_absent_issuers_empty_pool() -> None:
    assert retire_absent_issuers([], {1}, max_absent_fraction=0.10) == ([], [])


def test_edgar_current_ciks_is_every_cik_in_the_map() -> None:
    tickers = {
        "0": {"cik_str": 70858, "ticker": "BAC", "title": "Bank of America"},
        "1": {"cik_str": 70858, "ticker": "BAC-PO", "title": "Bank of America"},
        "2": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."},
    }
    source = SecEdgarFundamentalsSource(
        user_agent="QuantForge-research-bot", fetcher=lambda url: tickers
    )
    assert source.current_ciks() == {70858, 320193}


# --- consolidate_fundamentals.py wiring ---


def _write(path: Path, records: list[FundamentalRecord]) -> None:
    path.write_text(json.dumps([r.model_dump(mode="json") for r in records]))


def _run(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, current: Any, *extra: str
) -> tuple[Path, Path]:
    script = importlib.import_module("scripts.consolidate_fundamentals")
    shards = tmp_path / "shards"
    shards.mkdir()
    _write(shards / "fundamentals_shard_0.json", [_record("S1", 1)])
    pool = tmp_path / "pool.json"
    _write(pool, _pool(20))
    retired = tmp_path / "retired.json"
    monkeypatch.setattr(
        script,
        "SecEdgarFundamentalsSource",
        lambda **kwargs: SimpleNamespace(current_ciks=current),
    )
    args = [str(shards), str(pool), *[a.replace("RETIRED", str(retired)) for a in extra]]
    monkeypatch.setattr(script.sys, "argv", ["consolidate_fundamentals", *args])
    script.main()
    return pool, retired


def test_consolidate_moves_absent_rows_to_retired_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    pool, retired = _run(monkeypatch, tmp_path, lambda: set(range(1, 20)), "RETIRED")
    assert sorted(r["cik"] for r in json.loads(pool.read_text())) == list(range(1, 20))
    entries = json.loads(retired.read_text())
    assert [e["record"]["cik"] for e in entries] == [20]
    assert set(entries[0]) == {"retired_on", "record"}


def test_consolidate_appends_to_existing_retired_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    prior = [{"retired_on": "2026-01-01", "record": {"cik": 999}}]
    (tmp_path / "retired.json").write_text(json.dumps(prior))
    _, retired = _run(monkeypatch, tmp_path, lambda: set(range(1, 20)), "RETIRED")
    entries = json.loads(retired.read_text())
    assert entries[0] == prior[0] and entries[1]["record"]["cik"] == 20


def test_consolidate_skips_retirement_when_map_fetch_fails(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def boom() -> set[int]:
        raise OSError("SEC unreachable")

    pool, retired = _run(monkeypatch, tmp_path, boom, "RETIRED")
    assert len(json.loads(pool.read_text())) == 20
    assert not retired.exists()


def test_consolidate_without_retired_path_never_calls_sec(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def forbidden() -> set[int]:
        raise AssertionError("SEC must not be called without a retired path")

    pool, _ = _run(monkeypatch, tmp_path, forbidden)
    assert len(json.loads(pool.read_text())) == 20


def _consolidate(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, current: set[int], shard: list[int]
) -> str:
    script = importlib.import_module("scripts.consolidate_fundamentals")
    shards = tmp_path / "shards"
    shards.mkdir(exist_ok=True)
    _write(shards / "fundamentals_shard_0.json", [_record(f"S{c}", c) for c in shard])
    monkeypatch.setattr(
        script,
        "SecEdgarFundamentalsSource",
        lambda **kwargs: SimpleNamespace(current_ciks=lambda: current),
    )
    pool, retired = tmp_path / "pool.json", tmp_path / "retired.json"
    monkeypatch.setattr(
        script.sys, "argv", ["consolidate_fundamentals", str(shards), str(pool), str(retired)]
    )
    script.main()
    return retired.read_text() if retired.exists() else ""


def test_consolidate_is_idempotent_for_an_unchanged_map(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write(tmp_path / "pool.json", _pool(20))
    first = _consolidate(monkeypatch, tmp_path, set(range(1, 20)), [1])
    capsys.readouterr()
    second = _consolidate(monkeypatch, tmp_path, set(range(1, 20)), [1])
    assert first == second
    assert "nothing retired" in capsys.readouterr().out


def test_reappearing_issuer_returns_then_is_retired_again_as_new_history(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _write(tmp_path / "pool.json", _pool(20))
    _consolidate(monkeypatch, tmp_path, set(range(1, 20)), [1])
    # CIK 20 reappears in SEC's map and is swept back in.
    _consolidate(monkeypatch, tmp_path, set(range(1, 21)), [20])
    assert 20 in {r["cik"] for r in json.loads((tmp_path / "pool.json").read_text())}
    # ...then leaves again: a second retired entry is appended, the first is kept.
    final = _consolidate(monkeypatch, tmp_path, set(range(1, 20)), [1])
    assert [e["record"]["cik"] for e in json.loads(final)] == [20, 20]


def test_consolidate_survives_non_oserror_fetch_failure(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def malformed() -> set[int]:
        raise TypeError("ticker map had the wrong shape")

    pool, retired = _run(monkeypatch, tmp_path, malformed, "RETIRED")
    assert len(json.loads(pool.read_text())) == 20
    assert not retired.exists()
