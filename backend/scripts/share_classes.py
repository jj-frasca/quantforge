"""Run the look at the cheaper of two share classes once (ADR-578).

Usage: PYTHONPATH=. uv run python scripts/share_classes.py check PRICES
       PYTHONPATH=. uv run python scripts/share_classes.py run PRICES OUT_DIR

`check` counts pairs and prints no gain. `run` refuses to run twice. PRICES holds the daily prices
of both classes and stays outside the repository.
"""

import argparse
import hashlib
from pathlib import Path

import pandas as pd

from app.research.lab.share_classes import all_months, look

PRICES_SHA256 = "41dca274126add1f4100528cacdbf59bc924010b22b918f5b93d66e659f215f8"


def load_prices(path: Path) -> pd.DataFrame:
    if hashlib.sha256(path.read_bytes()).hexdigest() != PRICES_SHA256:
        raise SystemExit(f"{path} is not the registered file")
    return pd.read_csv(path, parse_dates=["day"])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("prices", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    prices = load_prices(args.prices)
    if args.stage == "check":
        table = all_months(prices)
        count = table.groupby("month").size()
        print(f"{table['pair'].nunique()} pairs; {count.min()} to {count.max()} in a month")
        print(count.groupby(count.index.year).mean().round(1).to_dict())
        return
    result = look(prices)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
