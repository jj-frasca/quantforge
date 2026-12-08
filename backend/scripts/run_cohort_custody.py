"""ADR-449 §1 weekly custody for every ADR-448 cohort in its holding period. Usage (from
backend/): PYTHONPATH=. uv run python scripts/run_cohort_custody.py. Prints totals only."""

import gzip
import json
import subprocess
import sys
import time
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from app.research.cross_sectional import cohort_custody as cc

REPO = Path(__file__).resolve().parents[2]
MODULE = "backend/app/research/cross_sectional/cohort_custody.py"
RECEIPTS = REPO / "docs/evidence/ADR-448/custody"


def _git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=REPO, check=True, capture_output=True).stdout


def main() -> int:
    now = datetime.now(UTC)
    blob = _git("rev-parse", f"HEAD:{MODULE}").decode().strip()
    if cc.git_blob_sha((REPO / MODULE).read_bytes()) != blob:
        raise SystemExit("refuse: custody module differs from HEAD; commit it first")
    active = cc.holding_cohorts(now)
    if not active:
        print(f"no ADR-448 cohort in its holding period on {now.date()}")
        return 0
    for index in active:
        try:
            raw = _git("show", f"HEAD:docs/evidence/ADR-448/cohort-{index}.json.gz")
        except subprocess.CalledProcessError:
            print(f"cohort {index}: no sealed artifact at HEAD (MISSED or not sealed); skipped")
            continue
        cohort = json.loads(gzip.decompress(raw))
        totals = cc.run_custody(
            cohort=cohort,
            now=now,
            store_root=cc.DEFAULT_STORE_ROOT,
            receipt_root=RECEIPTS,
            repo_root=REPO,
            fetch=cc.fetch_raw,
            sleep=time.sleep,
            module_blob=blob,
            yf_version=version("yfinance"),
        )
        print(f"cohort {index} week {cc.iso_week(now)}: {totals}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
