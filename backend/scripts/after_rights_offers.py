"""Run the look at closed-end funds after their rights offers once (ADR-586).

Usage: PYTHONPATH=. uv run python scripts/after_rights_offers.py check TABLE_CSV
       PYTHONPATH=. uv run python scripts/after_rights_offers.py run TABLE_CSV OUT_DIR

`check` counts offers and prints no gain. `run` refuses to run twice.
`docs/evidence/ADR-586/build.py` makes the table, which holds vendor prices and stays outside.
"""

import argparse
import hashlib
from pathlib import Path

import pandas as pd

from app.research.lab.after_rights_offers import look
from app.research.lab.before_listing import kept

TABLE_SHA256 = "ad30859b55ab7a23b51395934ffbace8f715407eb150b6de7ecd738c095afd19"
START, END = "2006-01", "2026-11"


def load_offers(path: Path) -> pd.DataFrame:
    if hashlib.sha256(path.read_bytes()).hexdigest() != TABLE_SHA256:
        raise SystemExit(f"{path} is not the registered file")
    return pd.read_csv(path, parse_dates=["bought", "sold"])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("table", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    offers = load_offers(args.table)
    if args.stage == "check":
        held = kept(offers[offers["bought"] >= START])
        print(f"{len(offers)} offers, {len(held)} fit in the account")
        print(held.groupby(held["bought"].dt.year).size().to_dict())
        return
    result = look(offers, START, END)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
