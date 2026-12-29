"""Run the look at calm companies held with borrowed money once (ADR-557).

Usage: PYTHONPATH=. uv run python scripts/borrowed_calm.py check DATA_DIR
       PYTHONPATH=. uv run python scripts/borrowed_calm.py run DATA_DIR OUT_DIR

DATA_DIR holds the Kenneth French files that ADR-501 registered. `check` prints the sizes held and no
return. `run` refuses to run twice.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.borrowed_calm import GROUPS, START, look, sizes
from app.research.lab.industry_batch import parse_sections
from app.research.lab.style_batch import SORTS, StylePanel, build_panel, hold

FILES = {
    "trend": (
        "25_Portfolios_ME_Prior_12_2.zip",
        "2269de816422641ed16194cf04ed8d4eca428ef46f883f72ef09378042ea900e",
    ),
    "month": (
        "25_Portfolios_ME_Prior_1_0.zip",
        "40cb5ae6ed7e7532a6dd076683dc2712c6bb7ce2cc55e969b46ec0b18d48fa90",
    ),
    "own_risk": (
        "25_Portfolios_ME_RESVAR_5x5.zip",
        "6027ff0c41ef0a3b17aa68a8118125d2ac0c695f6c896845ccc645b0d6def0ce",
    ),
    "risk": (
        "25_Portfolios_ME_VAR_5x5.zip",
        "0b3b9ee8ee80009a944a7413bb986bd8aca6009257d6368f44d27da5e67ca93c",
    ),
    "long": (
        "25_Portfolios_ME_Prior_60_13.zip",
        "d2fed537c39c710bfe2ccff5fea513972ca7b286518ea0f848cc2fe0474ac83c",
    ),
    "beta": (
        "25_Portfolios_ME_BETA_5x5.zip",
        "701e60d0e479afd528af6f2c939d5ee30ce848b4aeea2faa02f8ca53df5f7d0c",
    ),
    "market": (
        "F-F_Research_Data_Factors_CSV.zip",
        "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba",
    ),
}


def _read(folder: Path, key: str) -> str:
    name, digest = FILES[key]
    if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{name} is not the registered file")
    with zipfile.ZipFile(folder / name) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def load(folder: Path) -> tuple[StylePanel, pd.Series]:
    """The five groups of each sort with the market, and bills."""
    factors = next(iter(parse_sections(_read(folder, "market")).values())) / 100.0
    texts = {sort: _read(folder, sort) for sort in SORTS}
    return build_panel(texts, factors["Mkt-RF"] + factors["RF"]), factors["RF"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("data", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    panel, bills = load(args.data)
    if args.stage == "check":
        cash = bills.reindex(panel.returns.index)
        for idea, sort in GROUPS.items():
            size = sizes(hold(panel, sort, (1,)).gross, panel.market, cash).loc[START:END]
            print(
                f"{idea}: {len(size)} months, holds {size.min():.2f} to {size.max():.2f}, "
                f"middle {size.median():.2f}, at the limit of 2 in {(size == 2.0).mean():.0%}"
            )
        return
    result = look(panel, bills)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
