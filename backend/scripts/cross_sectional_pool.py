"""Check or export the cross-sectional pool (ADR-473).

Usage (from backend/):
  PYTHONPATH=. uv run python scripts/cross_sectional_pool.py verify [POOL.json [MANIFEST ...]]
  PYTHONPATH=. uv run python scripts/cross_sectional_pool.py export POOL.json OUT.json

``verify`` exits 1 if the pool is damaged or does not start with the pieces that each earlier MANIFEST
lists; the hunt workflow runs it before publishing. ``export``
writes the pool as one JSON file, the format used before ADR-473, and never overwrites a file.
"""

import sys
from pathlib import Path

from app.research.cross_sectional.pieces import PiecedCrossSectionalStore, PoolIntegrityError

POOL = Path(__file__).resolve().parents[2] / "data" / "cross_sectional_pool.json"


def main(argv: list[str]) -> int:
    store = PiecedCrossSectionalStore(argv[1] if len(argv) > 1 else POOL)
    if argv[0] == "export":
        with Path(argv[2]).open("xb") as out:
            out.write(store.export())
        return 0
    if argv[0] != "verify":
        raise SystemExit(__doc__)
    try:
        for manifest in argv[2:]:
            store.check_extends(Path(manifest).read_bytes())
        experiments = store.all()
        print(f"{len(experiments)} experiments, {store.prior_trials()} lifetime trials")
    except PoolIntegrityError as exc:
        print(f"DAMAGED: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
