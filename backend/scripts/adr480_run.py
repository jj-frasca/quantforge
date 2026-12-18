"""ADR-480's single run. Refused until the freeze commit writes docs/evidence/ADR-480/pins.json.

Run once, from backend/ in a clean checkout of the accepted freeze commit, after `git fetch`:
    PYTHONPATH=. uv run python scripts/adr480_run.py <accepted freeze commit, 40 hex>
The freeze commit is supplied here, from the review record, never read from the checkout itself.
The receipt is ~/.quantforge-adr480/result.json; a claimed or interrupted receipt is never retried.
"""

import dataclasses
import json
import sys
from pathlib import Path

from app.research.cross_sectional.adr480_once import launch

REPO = Path(__file__).resolve().parents[2]


def main(argv: list[str]) -> None:
    if len(argv) != 1:
        raise SystemExit("usage: adr480_run.py <accepted freeze commit>")
    home = Path.home()
    result = launch(REPO, home / ".quantforge-fsds", home / ".quantforge-adr480", freeze=argv[0])
    print(json.dumps(dataclasses.asdict(result), indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
