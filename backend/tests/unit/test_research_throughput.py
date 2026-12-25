"""Throughput receipts separate new ideas from repeated tests (ADR-498)."""

import gzip
import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts.research_throughput import main

from app.research.cross_sectional.pieces import PiecedCrossSectionalStore, PoolIntegrityError
from app.research.cross_sectional.search import CrossSectionalExperiment
from app.research.lab.gate import GateConfig
from app.research.lab.throughput import (
    PaperBook,
    build_receipt,
    panel_record,
    render,
    symbol_record,
)

GATE = {
    "passed": False,
    "dsr_ok": False,
    "pbo_ok": True,
    "stability_ok": True,
    "mintrl_ok": False,
    "holdout_ok": True,
    "beats_buy_and_hold_ok": True,
    "holdout_sharpe": 0.3,
    "holdout_n_bars": 500,
}


def _raw(
    experiment_id: str,
    symbol: str = "AAA",
    *,
    trials: list[tuple[str, dict[str, float], int]] | None = None,
    lifetime: int = 10,
    graduate: bool = False,
    config: str = "v1",
) -> dict[str, Any]:
    chosen = trials if trials is not None else [("rsi", {"window": 2}, 10)]
    return {
        "experiment_id": experiment_id,
        "symbol": symbol,
        "created_at": "2026-12-24T15:00:00Z",
        "trials": [
            {"strategy_name": n, "parameters": p, "n_evaluated_configs": c} for n, p, c in chosen
        ],
        "lifetime_trials": lifetime,
        "best_strategy_name": chosen[0][0],
        "best_gate_result": {k: True for k in GATE if k.endswith("ok")}
        | {"passed": True, "holdout_sharpe": 0.3, "holdout_n_bars": 500}
        if graduate
        else GATE,
        "graduate": {
            "strategy_name": chosen[0][0],
            "parameters": chosen[0][1],
            "holdout_sharpe": 0.3,
            "holdout_n_bars": 500,
        }
        if graduate
        else None,
        "search_config_version": config,
        "manifest": {
            "git_commit_hash": "a" * 40,
            "data_source": "yfinance",
            "end_date": "2026-12-24",
        },
    }


def _receipt(old: list[dict[str, Any]], new: list[dict[str, Any]], **kwargs: Any) -> Any:
    return build_receipt(
        lane="symbol",
        commit="c" * 40,
        parent="p" * 40,
        prior=[symbol_record(r) for r in old],
        current=[symbol_record(r) for r in new],
        requested=kwargs.get("requested"),
        book=kwargs.get("book"),
    )


def test_a_repeated_setting_is_an_experiment_but_not_a_new_idea() -> None:
    old = _raw("1", lifetime=10)
    receipt = _receipt([old], [old, _raw("2", lifetime=20)])
    assert receipt.experiments == 1
    assert receipt.new_strategy_families == []
    assert receipt.finalist_rows == 1
    assert receipt.finalists_seen_before == 1
    assert receipt.settings_tested == 10
    assert receipt.lifetime_trials_added == 10
    assert receipt.experiments_with_known_search == 1


def test_a_new_family_is_named_once_however_many_symbols_test_it() -> None:
    old = [_raw("1"), _raw("2", "BBB")]
    fresh = [("macd", {"fast": 3}, 5)]
    new = [
        *old,
        _raw("3", trials=fresh, lifetime=15),
        _raw("4", "BBB", trials=fresh, lifetime=15, config="v2"),
    ]
    receipt = _receipt(old, new)
    assert receipt.new_strategy_families == ["macd"]
    assert receipt.finalists_seen_before == 0
    assert receipt.experiments_with_known_search == 1


def test_a_setting_seen_only_for_another_symbol_is_not_a_repeat() -> None:
    receipt = _receipt([_raw("1", "BBB")], [_raw("1", "BBB"), _raw("2", "AAA")])
    assert receipt.finalists_seen_before == 0


def test_searches_without_a_fingerprint_are_never_called_the_same() -> None:
    old = _raw("1", config="legacy-unspecified")
    receipt = _receipt([old], [old, _raw("2", config="legacy-unspecified")])
    assert receipt.experiments_with_known_search == 0


def test_missing_symbols_and_failed_checks_are_listed() -> None:
    receipt = _receipt([], [_raw("1")], requested=["AAA", "BBB", "BBB"])
    assert receipt.symbols_requested == 2
    assert receipt.symbols_without_result == ["BBB"]
    assert receipt.failed_checks == {
        "deflated Sharpe": 1,
        "chance of overfitting": 0,
        "stable settings": 0,
        "long enough record": 1,
        "holdout above zero": 0,
        "beats holding the same asset": 0,
    }
    assert receipt.rejected == 1


def test_a_repeat_graduate_shows_its_closed_paper_position() -> None:
    old = _raw("1", graduate=True)
    book = PaperBook.model_validate(
        {
            "positions": [
                {
                    "symbol": "AAA",
                    "strategy_name": "rsi",
                    "status": "closed",
                    "frozen_at": "2026-08-30T00:00:00Z",
                    "score": {"as_of": "2026-12-07T05:00:00Z"},
                },
                {
                    "symbol": "BBB",
                    "strategy_name": "rsi",
                    "status": "open",
                    "frozen_at": "2026-08-01T00:00:00Z",
                    "score": None,
                },
            ]
        }
    )
    new = [old, _raw("2", graduate=True), _raw("3", "CCC", graduate=True)]
    receipt = _receipt([old], new, book=book)
    first, second = receipt.graduates
    assert (first.scope, first.repeat, first.paper_status) == ("AAA", True, "closed")
    assert (second.scope, second.repeat, second.paper_status) == ("CCC", False, "not in the book")
    assert (receipt.paper_open, receipt.paper_closed) == (1, 1)
    assert receipt.paper_last_scored_bar == "2026-12-07"
    assert receipt.paper_last_admission == "2026-08-30"
    assert "Paper book" in render(receipt)


def test_a_failed_gate_and_a_vetoed_pass_are_both_rejections() -> None:
    vetoed = _raw("1", graduate=True)
    vetoed["graduate"] = None
    receipt = _receipt([], [vetoed, _raw("2", "BBB")])
    assert receipt.rejected == 2
    assert receipt.passed_gate_then_vetoed == 1


def test_no_new_experiment_is_refused() -> None:
    with pytest.raises(ValueError, match="adds no experiment"):
        _receipt([_raw("1")], [_raw("1")])


def test_a_panel_is_identified_by_its_members_and_weighting() -> None:
    raw = _raw("1")
    del raw["symbol"], raw["search_config_version"], raw["manifest"]
    raw |= {
        "universe_symbols": ["BBB", "AAA"],
        "weighting": "long_short",
        "panel_manifest": {
            "git_commit_hash": "a" * 40,
            "components": [{"data_source": "yfinance", "end_date": "2026-12-23"}],
        },
    }
    record = panel_record(raw)
    assert record.scope == panel_record(raw | {"universe_symbols": ["AAA", "BBB"]}).scope
    assert record.scope != panel_record(raw | {"weighting": "long_only"}).scope
    assert record.scope != panel_record(raw | {"universe_symbols": ["AAA", "CCC"]}).scope
    assert record.data_sources == {"yfinance"}
    assert record.search_version == panel_record(raw | {"lifetime_trials": 99}).search_version
    assert panel_record(raw | {"panel_manifest": None}).data_sources == set()


@given(st.lists(st.integers(1, 9), min_size=1, max_size=6), st.integers(0, 6))
def test_repeats_never_exceed_finalists_and_settings_sum(counts: list[int], repeats: int) -> None:
    trials = [(f"s{i}", {"w": float(i)}, c) for i, c in enumerate(counts)]
    old = [_raw("1", trials=trials[:repeats], lifetime=5)] if repeats else []
    new = [*old, _raw("2", trials=trials, lifetime=5 + sum(counts))]
    receipt = _receipt(old, new)
    assert receipt.settings_tested == sum(counts)
    assert receipt.finalists_seen_before == min(repeats, len(counts))
    assert receipt.finalists_seen_before <= receipt.finalist_rows


def _git(repo: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@localhost", "-c", "commit.gpgsign=false"]
    done = subprocess.run(
        ["git", "-C", str(repo), *identity, *args], check=True, capture_output=True, text=True
    )
    return done.stdout.strip()


def _commit(repo: Path, files: dict[str, Any]) -> str:
    for name, content in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content))
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "x")
    return _git(repo, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    _commit(
        tmp_path,
        {
            "data/research_pool/AAA.json": [_raw("1")],
            "data/universes/discovery.txt": "# names\nAAA\nBBB\n",
            "data/paper_portfolio.json": [],
        },
    )
    return tmp_path


def test_the_script_reads_the_commit_and_not_the_working_copy(repo: Path) -> None:
    commit = _commit(repo, {"data/research_pool/AAA.json": [_raw("1"), _raw("2", lifetime=20)]})
    (repo / "data/research_pool/AAA.json").write_text("not json")
    out = repo / "out"
    main([commit, "--repo", str(repo), "--out", str(out)])
    (saved,) = out.glob("*.json")
    receipt = json.loads(saved.read_text())
    assert receipt["commit"] == commit
    assert receipt["experiments"] == 1
    assert receipt["symbols_without_result"] == ["BBB"]


def test_the_script_refuses_a_commit_that_is_not_one_hunt(repo: Path) -> None:
    other = _commit(repo, {"readme.md": "x"})
    with pytest.raises(SystemExit, match="exactly one hunt"):
        main([other, "--repo", str(repo)])
    both = _commit(
        repo,
        {"data/research_pool/AAA.json": [_raw("9")], "data/cross_sectional_pool.json": []},
    )
    with pytest.raises(SystemExit, match="exactly one hunt"):
        main([both, "--repo", str(repo)])


def _hunt(repo: Path, lifetime: int) -> str:
    experiment = CrossSectionalExperiment(
        universe_symbols=["A", "B"],
        strategy_names=["xs_momentum"],
        gate_config=GateConfig(),
        trials=[],
        lifetime_trials=lifetime,
    )
    PiecedCrossSectionalStore(repo / "data/cross_sectional_pool.json").add(experiment)
    return _commit(repo, {})


def _panel_receipts(repo: Path, commit: str) -> list[Path]:
    main([commit, "--repo", str(repo), "--out", str(repo.parent / "out")])
    return sorted((repo.parent / "out").glob("*-panel-*.json"))


@pytest.fixture
def panel_repo(repo: Path) -> Path:
    _commit(repo, {"data/cross_sectional_pool.json": []})
    _hunt(repo, 10)
    return repo


def test_a_panel_hunt_published_as_its_own_piece_is_read(panel_repo: Path) -> None:
    (saved,) = _panel_receipts(panel_repo, _hunt(panel_repo, 30))
    receipt = json.loads(saved.read_text())
    assert receipt["experiments"] == 1
    assert receipt["lifetime_trials_added"] == 20


@pytest.mark.parametrize("damage", ["no seal", "no manifest", "altered piece", "stray piece"])
def test_a_panel_pool_its_own_store_refuses_gives_no_receipt(panel_repo: Path, damage: str) -> None:
    _hunt(panel_repo, 30)
    folder = panel_repo / "data/cross_sectional_pool"
    piece = sorted(folder.glob("*.json.gz"))[-1]
    if damage == "no seal":
        folder.with_suffix(".frozen.json").unlink()
    elif damage == "no manifest":
        (folder / "manifest.json").unlink()
    elif damage == "altered piece":
        piece.write_bytes(gzip.compress(b"{}"))
    else:
        (folder / "00009-x.json.gz").write_bytes(piece.read_bytes())
    _git(panel_repo, "add", ".")
    _git(panel_repo, "commit", "-q", "--amend", "-m", "x")
    with pytest.raises(PoolIntegrityError):
        _panel_receipts(panel_repo, "HEAD")


def test_a_panel_pool_that_lost_an_earlier_hunt_gives_no_receipt(panel_repo: Path) -> None:
    earlier = _git(panel_repo, "rev-parse", "HEAD~1")
    _hunt(panel_repo, 20)
    _git(
        panel_repo,
        "rm",
        "-rq",
        "data/cross_sectional_pool",
        "data/cross_sectional_pool.frozen.json",
    )
    _git(panel_repo, "checkout", earlier, "--", "data/cross_sectional_pool.json")
    rewritten = _hunt(panel_repo, 30)
    with pytest.raises(PoolIntegrityError, match="does not start with"):
        _panel_receipts(panel_repo, rewritten)


def test_an_earlier_hunt_rewritten_under_its_own_id_gives_no_receipt(panel_repo: Path) -> None:
    folder = panel_repo / "data/cross_sectional_pool"
    (piece,) = folder.glob("*.json.gz")
    record = json.loads(gzip.decompress(piece.read_bytes()))
    raw = json.dumps(record | {"lifetime_trials": 1}).encode()
    piece.write_bytes(gzip.compress(raw))
    manifest = json.loads((folder / "manifest.json").read_text())
    manifest["pieces"][0] |= {"lifetime_trials": 1, "sha256": hashlib.sha256(raw).hexdigest()}
    (folder / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(PoolIntegrityError, match="does not start with"):
        _panel_receipts(panel_repo, _hunt(panel_repo, 30))
