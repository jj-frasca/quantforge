"""Only invented prices, experiments and pool files. No market or broker I/O."""

import json
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
import pandas as pd
import pytest
from scripts import consolidate_pool, shard_hunt
from tests.unit.test_pool_merge import _dated

from app.data.models import DataQualityReport
from app.data.sources.edgar import SecEdgarFundamentalsSource
from app.research.backtesting.engine import BacktestEngine, BacktestResult
from app.research.dataset import ResearchDataset
from app.research.lab.experiment import (
    Experiment,
    JsonFileExperimentStore,
    PartitionedExperimentStore,
)
from app.research.lab.search import run_search
from app.research.strategies.base import BaseStrategy
from app.research.strategies.catalog import STRATEGY_CATALOG


@pytest.mark.long(55)
@pytest.mark.parametrize(
    "refine,flat,full",
    [
        (False, False, False),
        (True, False, False),
        (True, True, False),
        (True, False, True),
    ],
)
def test_reuse_preserves_experiment_and_all_candidate_columns(
    refine: bool, flat: bool, full: bool
) -> None:
    rng = np.random.default_rng(419)
    names = [entry.name for entry in STRATEGY_CATALOG] if full else ["sma", "momentum"]
    n = 1300 if full else 700
    close = np.full(n, 100.0) if flat else 100 + rng.normal(0, 0.4, n).cumsum()
    frame = pd.DataFrame(
        {
            "close": close,
            "open": close - 0.12,
            "high": close + 1,
            "low": close - 1,
            "volume": rng.integers(1000, 10000, n),
        },
        index=pd.bdate_range("2000-01-03", periods=n, tz="UTC"),
    )
    original = BacktestEngine.run_strategy
    runs: Counter[int] = Counter()

    def observe(self: BacktestEngine, data: pd.DataFrame, strategy: BaseStrategy) -> BacktestResult:
        runs[len(data)] += 1
        return original(self, data, strategy)

    with patch.object(BacktestEngine, "run_strategy", observe):
        records = []
        for pilot in (False, True):
            runs.clear()
            exp = run_search(
                frame,
                "FICT",
                names,
                prior_trials=317,
                refine=refine,
                reuse_validation=pilot,
            )
            count = sum(t.n_evaluated_configs for t in exp.trials)
            # The tied lower-bound optimum has too few valid refinements.
            assert len(exp.trials) == len(names) + int(refine and not flat)
            if full:
                assert count == 200
            assert exp.lifetime_trials == count + 317
            # Full set of candidate columns, then exactly one finalist test.
            assert sorted(runs.values()) == [1, count if pilot else 2 * count]
            records.append(exp.model_dump(mode="json", exclude={"experiment_id", "created_at"}))
        assert records[0] == records[1]


def _row(symbol: str, day: int, slow: float, graduated: bool = False) -> Experiment:
    raw = _dated(symbol, day, lifetime=day + 10, graduated=graduated).model_dump()
    raw["n_bars"] = 700 + day
    params = {"slow": slow, "fast": 5.0}
    raw["trials"][0]["parameters"] = params
    if graduated:
        raw["graduate"]["parameters"] = params
    return Experiment.model_validate(raw)


def test_refresh_counts_unique_keys_and_preserves_prior(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pool = PartitionedExperimentStore(tmp_path / "prior")
    known = _dated("FICT", 1, graduated=True)
    old = _row("OTHR", 1, 30)
    pool.extend([known, old])
    first = JsonFileExperimentStore(tmp_path / "shards/one.json")
    second = JsonFileExperimentStore(tmp_path / "shards/two.json")
    repeat = _row("FICT", 2, 20.0, True)
    for e in [known, repeat, _row("FICT", 3, 20), _row("OTHR", 3, 30, True)]:
        first.add(e)
    for e in [repeat, _row("FICT", 4, 40, True), _row("THRD", 4, 30)]:
        second.add(e)
    monkeypatch.setattr(
        sys, "argv", ["consolidate", str(tmp_path / "shards"), str(tmp_path / "prior")]
    )
    consolidate_pool.main()
    result = json.loads(capsys.readouterr().out.splitlines()[0].split("pool ", 1)[1])
    assert result == {
        "run_dates_utc": "2026-01-02,2026-01-03,2026-01-04",
        "added_experiments_retained": 5,
        "evaluated_configs_recorded": 5,
        "finalist_rows": 5,
        "distinct_settings": 4,
        "within_batch_repeat_rows": 1,
        "settings_revisited": 2,
        "settings_absent_from_prior": 2,
        "symbol_families_absent_from_prior": 1,
        "symbols_with_more_input_bars": 1,
        "graduate_rows": 3,
        "distinct_graduate_settings": 3,
        "graduate_settings_revisited": 1,
        "first_graduate_settings": 2,
        "first_graduates_from_unseen_settings": 1,
        "first_graduate_symbol_families": 1,
        "ignored_replay_ids": 2,
    }
    assert known in pool.all() and old in pool.all()
    assert pool.trials_for_symbol("FICT") == 14
    before = {p: p.read_bytes() for p in (tmp_path / "prior").glob("*.json")}
    consolidate_pool.main()
    repeated = json.loads(capsys.readouterr().out.splitlines()[0].split("pool ", 1)[1])
    assert repeated["ignored_replay_ids"] == 7 and repeated["distinct_settings"] == 0
    assert before == {p: p.read_bytes() for p in (tmp_path / "prior").glob("*.json")}


@pytest.mark.parametrize("case", ["same_partition", "cross_partition", "identical", "unrelated"])
def test_duplicate_retained_id_refuses_before_any_write(
    case: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    prior, shards = tmp_path / "prior", tmp_path / "shards"
    high = _dated("AAA", 1, lifetime=38, graduated=True)
    other = "BBB" if case == "cross_partition" else "AAA"
    low = _dated(other, 2, lifetime=12).model_copy(update={"experiment_id": high.experiment_id})
    if case == "identical":
        low = high
    # Seed malformed partitions directly. The normal store merges IDs on write.
    for row in (high, low, _dated("DDD", 1, lifetime=8)):
        JsonFileExperimentStore(prior / f"{row.symbol}.json").add(row)
    incoming = JsonFileExperimentStore(shards / "one.json")
    if case != "unrelated":
        incoming.add(low)
    incoming.add(_dated("AAA" if case == "same_partition" else "CCC", 3, lifetime=14))
    monkeypatch.setattr(sys, "argv", ["consolidate", str(shards), str(prior)])

    def snapshot() -> dict[Path, bytes]:
        return {p.relative_to(prior): p.read_bytes() for p in prior.rglob("*") if p.is_file()}

    before = snapshot()
    with patch.object(
        PartitionedExperimentStore,
        "extend",
        autospec=True,
        side_effect=PartitionedExperimentStore.extend,
    ) as extend:
        with pytest.raises(ValueError, match="Duplicate retained"):
            consolidate_pool.main()
        extend.assert_not_called()
    assert snapshot() == before
    pool = PartitionedExperimentStore(prior)
    assert high in pool.all() and pool.trials_for_symbol("AAA") == 38


@pytest.mark.parametrize("in_prior", [True, False])
def test_conflicting_identity_cannot_overwrite_or_partially_publish(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, in_prior: bool
) -> None:
    pool = PartitionedExperimentStore(tmp_path / "prior")
    first = JsonFileExperimentStore(tmp_path / "shards/one.json")
    old = _row("FICT", 1, 20)
    (pool if in_prior else first).add(old)
    before = pool.all()
    first.add(_row("OTHR", 2, 40))
    first.add(_row("FICT", 3, 50).model_copy(update={"experiment_id": old.experiment_id}))
    monkeypatch.setattr(
        sys, "argv", ["consolidate", str(tmp_path / "shards"), str(tmp_path / "prior")]
    )
    with pytest.raises(ValueError, match="Conflicting"):
        consolidate_pool.main()
    assert pool.all() == before


def test_pilot_shard_gets_fresh_inputs_even_for_a_repeated_setting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    universe = tmp_path / "universe"
    universe.write_text("FICT\nfict\n")
    pool = PartitionedExperimentStore(tmp_path / "prior")
    inputs, screens = [], []
    monkeypatch.setenv("DISCOVERY_REUSE_VALIDATION", "1")
    monkeypatch.setattr(shard_hunt, "POOL", tmp_path / "prior")
    monkeypatch.setattr(shard_hunt, "STRATEGY_CATALOG", STRATEGY_CATALOG[:1])
    monkeypatch.setattr(shard_hunt, "current_git_revision", lambda: "a" * 40)

    def prices(
        adapter: object, symbol: str, start: datetime, end: datetime, **kwargs: str
    ) -> ResearchDataset:
        inputs.append(end)
        n = 600 + len(inputs)
        frame = pd.DataFrame(
            {"close": np.full(n, 100.0)},
            index=pd.bdate_range("2000-01-03", periods=n, tz="UTC"),
        )
        return ResearchDataset(
            frame=frame,
            source="yfinance",
            adapter_version="fixture",
            quality_report=DataQualityReport(symbol=symbol, source="yfinance", checked_at=end),
            start=start,
            end=end,
            git_commit_hash=kwargs["git_commit_hash"],
        )

    monkeypatch.setattr(shard_hunt, "fetch_research_dataset", prices)
    monkeypatch.setattr(
        SecEdgarFundamentalsSource,
        "fetch",
        lambda self, symbol: screens.append(symbol),
    )
    with patch(
        "app.research.lab.search._score_configs",
        side_effect=AssertionError("duplicate pass"),
    ):
        for day in (28, 29):
            now = datetime(2026, 12, day, 8, tzinfo=UTC)
            monkeypatch.setattr(shard_hunt, "datetime", Mock(now=Mock(return_value=now)))
            out = tmp_path / f"shard{day}.json"
            monkeypatch.setattr(sys, "argv", ["hunt", "0", "1", str(universe), str(out)])
            shard_hunt.main()
            (row,) = JsonFileExperimentStore(out).all()
            assert row.manifest and row.manifest.end_date == now.date()
            assert row.lifetime_trials == pool.trials_for_symbol("FICT") + sum(
                t.n_evaluated_configs for t in row.trials
            )
            pool.add(row)
    assert [t.day for t in inputs] == [28, 29] and screens == ["FICT", "FICT"]
    old, new = sorted(pool.all(), key=lambda e: e.lifetime_trials)
    delta = consolidate_pool.refresh_delta([old], [old, new])
    assert delta["settings_absent_from_prior"] == 0
    assert delta["symbols_with_more_input_bars"] == 1
    assert delta["added_experiments_retained"] == 1
