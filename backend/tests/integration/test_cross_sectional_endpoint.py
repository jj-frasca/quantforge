"""Read-only cross-sectional endpoint (ADR-024): surface the LATEST cross-sectional hunt — its
per-strategy trials, graduation verdict, and universe size — for the dashboard. Reads the committed
JSON pool with a dependency-injected path; an empty/missing pool returns null, never a 500."""

import os
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.api.v1 import cross_sectional as endpoint
from app.api.v1.cross_sectional import get_pool_path
from app.main import app
from app.research.cross_sectional.ic import ICSummary
from app.research.cross_sectional.pieces import PiecedCrossSectionalStore, PoolIntegrityError
from app.research.cross_sectional.search import CrossSectionalExperiment, CrossSectionalTrial
from app.research.cross_sectional.store import JsonFileCrossSectionalStore
from app.research.lab.gate import GateConfig


def _trial(name: str, deflated: float, ic: ICSummary | None = None) -> CrossSectionalTrial:
    return CrossSectionalTrial(
        strategy_name=name,
        parameters={"lookback": 60, "quantile": 0.2},
        observed_sharpe=0.5,
        deflated_sharpe=deflated,
        pbo=0.3,
        parameter_stability_score=0.6,
        ic=ic,
    )


def _experiment(created: datetime, universe: list[str], best: str) -> CrossSectionalExperiment:
    return CrossSectionalExperiment(
        created_at=created,
        universe_symbols=universe,
        strategy_names=["xs_momentum", "xs_reversal"],
        gate_config=GateConfig(),
        trials=[_trial("xs_momentum", 0.1), _trial("xs_reversal", -1.6)],
        lifetime_trials=42,
        best_strategy_name=best,
        graduate=None,
    )


def test_default_pool_path_points_at_the_in_repo_data_dir() -> None:
    assert get_pool_path().name == "cross_sectional_pool.json"
    assert get_pool_path().parent.name == "data"


def test_returns_latest_experiment_trials_and_universe_size(tmp_path) -> None:
    pool = tmp_path / "cs.json"
    store = JsonFileCrossSectionalStore(pool)
    store.add(_experiment(datetime(2026, 1, 1, tzinfo=UTC), ["AAPL", "MSFT"], "xs_reversal"))
    store.add(
        _experiment(datetime(2026, 7, 1, tzinfo=UTC), ["AAPL", "MSFT", "NVDA"], "xs_momentum")
    )
    app.dependency_overrides[get_pool_path] = lambda: pool
    try:
        body = TestClient(app).get("/api/v1/cross-sectional").json()
        # Latest by created_at wins (3-name universe, best = xs_momentum).
        assert body["universe_size"] == 3
        assert body["best_strategy_name"] == "xs_momentum"
        assert body["graduated"] is False
        assert body["graduate_holdout_sharpe"] is None
        assert [t["strategy_name"] for t in body["trials"]] == ["xs_momentum", "xs_reversal"]
        assert body["trials"][0]["deflated_sharpe"] == 0.1
        assert body["trials"][0]["pbo"] == 0.3
    finally:
        app.dependency_overrides.clear()


def test_returns_null_when_pool_file_absent(tmp_path) -> None:
    app.dependency_overrides[get_pool_path] = lambda: tmp_path / "nope.json"
    try:
        response = TestClient(app).get("/api/v1/cross-sectional")
        assert response.status_code == 200
        assert response.json() is None
    finally:
        app.dependency_overrides.clear()


def test_returns_null_when_pool_is_empty(tmp_path) -> None:
    pool = tmp_path / "cs.json"
    pool.write_text("[]\n")
    app.dependency_overrides[get_pool_path] = lambda: pool
    try:
        assert TestClient(app).get("/api/v1/cross-sectional").json() is None
    finally:
        app.dependency_overrides.clear()


def test_rank_ic_is_surfaced_per_trial_and_is_null_when_not_measured(tmp_path) -> None:
    # ADR-035: the IC answers "did the ranking carry information", which the Sharpe columns cannot.
    # A trial written before that ADR has no IC and must read as absent, never as zero.
    mean, std, n = 0.021, 0.14, 500
    ir = mean / std
    ic = ICSummary(
        mean=mean,
        std=std,
        information_ratio=ir,
        t_stat=ir * float(np.sqrt(n)),
        hit_rate=0.54,
        n_periods=n,
    )
    experiment = _experiment(datetime(2026, 7, 1, tzinfo=UTC), ["AAPL", "MSFT"], "xs_momentum")
    scored = experiment.model_copy(
        update={"trials": [_trial("xs_momentum", 0.1, ic), _trial("xs_reversal", -1.6)]}
    )
    pool = tmp_path / "cs.json"
    JsonFileCrossSectionalStore(pool).add(scored)
    app.dependency_overrides[get_pool_path] = lambda: pool
    try:
        trials = TestClient(app).get("/api/v1/cross-sectional").json()["trials"]
        assert trials[0]["ic_mean"] == 0.021
        assert trials[0]["ic_t_stat"] == ic.t_stat
        assert trials[1]["ic_mean"] is None
        assert trials[1]["ic_t_stat"] is None
    finally:
        app.dependency_overrides.clear()


def test_the_pool_is_checked_again_only_after_it_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pool = tmp_path / "pool.json"
    reads: list[Path] = []

    class Counting(PiecedCrossSectionalStore):
        def all(self) -> list[CrossSectionalExperiment]:
            reads.append(pool)
            return super().all()

    monkeypatch.setattr(endpoint, "PiecedCrossSectionalStore", Counting)
    view = endpoint._LatestView().view
    assert view(pool) is None
    PiecedCrossSectionalStore(pool).add(
        _experiment(datetime(2026, 1, 1, tzinfo=UTC), ["A"], "xs_reversal")
    )
    first = view(pool)
    assert first is not None and first == view(pool)
    PiecedCrossSectionalStore(pool).add(
        _experiment(datetime(2026, 1, 2, tzinfo=UTC), ["A"], "xs_momentum")
    )
    second = view(pool)
    assert second is not None and second.created_at > first.created_at
    assert len(reads) == 3


def test_a_broken_rewrite_that_restores_the_modified_time_fails(tmp_path: Path) -> None:
    pool = tmp_path / "pool.json"
    pool.write_text("[]")
    view = endpoint._LatestView().view
    assert view(pool) is None
    before = pool.stat()
    pool.write_text("xx")
    os.utime(pool, ns=(before.st_atime_ns, before.st_mtime_ns))
    for _ in range(2):
        with pytest.raises(ValueError):
            view(pool)


@pytest.mark.parametrize("name", ["stray.txt", "link"])
def test_an_unexpected_file_in_the_folder_fails_after_a_good_answer(
    tmp_path: Path, name: str
) -> None:
    pool = tmp_path / "pool.json"
    PiecedCrossSectionalStore(pool).add(
        _experiment(datetime(2026, 1, 1, tzinfo=UTC), ["A"], "xs_reversal")
    )
    view = endpoint._LatestView().view
    good = view(pool)
    stray = tmp_path / "pool" / name
    if name == "link":
        stray.symlink_to(tmp_path / "nowhere")
    else:
        stray.write_text("x")
    with pytest.raises(PoolIntegrityError):
        view(pool)
    stray.unlink()
    assert view(pool) == good


def test_a_plain_file_where_the_folder_belongs_fails_after_a_good_answer(tmp_path: Path) -> None:
    pool, folder = tmp_path / "pool.json", tmp_path / "pool"
    pool.write_text("[]")
    view = endpoint._LatestView().view
    assert view(pool) is None
    folder.write_text("")
    for _ in range(2):
        with pytest.raises(NotADirectoryError):
            view(pool)
    folder.unlink()
    assert view(pool) is None


def test_every_state_of_the_folder_reads_as_the_store_reads_it(tmp_path: Path) -> None:
    pool, folder = tmp_path / "pool.json", tmp_path / "pool"
    view = endpoint._LatestView().view

    def agree() -> None:
        try:
            expected = PiecedCrossSectionalStore(pool).all()
        except (OSError, PoolIntegrityError) as error:
            with pytest.raises(type(error)):
                view(pool)
        else:
            found = view(pool)
            assert (found is None) == (not expected)
            assert found is None or found.created_at == expected[-1].created_at

    agree()  # no folder
    folder.mkdir()
    agree()  # an empty folder
    folder.rmdir()
    agree()  # removed again
    folder.symlink_to(tmp_path / "nowhere")
    agree()  # a link to nothing
    folder.unlink()
    PiecedCrossSectionalStore(pool).add(
        _experiment(datetime(2026, 1, 1, tzinfo=UTC), ["A"], "xs_reversal")
    )
    agree()  # a real pool
    moved = folder.rename(tmp_path / "elsewhere")
    agree()  # its pieces are gone
    folder.write_text("")
    agree()  # a plain file instead
    folder.unlink()
    folder.symlink_to(moved)
    agree()  # a link to the real pieces
