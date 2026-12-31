"""The API's copy of the pool equals the files, and is read once (ADR-590)."""

import gc
import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import pytest

from app.research.lab import pool_cache
from app.research.lab.experiment import (
    Experiment,
    JsonFileExperimentStore,
    PartitionedExperimentStore,
)
from app.research.lab.gate import GateConfig
from app.research.lab.pool_cache import PoolCache, PoolChangingError, read_stable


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


def _rewrite_and_hide(path: Path, old: str, new: str) -> None:
    """Same file, same size and the old modified time (Dot's counterexample, ADR-592)."""
    text, before = path.read_text(), path.stat()
    assert old in text and len(old) == len(new)
    path.write_text(text.replace(old, new))
    os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
    after = path.stat()
    assert (after.st_mtime_ns, after.st_size, after.st_ino) == (
        before.st_mtime_ns,
        before.st_size,
        before.st_ino,
    )


def test_a_rewrite_that_restores_the_modified_time_is_noticed(pool: Path) -> None:
    cache = PoolCache()
    cache.all(pool)
    _rewrite_and_hide(pool / "MSFT.json", '"sma"', '"ema"')
    assert cache.all(pool) == PartitionedExperimentStore(pool).all()
    assert cache.all(pool)[1].strategy_names == ["ema"]


def _write_during_read(monkeypatch: pytest.MonkeyPatch, pool: Path, times: int) -> list[int]:
    """Replace MSFT's file just after each of the first `times` reads of it."""
    done: list[int] = []

    class Racing(JsonFileExperimentStore):
        def all(self) -> list[Experiment]:
            found = super().all()
            if self._path.name == "MSFT.json" and len(done) < times:
                done.append(1)
                new = pool / "new"
                new.write_text(self._path.read_text().replace('"sma"', f'"new{len(done)}"'))
                new.replace(self._path)
            return found

    monkeypatch.setattr(pool_cache, "JsonFileExperimentStore", Racing)
    return done


def test_a_file_replaced_while_it_is_read_is_read_again(
    pool: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    done = _write_during_read(monkeypatch, pool, times=1)
    found = PoolCache().all(pool)
    assert done and found[1].strategy_names == ["new1"]


def test_a_file_that_never_settles_is_refused(pool: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_during_read(monkeypatch, pool, times=99)
    with pytest.raises(PoolChangingError):
        PoolCache().all(pool)


def test_a_half_written_file_is_read_again(pool: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = pool / "MSFT.json"
    whole = path.read_text()
    path.write_text(whole[:20])

    class Finishing(JsonFileExperimentStore):
        def all(self) -> list[Experiment]:
            try:
                return super().all()
            finally:
                if self._path.read_text() != whole and self._path.name == "MSFT.json":
                    self._path.write_text(whole)

    monkeypatch.setattr(pool_cache, "JsonFileExperimentStore", Finishing)
    assert [e.symbol for e in PoolCache().all(pool)] == ["AAPL", "MSFT"]


def test_a_link_to_nothing_reads_as_the_store_reads_it(pool: Path) -> None:
    (pool / "GONE.json").symlink_to(pool / "nowhere")
    assert PoolCache().all(pool) == PartitionedExperimentStore(pool).all()


@pytest.fixture
def collector() -> Iterator[None]:
    was_on = gc.isenabled()
    gc.enable()
    yield
    (gc.enable if was_on else gc.disable)()


@pytest.mark.usefixtures("collector")
def test_garbage_collection_waits_for_the_read() -> None:
    during: list[bool] = []
    read_stable(lambda: 0, lambda _: during.append(gc.isenabled()))
    assert during == [False]
    assert gc.isenabled()


@pytest.mark.usefixtures("collector")
def test_garbage_collection_resumes_after_a_failed_read() -> None:
    def fail(_: int) -> None:
        raise ValueError("broken")

    with pytest.raises(ValueError, match="broken"):
        read_stable(lambda: 0, fail)
    assert gc.isenabled()


@pytest.mark.usefixtures("collector")
def test_a_read_inside_a_read_does_not_resume_collection_early() -> None:
    after_inner: list[bool] = []

    def outer(_: int) -> None:
        read_stable(lambda: 0, lambda _: None)
        after_inner.append(gc.isenabled())

    read_stable(lambda: 0, outer)
    assert after_inner == [False]
    assert gc.isenabled()


@pytest.mark.usefixtures("collector")
def test_collection_that_was_off_stays_off() -> None:
    gc.disable()
    read_stable(lambda: 0, lambda _: None)
    assert not gc.isenabled()


@pytest.mark.usefixtures("collector")
def test_overlapping_reads_leave_collection_on() -> None:
    both_inside = Barrier(2, timeout=10)
    with ThreadPoolExecutor(2) as threads:
        for _ in range(20):
            list(threads.map(lambda _: read_stable(lambda: 0, lambda _: both_inside.wait()), "ab"))
            assert gc.isenabled()
