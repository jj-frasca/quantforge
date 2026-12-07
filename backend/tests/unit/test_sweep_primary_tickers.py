"""ADR-434: the fundamental sweep walks one primary ticker per CIK, not every listed security."""

import importlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.data.fundamentals import FundamentalsHistory
from app.data.sources.edgar import SicClassification


def test_sweep_shards_primary_tickers_not_secondary_securities(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    sweep = importlib.import_module("scripts.fundamental_sweep")
    fetched: list[str] = []

    def fetch_history(symbol: str) -> FundamentalsHistory:
        fetched.append(symbol)
        return FundamentalsHistory(
            symbol=symbol,
            cik=1,
            entity_name="X",
            form="10-K",
            accession_number="a",
            source_url="u",
            years=(),
        )

    source = SimpleNamespace(
        all_tickers=lambda: ["BAC", "BAC-PO", "CHTR", "CHTRP"],
        primary_tickers=lambda: ["BAC", "CHTR"],
        fetch_history=fetch_history,
    )
    monkeypatch.setattr(sweep, "SecEdgarFundamentalsSource", lambda **kwargs: source)
    monkeypatch.setattr(sweep, "SplitAwareYFinanceAdapter", lambda **kwargs: object())
    monkeypatch.setattr(
        sweep,
        "_sic_classification",
        lambda edgar, symbol: SicClassification(code=None, description=None),
    )
    monkeypatch.setattr(sweep.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(sweep.sys, "argv", ["fundamental_sweep", "0", "1", str(tmp_path / "o")])
    sweep.main()
    assert fetched == ["BAC", "CHTR"]
