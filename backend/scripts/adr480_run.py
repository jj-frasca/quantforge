"""ADR-480's single run. Refused until the freeze commit writes docs/evidence/ADR-480/pins.json.

Run once, from backend/: PYTHONPATH=. uv run python scripts/adr480_run.py
The receipt is ~/.quantforge-adr480/result.json; a claimed or interrupted receipt is never retried.
"""

import dataclasses
import json
from pathlib import Path

from app.research.cross_sectional.adr480_once import launch

REPO = Path(__file__).resolve().parents[2]


def main() -> None:
    home = Path.home()
    result = launch(REPO, home / ".quantforge-fsds", home / ".quantforge-adr480")
    print(json.dumps(dataclasses.asdict(result), indent=1))


if __name__ == "__main__":
    main()
