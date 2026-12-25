"""The cross-sectional pool as one frozen file plus one immutable piece per later hunt (ADR-473).

GitHub refuses files over 100 MB, and rewriting the whole pool for each hunt was about to cross
that. ``<pool>.json`` is never written again. ``<pool>/manifest.json`` lists, in order, the pieces
added after it. ``<pool>.frozen.json``, written with the first piece, identifies the frozen file and
sits outside the folder, so losing the folder cannot pass for a pool that never had pieces. Any
disagreement raises, because a silently missing record would lower ``prior_trials`` and with it the
next search's MinTRL bar.
"""

import gzip
import hashlib
import json
import os
import zlib
from pathlib import Path
from typing import Any

from app.research.cross_sectional.search import CrossSectionalExperiment

VERSION = 1
MANIFEST = "manifest.json"
MAX_PIECE_BYTES = 50_000_000  # half of GitHub's hard limit, and where it starts to warn


class PoolIntegrityError(RuntimeError):
    """The stored pool is not exactly what its manifest describes."""


def _encode(value: object) -> bytes:
    return json.dumps(value, separators=(",", ":")).encode()


def _document(value: object) -> bytes:
    return json.dumps(value, indent=1).encode() + b"\n"


def _digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _replace(path: Path, content: bytes) -> None:
    temporary = path.with_name(f".{path.name}.tmp")
    try:
        temporary.write_bytes(content)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _max_trials(records: list[dict[str, Any]]) -> int:
    return max((int(r["lifetime_trials"]) for r in records), default=0)


class PiecedCrossSectionalStore:
    """Implements ``CrossSectionalExperimentStore``. Single writer, like the file it replaces."""

    def __init__(self, path: Path | str) -> None:
        self._frozen = Path(path)
        self._folder = self._frozen.with_suffix("")
        self._seal = self._frozen.with_suffix(".frozen.json")

    def _read(self) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
        """Every record in order, the manifest's entries, and what the seal must say."""
        frozen = self._frozen.read_bytes() if self._frozen.exists() else None
        records: list[dict[str, Any]] = json.loads(frozen) if frozen is not None else []
        seal: dict[str, Any] = {
            "version": VERSION,
            "frozen": None
            if frozen is None
            else {"sha256": _digest(frozen), "experiments": len(records)},
        }
        on_disk = {p.name for p in self._folder.iterdir()} if self._folder.exists() else set()
        if not self._seal.exists():
            if on_disk:
                raise PoolIntegrityError(f"{self._folder} holds files but {self._seal} is missing")
            return records, [], seal
        if MANIFEST not in on_disk:
            raise PoolIntegrityError(f"{self._seal.name} exists but {self._folder} has no manifest")
        try:
            if json.loads(self._seal.read_bytes()) != seal:
                raise PoolIntegrityError(f"{self._frozen.name} is not the file that was frozen")
            manifest = json.loads((self._folder / MANIFEST).read_bytes())
            if manifest["version"] != VERSION:
                raise PoolIntegrityError(f"unknown manifest version {manifest['version']}")
            entries: list[dict[str, Any]] = manifest["pieces"]
            if unexpected := on_disk ^ {MANIFEST, *(entry["file"] for entry in entries)}:
                raise PoolIntegrityError(f"manifest and folder disagree on {sorted(unexpected)}")
            if not entries:  # the seal is only ever written together with a first piece
                raise PoolIntegrityError(f"{self._seal.name} exists but no piece is listed")
            for entry in entries:
                records.append(self._read_piece(entry, records))
        except (KeyError, TypeError, ValueError, OSError, EOFError, zlib.error) as exc:
            raise PoolIntegrityError(f"unreadable pool: {type(exc).__name__}: {exc}") from exc
        return records, entries, seal

    def _read_piece(self, entry: dict[str, Any], earlier: list[dict[str, Any]]) -> dict[str, Any]:
        raw = gzip.decompress((self._folder / entry["file"]).read_bytes())
        if _digest(raw) != entry["sha256"]:
            raise PoolIntegrityError(f"{entry['file']} does not match its recorded sha256")
        record: dict[str, Any] = json.loads(raw)
        if entry != self._describe(record, raw, earlier):
            raise PoolIntegrityError(f"{entry['file']} is out of order or misdescribed")
        return record

    def _describe(
        self, record: dict[str, Any], raw: bytes, earlier: list[dict[str, Any]]
    ) -> dict[str, Any]:
        identity, trials = record["experiment_id"], record["lifetime_trials"]
        if any(r["experiment_id"] == identity for r in earlier):
            raise PoolIntegrityError(f"experiment {identity} is already stored")
        if trials < _max_trials(earlier):
            raise PoolIntegrityError(f"lifetime_trials falls to {trials} at experiment {identity}")
        return {
            "file": f"{len(earlier) + 1:05d}-{identity}.json.gz",
            "lifetime_trials": trials,
            "sha256": _digest(raw),
        }

    def add(self, experiment: CrossSectionalExperiment) -> None:
        validated = CrossSectionalExperiment.model_validate(experiment.model_dump(round_trip=True))
        records, entries, seal = self._read()
        record = validated.model_dump(mode="json")
        raw = _encode(record)
        entry = self._describe(record, raw, records)
        content = gzip.compress(raw, mtime=0)
        if len(content) > MAX_PIECE_BYTES:
            raise PoolIntegrityError(f"{entry['file']} is too large to push: {len(content)} bytes")
        self._folder.mkdir(parents=True, exist_ok=True)
        piece = self._folder / entry["file"]
        first = not self._seal.exists()
        _replace(piece, content)
        try:
            if first:
                _replace(self._seal, _document(seal))
            manifest = {"version": VERSION, "pieces": [*entries, entry]}
            _replace(self._folder / MANIFEST, _document(manifest))
        except BaseException:
            piece.unlink()
            if first:
                self._seal.unlink(missing_ok=True)
            raise

    def all(self) -> list[CrossSectionalExperiment]:
        return [CrossSectionalExperiment.model_validate(record) for record in self._read()[0]]

    def prior_trials(self) -> int:
        return _max_trials(self._read()[0])

    def check_extends(self, earlier_manifest: bytes) -> None:
        """Raise unless this pool starts with every piece the earlier manifest lists."""
        entries = self._read()[1]
        try:
            earlier = json.loads(earlier_manifest)["pieces"]
        except (KeyError, TypeError, ValueError) as exc:
            raise PoolIntegrityError(f"unreadable earlier manifest: {exc}") from exc
        if entries[: len(earlier)] != earlier:
            raise PoolIntegrityError("the pool does not start with the pieces published earlier")

    def export(self) -> bytes:
        """The whole pool in the single-file format, byte for byte as that writer produced it."""
        return _encode(self._read()[0]) + b"\n"
