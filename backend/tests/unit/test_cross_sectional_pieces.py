"""ADR-473: the cross-sectional pool as one frozen file plus one immutable piece per hunt."""

import gzip
import json
import os
import shutil
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import cross_sectional_pool as tool

from app.research.cross_sectional import pieces
from app.research.cross_sectional.pieces import PiecedCrossSectionalStore, PoolIntegrityError
from app.research.cross_sectional.search import CrossSectionalExperiment
from app.research.cross_sectional.store import JsonFileCrossSectionalStore
from app.research.lab.gate import GateConfig


def _exp(lifetime: int) -> CrossSectionalExperiment:
    return CrossSectionalExperiment(
        universe_symbols=["A", "B"],
        strategy_names=["xs_momentum"],
        gate_config=GateConfig(),
        trials=[],
        lifetime_trials=lifetime,
    )


def _pool(
    tmp_path: Path, frozen: int = 2, added: int = 3
) -> tuple[Path, PiecedCrossSectionalStore]:
    path = tmp_path / "pool.json"
    for i in range(frozen):
        JsonFileCrossSectionalStore(path).add(_exp(10 * (i + 1)))
    store = PiecedCrossSectionalStore(path)
    for i in range(added):
        store.add(_exp(10 * (frozen + i + 1)))
    return path, store


def _piece_files(path: Path) -> list[Path]:
    return sorted(path.with_suffix("").glob("*.json.gz"))


def _edit_manifest(path: Path, change) -> None:
    manifest = path.with_suffix("") / "manifest.json"
    data = json.loads(manifest.read_text())
    change(data)
    manifest.write_text(json.dumps(data))


@settings(max_examples=25, deadline=None)
@given(steps=st.lists(st.integers(1, 500), min_size=1, max_size=6), frozen=st.integers(0, 6))
def test_pieces_match_the_single_file_at_every_step(steps, frozen, tmp_path_factory):
    folder = tmp_path_factory.mktemp("pool")
    frozen = min(frozen, len(steps))
    single = JsonFileCrossSectionalStore(folder / "single.json")
    old = JsonFileCrossSectionalStore(folder / "pool.json")
    pieced = PiecedCrossSectionalStore(folder / "pool.json")
    for i, step in enumerate(steps):
        assert pieced.prior_trials() == single.prior_trials()
        experiment = _exp(single.prior_trials() + step)
        single.add(experiment)
        (old if i < frozen else pieced).add(experiment)
        assert pieced.all() == single.all()
        assert pieced.export() == (folder / "single.json").read_bytes()


def test_adding_never_rewrites_the_frozen_file_or_an_earlier_piece(tmp_path):
    path, store = _pool(tmp_path)
    seal = path.with_suffix(".frozen.json")
    before = {p: p.read_bytes() for p in [path, seal, *_piece_files(path)]}
    store.add(_exp(999))
    assert {p: p.read_bytes() for p in before} == before
    assert len(_piece_files(path)) == 4


def test_an_empty_pool_and_a_pool_without_pieces_read_as_before(tmp_path):
    store = PiecedCrossSectionalStore(tmp_path / "pool.json")
    assert store.all() == [] and store.prior_trials() == 0
    assert _pool(tmp_path, frozen=2, added=0)[1].prior_trials() == 20


def _drop(path: Path) -> None:
    _piece_files(path)[1].unlink()


def _drop_listing(path: Path) -> None:
    _edit_manifest(path, lambda m: m["pieces"].pop())


def _reorder(path: Path) -> None:
    _edit_manifest(path, lambda m: m["pieces"].reverse())


def _duplicate(path: Path) -> None:
    _edit_manifest(path, lambda m: m["pieces"].append(m["pieces"][-1]))


def _alter_piece(path: Path) -> None:
    piece = _piece_files(path)[0]
    piece.write_bytes(gzip.compress(gzip.decompress(piece.read_bytes()).replace(b"30", b"31")))


def _corrupt_piece(path: Path) -> None:
    _piece_files(path)[0].write_bytes(b"not gzip")


def _drop_manifest(path: Path) -> None:
    (path.with_suffix("") / "manifest.json").unlink()


def _append_to_frozen(path: Path) -> None:
    JsonFileCrossSectionalStore(path).add(_exp(70))


def _drop_frozen(path: Path) -> None:
    path.unlink()


def _understate_trials(path: Path) -> None:
    _edit_manifest(path, lambda m: m["pieces"][-1].update(lifetime_trials=1))


def _unknown_version(path: Path) -> None:
    _edit_manifest(path, lambda m: m.update(version=2))


def _drop_folder(path: Path) -> None:
    shutil.rmtree(path.with_suffix(""))


def _empty_folder(path: Path) -> None:
    for item in path.with_suffix("").iterdir():
        item.unlink()


def _drop_seal(path: Path) -> None:
    path.with_suffix(".frozen.json").unlink()


def _empty_manifest(path: Path) -> None:
    for piece in _piece_files(path):
        piece.unlink()
    _edit_manifest(path, lambda manifest: manifest["pieces"].clear())


def _corrupt_seal(path: Path) -> None:
    path.with_suffix(".frozen.json").write_text("{")


@pytest.mark.parametrize(
    "damage",
    [
        _drop,
        _drop_listing,
        _reorder,
        _duplicate,
        _alter_piece,
        _corrupt_piece,
        _drop_manifest,
        _append_to_frozen,
        _drop_frozen,
        _understate_trials,
        _unknown_version,
        _drop_folder,
        _empty_folder,
        _drop_seal,
        _corrupt_seal,
        _empty_manifest,
    ],
)
def test_a_damaged_pool_refuses_to_read_or_grow(tmp_path, damage):
    path, store = _pool(tmp_path)
    damage(path)
    for use in (store.all, store.prior_trials, store.export, lambda: store.add(_exp(999))):
        with pytest.raises(PoolIntegrityError):
            use()
    assert tool.main(["verify", str(path)]) == 1


@pytest.mark.parametrize("added", [0, 3])
def test_a_failed_manifest_write_keeps_the_previous_pool(tmp_path, monkeypatch, added):
    _, store = _pool(tmp_path, added=added)
    before = store.export()
    replace = os.replace

    def fail_on_manifest(source, target):
        if Path(target).name == "manifest.json":
            raise OSError("disk full")
        replace(source, target)

    monkeypatch.setattr(pieces.os, "replace", fail_on_manifest)
    with pytest.raises(OSError, match="disk full"):
        store.add(_exp(999))
    monkeypatch.undo()
    assert store.export() == before


def test_a_process_killed_before_the_manifest_write_is_reported(tmp_path):
    path, store = _pool(tmp_path)
    (path.with_suffix("") / "0006-orphan.json.gz").write_bytes(b"")
    with pytest.raises(PoolIntegrityError, match="0006-orphan"):
        store.prior_trials()


def test_an_oversized_piece_is_refused_before_anything_is_written(tmp_path, monkeypatch):
    _, store = _pool(tmp_path)
    before = store.export()
    monkeypatch.setattr(pieces, "MAX_PIECE_BYTES", 10)
    with pytest.raises(PoolIntegrityError, match="too large to push"):
        store.add(_exp(999))
    assert store.export() == before


def test_a_repeated_experiment_or_a_falling_trial_count_is_refused(tmp_path):
    _, store = _pool(tmp_path)
    with pytest.raises(PoolIntegrityError, match="already stored"):
        store.add(store.all()[0].model_copy(update={"lifetime_trials": 999}))
    with pytest.raises(PoolIntegrityError, match="lifetime_trials"):
        store.add(_exp(49))


def test_an_invalid_claim_is_rejected_before_anything_is_written(tmp_path):
    path, store = _pool(tmp_path)
    before = store.export()
    forged = _exp(999).model_copy(update={"best_strategy_name": "missing"})
    with pytest.raises(ValueError, match="best_strategy_name"):
        store.add(forged)
    assert store.export() == before and len(_piece_files(path)) == 3


def test_the_tool_verifies_and_exports(tmp_path, capsys):
    path, store = _pool(tmp_path)
    assert tool.main(["verify", str(path)]) == 0
    assert "5 experiments, 50 lifetime trials" in capsys.readouterr().out
    out = tmp_path / "out.json"
    assert tool.main(["export", str(path), str(out)]) == 0
    assert out.read_bytes() == store.export()
    assert JsonFileCrossSectionalStore(out).all() == store.all()
    with pytest.raises(FileExistsError):
        tool.main(["export", str(path), str(out)])


def test_the_tool_refuses_a_pool_that_does_not_extend_an_earlier_one(tmp_path, capsys):
    path, store = _pool(tmp_path)
    earlier = tmp_path / "earlier.json"
    earlier.write_bytes((path.with_suffix("") / "manifest.json").read_bytes())
    store.add(_exp(999))
    assert tool.main(["verify", str(path), str(earlier)]) == 0
    changed = json.loads(earlier.read_text())
    changed["pieces"][0]["sha256"] = "0" * 64
    earlier.write_text(json.dumps(changed))
    assert tool.main(["verify", str(path), str(earlier)]) == 1
    assert "does not start with" in capsys.readouterr().out
    earlier.write_text("{")
    assert tool.main(["verify", str(path), str(earlier)]) == 1
