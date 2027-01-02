"""One in-memory copy of the research pool for the read-only API (ADR-590, ADR-592)."""

import gc
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import Lock

from app.research.lab.experiment import Experiment, JsonFileExperimentStore

Stamp = tuple[int, int, int, int, int] | None
ATTEMPTS = 3


class PoolChangingError(RuntimeError):
    """The pool was written during every attempt to read it."""


def stamp(path: Path) -> Stamp:
    """Changes whenever the file is rewritten or replaced; None when there is no file.

    The modified time can be set back by any program, the change time (ctime) cannot.
    """
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


@contextmanager
def _collection_paused() -> Iterator[None]:
    """A pool is many new objects and no garbage, and searching them for garbage
    takes a third of the load. Reads that overlap can only turn collection on again too early.
    """
    was_on = gc.isenabled()
    gc.disable()
    try:
        yield
    finally:
        if was_on:
            gc.enable()


def read_stable[S, T](stamps: Callable[[], S], read: Callable[[S], T]) -> tuple[S, T]:
    """What `read` gives while `stamps` stays the same, so a value never belongs to other files."""
    for _ in range(ATTEMPTS):
        before = stamps()
        try:
            with _collection_paused():
                value = read(before)
        except Exception:
            if stamps() == before:
                raise
            continue
        if stamps() == before:
            return before, value
    raise PoolChangingError(f"the pool changed during each of {ATTEMPTS} reads")


def _load(path: Path) -> tuple[Stamp, list[Experiment]]:
    return read_stable(lambda: stamp(path), lambda _: JsonFileExperimentStore(path).all())


class PoolCache:
    """Checked experiments by file. A file is read again only when it changes on disk."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._directory: Path | None = None
        self._files: dict[Path, tuple[Stamp, list[Experiment]]] = {}

    def all(self, directory: Path) -> list[Experiment]:
        """The same experiments, in the same order, as `PartitionedExperimentStore.all`."""
        with self._lock:
            if directory != self._directory:
                self._directory, self._files = directory, {}
            _, experiments = read_stable(
                lambda: {path: stamp(path) for path in sorted(directory.glob("*.json"))},
                self._read,
            )
            return experiments

    def _read(self, stamps: dict[Path, Stamp]) -> list[Experiment]:
        self._files = {p: known for p, known in self._files.items() if stamps.get(p) == known[0]}
        for path in stamps:
            if path not in self._files:
                self._files[path] = _load(path)
        return [experiment for path in stamps for experiment in self._files[path][1]]


POOL = PoolCache()
"""The API's copy of the pool equals the files, and is read once (ADR-590)."""
