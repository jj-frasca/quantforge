import contextlib
import hashlib
import importlib.util
import io
import json
import socket
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError

import numpy as np
import pandas as pd
from pytest import MonkeyPatch
from scripts import shard_hunt as candidate

from app.data.fundamentals import FundamentalSnapshot
from app.data.models import DataQualityReport
from app.research.dataset import ResearchDataset
from app.research.lab import universe

root = Path(tempfile.mkdtemp(prefix="qf-f384-review-"))
parentpath = root / "parent.py"
parentpath.write_bytes(
    subprocess.check_output(["git", "show", "fb8c40495:backend/scripts/shard_hunt.py"])
)
spec = importlib.util.spec_from_file_location("parent_shard", parentpath)
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)


class Clock(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 15, 18, tzinfo=UTC)


base = [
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
cache = {}
datasets = {}
original_search = universe.run_search
runs = []


def denied(*a, **k):
    raise AssertionError("network forbidden")


for low in [False, True]:
    pair = []
    for _label, mod in [("parent", parent), ("candidate", candidate)]:
        mp = MonkeyPatch()
        calls = []
        searched = []
        searchargs = []
        symbols = base + ([f"PRICE{i}" for i in range(40)] if low else [])
        source = root / "universe"
        source.write_text("\n".join([*symbols, "PASS"]) + "\n")
        outpath = root / "out.json"
        if outpath.exists():
            outpath.unlink()
        mp.setattr(socket.socket, "connect", denied)
        mp.setattr(socket, "create_connection", denied)
        mp.setattr(sys, "argv", ["shard", "0", "1", str(source), str(outpath)])
        mp.setattr(mod, "POOL", root / "prior")
        mp.setattr(mod, "datetime", Clock)
        mp.setattr(mod, "current_git_revision", lambda: "a" * 40)
        mp.setattr(mod, "STRATEGY_CATALOG", candidate.STRATEGY_CATALOG[:1])

        def dataset(adapter, symbol, start, end, **kwargs):
            if symbol.startswith("PRICE"):
                raise OSError("PRIVATE")
            if symbol not in datasets:
                n = 600
                frame = pd.DataFrame(
                    {"close": 100 + np.arange(n) / 100 + np.sin(np.arange(n) / 8)},
                    index=pd.bdate_range("2020-01-02", periods=n, tz="UTC"),
                )
                datasets[symbol] = ResearchDataset(
                    frame=frame,
                    quality_report=DataQualityReport(
                        symbol=symbol, source="yfinance", checked_at=Clock.now()
                    ),
                    source="yfinance",
                    adapter_version="synthetic",
                    start=start,
                    end=end,
                    git_commit_hash=kwargs["git_commit_hash"],
                )
            return datasets[symbol]

        def fetch(self, symbol, calls=calls):
            calls.append(symbol)
            if symbol in {"HTTPA", "HTTPB"}:
                raise HTTPError(
                    "https://invalid.example",
                    403 if symbol == "HTTPA" else 429,
                    "PRIVATE",
                    None,
                    None,
                )
            if symbol == "TIMEOUT":
                raise TimeoutError("PRIVATE")
            if symbol == "JSON":
                raise json.JSONDecodeError("PRIVATE", "", 0)
            if symbol == "CIK":
                raise ValueError("PRIVATE")
            if symbol == "NONE":
                return None
            return FundamentalSnapshot(
                symbol=symbol,
                cik=1,
                entity_name="PRIVATE",
                fiscal_year=2025,
                form="10-K",
                accession_number="synthetic",
                source_url="https://invalid.example",
                revenue=float("nan") if symbol == "INVALID" else 100.0,
                revenue_growth_yoy=0.1,
                net_margin=-0.1 if symbol == "FAIL" else 0.1,
            )

        def search(
            frame, symbol, names, *, searched=searched, searchargs=searchargs, **kwargs
        ):
            searched.append(symbol)
            searchargs.append(
                (
                    symbol,
                    names,
                    {
                        k: (v.model_dump() if hasattr(v, "model_dump") else v)
                        for k, v in kwargs.items()
                    },
                )
            )
            if symbol == "SEARCH":
                raise ValueError("PRIVATE")
            if symbol not in cache:
                cache[symbol] = original_search(frame, symbol, names, **kwargs)
            return cache[symbol]

        mp.setattr(mod, "fetch_research_dataset", dataset)
        mp.setattr(mod.SecEdgarFundamentalsSource, "fetch", fetch)
        mp.setattr(universe, "run_search", search)
        stdout = io.StringIO()
        stderr = io.StringIO()
        exitcode = 0
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                mod.main()
            except SystemExit as e:
                exitcode = e.code
        pair.append(
            {
                "stdout": stdout.getvalue(),
                "stderr": stderr.getvalue(),
                "exit": exitcode,
                "bytes": outpath.read_bytes().hex(),
                "calls": calls,
                "searched": searched,
                "args": searchargs,
            }
        )
        mp.undo()
    p, c = pair
    coverage = [
        line
        for line in c["stdout"].splitlines(keepends=True)
        if line.startswith("Fundamentals coverage:")
    ]
    assert len(coverage) == 1
    c["stdout"] = c["stdout"].replace(coverage[0], "")
    assert c == p, [(k, p[k], c[k]) for k in p if p[k] != c[k]]
    assert p["exit"] == int(low)
    runs.append(
        {
            "low_yield": low,
            "identical": True,
            "provider_calls": len(p["calls"]),
            "search_calls": len(p["searched"]),
            "experiment_bytes_sha256": hashlib.sha256(
                bytes.fromhex(p["bytes"])
            ).hexdigest(),
            "coverage": coverage[0].strip(),
        }
    )
receipt = {
    "parent": "fb8c40495",
    "candidate_script_sha256": hashlib.sha256(
        Path(candidate.__file__).read_bytes()
    ).hexdigest(),
    "cases": runs,
    "network": "denied",
    "fixture_actual_searches": len(cache),
}
(root / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps({"root": str(root), "receipt": receipt}, indent=2))
