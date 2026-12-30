"""The API's copy of the pool equals the files, and is read once (ADR-590)."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from app.research.lab import pool_cache
from app.research.lab.experiment import (
    Experiment,
    JsonFileExperimentStore,
    PartitionedExperimentStore,
)
from app.research.lab.gate import GateConfig
from app.research.lab.pool_cache import PoolCache


def _experiment(symbol: str) -> Experiment:
    return Experiment(
        symbol=symbol,
        strategy_names=["sma"],
        gate_config=GateConfig(),
        trials=[],
        lifetime_trials=1,
    )


@pytest.fixture
def pool(tmp_path: Path) -> Path:
    PartitionedExperimentStore(tmp_path).extend([_experiment(s) for s in ("MSFT", "AAPL")])
    return tmp_path


@pytest.fixture
def reads(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    seen: list[str] = []

    class Counting(JsonFileExperimentStore):
        def all(self) -> list[Experiment]:
            seen.append(self._path.name)
            return super().all()

    monkeypatch.setattr(pool_cache, "JsonFileExperimentStore", Counting)
    return seen


def test_it_returns_what_the_store_returns(pool: Path) -> None:
    assert PoolCache().all(pool) == PartitionedExperimentStore(pool).all()


def test_only_a_changed_file_is_read_again(pool: Path, reads: list[str]) -> None:
    cache = PoolCache()
    cache.all(pool)
    assert reads == ["AAPL.json", "MSFT.json"]
    PartitionedExperimentStore(pool).add(_experiment("MSFT"))
    assert cache.all(pool) == PartitionedExperimentStore(pool).all()
    assert reads == ["AAPL.json", "MSFT.json", "MSFT.json"]


def test_added_and_removed_files_are_noticed(pool: Path) -> None:
    cache = PoolCache()
    cache.all(pool)
    PartitionedExperimentStore(pool).add(_experiment("TSLA"))
    (pool / "AAPL.json").unlink()
    assert [e.symbol for e in cache.all(pool)] == ["MSFT", "TSLA"]


def test_requests_at_the_same_time_share_one_read(pool: Path, reads: list[str]) -> None:
    cache = PoolCache()
    with ThreadPoolExecutor(5) as threads:
        results = list(threads.map(cache.all, [pool] * 5))
    assert len(reads) == 2
    assert all(result == results[0] for result in results)


def test_a_caller_cannot_change_the_copy(pool: Path) -> None:
    cache = PoolCache()
    cache.all(pool).clear()
    assert len(cache.all(pool)) == 2


def test_another_pool_replaces_the_first(pool: Path, tmp_path: Path) -> None:
    cache = PoolCache()
    cache.all(pool)
    assert cache.all(tmp_path / "missing") == []


def test_a_broken_file_fails_every_time(pool: Path) -> None:
    cache = PoolCache()
    (pool / "MSFT.json").write_text("[{}]")
    for _ in range(2):
        with pytest.raises(ValueError, match="Experiment"):
            cache.all(pool)
