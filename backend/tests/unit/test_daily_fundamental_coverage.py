"""Discovery coverage receipts use invented inputs; no provider or study runs."""

import json
import socket
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError

import numpy as np
import pandas as pd
import pytest
from scripts import shard_hunt

from app.data.fundamentals import FundamentalSnapshot
from app.data.models import DataQualityReport
from app.research.dataset import ResearchDataset
from app.research.lab import universe


@pytest.mark.parametrize("low_yield", [False, True])
def test_main_accounts_terminal_fundamental_coverage(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    low_yield: bool,
) -> None:
    def denied(*args, **kwargs):
        pytest.fail("network is forbidden")

    monkeypatch.setattr(socket.socket, "connect", denied)
    monkeypatch.setattr(socket, "create_connection", denied)
    symbols = [
        "PASS",
        "FAIL",
        "HTTPA",
        "HTTPB",
        "TIMEOUT",
        "JSON",
        "CIK",
        "INVALID",
        "NONE",
        "SEARCH",
        "PRICE",
    ]
    if low_yield:
        symbols += [f"PRICE{i}" for i in range(40)]
    source = tmp_path / "universe"
    source.write_text("\n".join([*symbols, "PASS"]) + "\n")
    output = tmp_path / "pool.json"
    monkeypatch.setattr(sys, "argv", ["shard_hunt", "0", "1", str(source), str(output)])
    monkeypatch.setattr(shard_hunt, "POOL", tmp_path / "prior")
    monkeypatch.setattr(shard_hunt, "STRATEGY_CATALOG", shard_hunt.STRATEGY_CATALOG[:1])
    monkeypatch.setattr(shard_hunt, "current_git_revision", lambda: "a" * 40)
    calls = []
    payload = "SYNTHETIC_PRIVATE_PAYLOAD"

    def dataset(adapter, symbol, start, end, **kwargs):
        if symbol.startswith("PRICE"):
            raise OSError(payload)
        n = 600
        frame = pd.DataFrame(
            {"close": 100 + np.arange(n) / 100 + np.sin(np.arange(n) / 8)},
            index=pd.bdate_range("2020-01-02", periods=n, tz="UTC"),
        )
        return ResearchDataset(
            frame=frame,
            quality_report=DataQualityReport(
                symbol=symbol, source="yfinance", checked_at=datetime(2026, 1, 1, tzinfo=UTC)
            ),
            source="yfinance",
            adapter_version="synthetic",
            start=start,
            end=end,
            git_commit_hash=kwargs["git_commit_hash"],
        )

    def fetch(self, symbol):
        calls.append(symbol)
        if symbol in {"HTTPA", "HTTPB"}:
            raise HTTPError(
                "https://invalid.example", 403 if symbol == "HTTPA" else 429, payload, None, None
            )
        if symbol == "TIMEOUT":
            raise TimeoutError(payload)
        if symbol == "JSON":
            raise json.JSONDecodeError(payload, "", 0)
        if symbol == "CIK":
            raise ValueError(payload)
        if symbol == "NONE":
            return None
        values = {
            "symbol": symbol,
            "cik": 1,
            "entity_name": payload,
            "fiscal_year": 2025,
            "form": "10-K",
            "accession_number": "synthetic",
            "source_url": "https://invalid.example",
            "revenue": 100.0,
            "revenue_growth_yoy": 0.1,
            "net_margin": -0.1 if symbol == "FAIL" else 0.1,
        }
        if symbol == "INVALID":
            values["revenue"] = float("nan")
        return FundamentalSnapshot(**values)

    monkeypatch.setattr(shard_hunt, "fetch_research_dataset", dataset)
    monkeypatch.setattr(shard_hunt.SecEdgarFundamentalsSource, "fetch", fetch)
    original_search = universe.run_search
    searched = []

    def search(frame, symbol, names, **kwargs):
        searched.append(symbol)
        if symbol == "SEARCH":
            raise ValueError(payload)
        return original_search(frame, symbol, names, **kwargs)

    monkeypatch.setattr(universe, "run_search", search)
    if low_yield:
        with pytest.raises(SystemExit) as stopped:
            shard_hunt.main()
        assert stopped.value.code == 1
    else:
        shard_hunt.main()
    out, err = capsys.readouterr()
    line = next(
        (line for line in out.splitlines() if line.startswith("Fundamentals coverage:")), ""
    )
    assert line, "main must emit an exhaustive fundamentals coverage receipt"
    assert payload not in line
    counts = dict(item.split("=") for item in line.split(": ", 1)[1].split(", "))
    expected = {
        "requested_unique": len(symbols),
        "provider_invocations": 10,
        "returned_experiments": 8,
        "screened_pass": 1,
        "screened_fail": 1,
        "independently_verified_inapplicable": 0,
        "unavailable": 3,
        "unknown": 5,
        "not_reached": 41 if low_yield else 1,
    }
    assert {key: int(value) for key, value in counts.items()} == expected
    assert len(calls) == len(set(calls)) == 10
    assert set(searched) == set(symbols) - {s for s in symbols if s.startswith("PRICE")} - {
        "INVALID"
    }
    rows = json.loads(output.read_text())
    assert len(rows) == 8
    assert {row["symbol"] for row in rows} == {
        "PASS",
        "FAIL",
        "HTTPA",
        "HTTPB",
        "TIMEOUT",
        "JSON",
        "CIK",
        "NONE",
    }
    assert all(row["lifetime_trials"] > 0 for row in rows)
    assert ("FAILED: yield" in err) == low_yield
