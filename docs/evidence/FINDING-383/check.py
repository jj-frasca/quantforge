"""Offline exact-PR conformance; run with PYTHONPATH=backend backend/.venv/bin/python.

Uses only invented prices and isolated stores. No production file is modified.
"""

import contextlib
import hashlib
import importlib.util
import io
import json
import math
import socket
import subprocess
import tempfile
import urllib.request
from datetime import UTC, datetime, time
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pandas as pd
from app.data.normalizers.ohlcv import RawBar
from app.data.sources.alpaca import AlpacaDataAdapter
from app.data.sources.yfinance import YFinanceAdapter
from app.research.dataset import fetch_research_dataset
from app.research.lab.paper import (
    JsonFilePaperPortfolio,
    PaperPosition,
    evaluate_forward,
)

PARENT = "828637eeb3b951e092d2b0e8fc22e8d77173f24c"
HEAD = "ac451e2a4f11d4747fea2b641dd7620b796e7bde"
NY = ZoneInfo("America/New_York")
CASES = [
    ("winter", "2026-12-11T16:00:00Z", "2026-12-11T01:30:00Z", "2026-12-10"),
    ("summer", "2026-06-11T15:00:00Z", "2026-06-11T01:30:00Z", "2026-06-10"),
    ("spring_dst", "2026-03-08T15:00:00Z", "2026-03-08T01:30:00Z", "2026-03-06"),
    ("autumn_dst", "2026-11-01T15:00:00Z", "2026-11-01T01:30:00Z", "2026-10-30"),
    ("saturday", "2026-12-12T16:00:00Z", "2026-12-12T01:30:00Z", "2026-12-11"),
    ("early_close", "2026-11-27T19:00:00Z", "2026-11-27T01:30:00Z", "2026-11-25"),
]


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def load(revision):
    source = git("show", f"{revision}:backend/scripts/paper.py")
    with tempfile.TemporaryDirectory(prefix="qf-f383-script-") as tmp:
        target = Path(tmp) / "paper.py"
        target.write_text(source)
        spec = importlib.util.spec_from_file_location(
            "offline_paper_" + revision[:8], target
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module, hashlib.sha256(source.encode()).hexdigest()


def denied(*args, **kwargs):
    raise AssertionError("NETWORK FORBIDDEN")


def midnight(value):
    return datetime.combine(value, time(), tzinfo=NY).astimezone(UTC)


def raw_rows(completed, partial_date):
    labels = pd.bdate_range(end=completed, periods=60)
    rows = []
    for i, label in enumerate(labels):
        close = 100 * 1.001**i * (1 + 0.01 * math.sin(i))
        rows.append(
            RawBar(
                timestamp=midnight(label.date()),
                open=close,
                high=close * 1.01,
                low=close * 0.99,
                close=close,
                adj_close=close,
                volume=1000,
            )
        )
    rows.append(
        RawBar(
            timestamp=midnight(partial_date),
            open=200,
            high=202,
            low=198,
            close=200,
            adj_close=200,
            volume=1000,
        )
    )
    return rows


def adapter_for(kind, rows, calls, fail_second):
    def fetch(symbol, start, end):
        calls.append((symbol, start, end))
        if fail_second and symbol == "QATWO":
            raise OSError("injected unavailable source")
        if kind == "yf_honors_end":
            return [row for row in rows if start <= row.timestamp < end]
        return rows

    if kind.startswith("yf"):
        return YFinanceAdapter(downloader=fetch)

    def alpaca(symbol, start, end):
        return [
            {
                "t": row.timestamp.isoformat(),
                "o": row.open,
                "h": row.high,
                "l": row.low,
                "c": row.close,
                "v": row.volume,
            }
            for row in fetch(symbol, start, end)
        ]

    return AlpacaDataAdapter("INERT", "INERT", fetcher=alpaca)


def economics(position):
    result = position.model_dump(mode="json")
    if result["score"]:
        result["score"].pop("evidence")
    result.pop("closed_at")
    return result


def execute(module, revision, now, kind, rows, initial):
    calls, datasets = [], []
    adapter = adapter_for(kind, rows, calls, True)
    with tempfile.TemporaryDirectory(prefix="qf-f383-") as tmp:
        target = Path(tmp) / "book.json"
        store = JsonFilePaperPortfolio(target)
        store.save(initial)
        original = target.read_bytes()

        def observed(*args, **kwargs):
            dataset = fetch_research_dataset(*args, **kwargs)
            datasets.append(dataset)
            return dataset

        with contextlib.ExitStack() as stack:
            clock = stack.enter_context(
                patch.object(module, "datetime", wraps=datetime)
            )
            clock.now.return_value = now
            qclock = stack.enter_context(
                patch("app.data.quality.engine.datetime", wraps=datetime)
            )
            qclock.now.return_value = now
            stack.enter_context(patch.object(module, "PORTFOLIO", target))
            stack.enter_context(patch.object(module, "POOL", Path(tmp) / "empty-pool"))
            stack.enter_context(
                patch.object(module, "build_data_adapter", return_value=adapter)
            )
            stack.enter_context(patch.object(module, "get_settings", return_value=None))
            stack.enter_context(
                patch.object(module, "current_git_revision", return_value=revision)
            )
            stack.enter_context(
                patch.object(module, "RECENT_HISTORY_START", rows[0].timestamp)
            )
            stack.enter_context(
                patch.object(module, "fetch_research_dataset", side_effect=observed)
            )
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            module.main()
        saved = store.positions()
        assert len(saved) == 2
        assert saved[1].model_dump(mode="json") == initial[1].model_dump(mode="json")
        return saved, calls, datasets, target.read_bytes() == original


def main():
    parent, parent_hash = load(PARENT)
    candidate, candidate_hash = load(HEAD)
    assert set(git("diff", "--name-only", PARENT, HEAD).splitlines()) == {
        ".claude/context/backtesting-spec.md",
        "backend/scripts/paper.py",
        "backend/tests/unit/test_paper_launch_cutoff.py",
        "docs/adr/ADR-463-paper-accrual-completed-session-cutoff.md",
    }
    results = []
    with contextlib.ExitStack() as guard:
        guard.enter_context(
            patch.object(socket, "create_connection", side_effect=denied)
        )
        guard.enter_context(patch.object(socket.socket, "connect", side_effect=denied))
        guard.enter_context(patch.object(urllib.request, "urlopen", side_effect=denied))
        for name, late_text, ontime_text, completed in CASES:
            late, ontime = map(datetime.fromisoformat, (late_text, ontime_text))
            rows = raw_rows(completed, late.astimezone(NY).date())
            expected = midnight(late.astimezone(NY).date())
            assert candidate.completed_session_cutoff(late) == expected
            for freeze_index in (45, 20):
                initial = []
                for symbol in ("QAONE", "QATWO"):
                    p = PaperPosition(
                        symbol=symbol,
                        strategy_name="sma",
                        parameters={"fast": 2, "slow": 5},
                        frozen_at=rows[freeze_index].timestamp,
                    )
                    seed = fetch_research_dataset(
                        adapter_for("alpaca", rows[:58], [], False),
                        symbol,
                        rows[0].timestamp,
                        rows[58].timestamp,
                        git_commit_hash=PARENT,
                    )
                    payload = p.model_dump()
                    payload["score"] = evaluate_forward(p, seed)
                    initial.append(PaperPosition.model_validate(payload))
                # Explicit red control: the deployed parent cannot advance at these late times.
                skipped, calls, data, unchanged = execute(
                    parent, PARENT, late, "alpaca", rows, initial
                )
                assert not calls and not data and unchanged
                assert skipped[0].score.as_of < rows[-2].timestamp
                for kind in ("alpaca", "yf_honors_end", "yf_overdelivery"):
                    old, _, _, _ = execute(parent, PARENT, ontime, kind, rows, initial)
                    current, calls, data, unchanged = execute(
                        candidate, HEAD, late, kind, rows, initial
                    )
                    on_candidate, _, _, _ = execute(
                        candidate, HEAD, ontime, kind, rows, initial
                    )
                    assert [p.model_dump(mode="json") for p in old] == [
                        p.model_dump(mode="json") for p in on_candidate
                    ] or all(
                        economics(a) == economics(b) for a, b in zip(old, on_candidate)
                    )
                    assert [c[0] for c in calls] == ["QAONE", "QATWO"]
                    assert all(c[2] == expected for c in calls)
                    assert all(
                        economics(a) == economics(b) for a, b in zip(old, current)
                    )
                    for before, after in zip(initial, current):
                        assert (
                            after.symbol,
                            after.strategy_name,
                            after.parameters,
                            after.frozen_at,
                            after.survives_universe_deflation,
                            after.universe_deflation_bar,
                            after.universe_n_symbols,
                        ) == (
                            before.symbol,
                            before.strategy_name,
                            before.parameters,
                            before.frozen_at,
                            before.survives_universe_deflation,
                            before.universe_deflation_bar,
                            before.universe_n_symbols,
                        )
                    if kind == "yf_overdelivery":
                        assert not data and unchanged
                        assert current == initial
                    else:
                        assert len(data) == 1 and not unchanged
                        assert data[0].frame.index[-1] == rows[-2].timestamp
                        assert data[0].frame.index[-1] < expected
                        assert current[0].score.as_of == rows[-2].timestamp
                        assert current[0].score.forward_bars == 59 - freeze_index
                        assert current[0].score.evidence.end == expected
                        assert current[0].score.evidence.git_commit_hash == HEAD
                        assert (
                            current[0].score.evidence.quality_report.checked_at == late
                        )
                        if current[0].status == "closed":
                            assert current[0].closed_at == late
                            assert old[0].closed_at == ontime
                    results.append(
                        {
                            "fixture": name,
                            "freeze_index": freeze_index,
                            "adapter": kind,
                            "result": "PASS",
                            "request_end": expected.isoformat(),
                            "scored_as_of": current[0].score.as_of.isoformat(),
                            "lifecycle": current[0].status,
                            "forward_bars": current[0].score.forward_bars,
                            "failed_source_row": "EXACT_CARRY_FORWARD",
                            "overdelivery_refused": kind == "yf_overdelivery",
                        }
                    )
    print(
        json.dumps(
            {
                "parent": PARENT,
                "candidate": HEAD,
                "parent_script_sha256": parent_hash,
                "candidate_script_sha256": candidate_hash,
                "hypothesis": "completed-history equivalence with partial bar excluded",
                "economic_trials": 0,
                "parent_late_skip_controls": 12,
                "cases": results,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
