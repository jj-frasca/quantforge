"""One in-memory copy of the research pool for the read-only API (ADR-590)."""

from pathlib import Path
from threading import Lock

from app.research.lab.experiment import Experiment, JsonFileExperimentStore

Stamp = tuple[int, int, int]


def stamp(path: Path) -> Stamp:
    """Changes whenever the file is rewritten or replaced."""
    stat = path.stat()
    return stat.st_mtime_ns, stat.st_size, stat.st_ino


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
            current = {}
            for path in sorted(directory.glob("*.json")):
                now = stamp(path)
                known = self._files.get(path)
                if known is None or known[0] != now:
                    known = (now, JsonFileExperimentStore(path).all())
                current[path] = known
            self._files = current
            return [experiment for _, experiments in current.values() for experiment in experiments]


POOL = PoolCache()
