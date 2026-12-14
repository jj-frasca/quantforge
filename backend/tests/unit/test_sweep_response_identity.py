"""ADR-461: the sweep scores a company only when EDGAR's response names the CIK it requested."""

import importlib
import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
from app.data.sources.edgar import SecEdgarFundamentalsSource, SicClassification
from app.research.fundamentals.record import (
    FundamentalRecord,
    load_fundamentals_shard,
    merge_fundamental_records,
    retire_absent_issuers,
)

sweep = importlib.import_module("scripts.fundamental_sweep")

_MAP = {"AAA": 101, "ZERO": 102, "WRONG": 103, "EMPTY": 104, "BROKEN": 105}


def _history(symbol: str, cik: int, *, years: bool = True) -> FundamentalsHistory:
    annual = (
        AnnualFundamentals(
            fiscal_year=2025,
            period_end=date(2025, 12, 31),
            revenue=1000.0,
            eps=2.0,
            shares_diluted=100.0,
            free_cash_flow=300.0,
        ),
    )
    return FundamentalsHistory(
        symbol=symbol,
        cik=cik,
        entity_name=f"{symbol} Co",
        form="10-K",
        accession_number="a",
        source_url="u",
        years=annual if years else (),
    )


def test_identity_fault_accepts_matching_positive_cik() -> None:
    assert sweep._identity_fault(101, _history("AAA", 101)) is None


@pytest.mark.parametrize("response_cik", [0, -5])
def test_identity_fault_flags_missing_or_nonpositive_response_cik(response_cik: int) -> None:
    assert sweep._identity_fault(102, _history("ZERO", response_cik)) == "missing_or_zero"


def test_identity_fault_flags_mismatched_response_cik() -> None:
    assert sweep._identity_fault(103, _history("WRONG", 999)) == "mismatch"


def test_identity_fault_flags_nonpositive_requested_cik() -> None:
    assert sweep._identity_fault(0, _history("AAA", 0)) == "missing_or_zero"


def test_edgar_cik_for_returns_the_requested_map_cik() -> None:
    mapping = {"0": {"cik_str": 101, "ticker": "aaa"}, "1": {"cik_str": 102, "ticker": "ZERO"}}
    source = SecEdgarFundamentalsSource(user_agent="t", fetcher=lambda url: mapping)
    assert source.cik_for("aaa") == 101
    with pytest.raises(ValueError, match="no CIK"):
        source.cik_for("NOPE")


def _run_main(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> tuple[list[dict[str, Any]], list[str], list[str], str]:
    priced: list[str] = []
    classified: list[str] = []
    responses = {
        "AAA": _history("AAA", 101),
        "ZERO": _history("ZERO", 0),
        "WRONG": _history("WRONG", 999),
        "EMPTY": _history("EMPTY", 0, years=False),
    }

    def fetch_history(symbol: str) -> FundamentalsHistory:
        if symbol == "BROKEN":
            raise OSError("fetch fault")
        return responses[symbol]

    def cik_for(symbol: str) -> int:
        return _MAP[symbol]

    def join_prices(adapter: object, symbol: str, history: Any, now: Any) -> Any:
        priced.append(symbol)
        return history, 20.0

    def sic(edgar: object, symbol: str) -> SicClassification:
        classified.append(symbol)
        return SicClassification(code=None, description=None)

    source = SimpleNamespace(
        primary_tickers=lambda: sorted(_MAP), fetch_history=fetch_history, cik_for=cik_for
    )
    monkeypatch.setattr(sweep, "SecEdgarFundamentalsSource", lambda **kwargs: source)
    monkeypatch.setattr(sweep, "SplitAwareYFinanceAdapter", lambda **kwargs: object())
    monkeypatch.setattr(sweep, "_join_prices", join_prices)
    monkeypatch.setattr(sweep, "_sic_classification", sic)
    monkeypatch.setattr(sweep.time, "sleep", lambda seconds: None)
    out = tmp_path / "o"
    monkeypatch.setattr(sweep.sys, "argv", ["fundamental_sweep", "0", "1", str(out)])
    sweep.main()
    rows = json.loads((out / "fundamentals_shard_0.json").read_text())
    return rows, priced, classified, str(out / "fundamentals_shard_0.json")


def test_sweep_drops_identity_faults_before_pricing_and_scoring(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rows, priced, classified, _ = _run_main(monkeypatch, tmp_path)
    assert [(r["symbol"], r["cik"]) for r in rows] == [("AAA", 101)]
    assert priced == ["AAA"]
    assert classified == ["AAA"]
    summary = capsys.readouterr().out
    assert "identity faults: 2 (missing_or_zero 1, mismatch 1)" in summary
    assert "no annual facts: 1" in summary
    assert "1 error(s)" in summary


def test_identity_faults_cannot_merge_or_archive_as_issuers(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _, _, _, shard_path = _run_main(monkeypatch, tmp_path)
    incoming = load_fundamentals_shard(Path(shard_path))
    assert incoming is not None
    merged = merge_fundamental_records([], incoming)
    kept, retired = retire_absent_issuers(merged, set(_MAP.values()), max_absent_fraction=0.5)
    assert [r.cik for r in kept] == [101]
    assert retired == []


def test_legacy_zero_key_record_still_loads() -> None:
    record = sweep._score_record(_history("OLD", 0), 20.0, None, None, date(2026, 12, 13))
    reloaded = FundamentalRecord.model_validate(record.model_dump(mode="json"))
    assert reloaded.cik == 0
