"""Run the look at who owns shares once (ADR-536).

Usage: PYTHONPATH=. uv run python scripts/share_owners.py check FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/share_owners.py run FACTOR_ZIP OUT_DIR

`check` prints how often each idea holds more, and no return. `run` refuses to run twice.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.share_owners import START, STARTS, shares
from app.research.lab.survey_timing import END, MORE, look

ACCOUNTS = Path(__file__).parents[2] / "docs/evidence/ADR-536/accounts.csv"
ACCOUNTS_SHA256 = "0c1499520d6f839014f20b5cee463004d553da14435b18bf9babdf31e91fe379"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_months(path: Path) -> tuple[pd.Series, pd.Series]:
    """Monthly total returns of the market and of bills."""
    with zipfile.ZipFile(registered(path, FACTORS_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    kept = [row for row in rows if len(row[0]) == 6 and row[0].isdigit()]
    index = pd.PeriodIndex([f"{row[0][:4]}-{row[0][4:]}" for row in kept], freq="M")
    excess, bills = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in kept], index=index)
        for name in ("Mkt-RF", "RF")
    )
    return excess + bills, bills


def load_accounts() -> pd.DataFrame:
    table = pd.read_csv(registered(ACCOUNTS, ACCOUNTS_SHA256), index_col="month")
    table.index = pd.PeriodIndex(table.index, freq="M")
    return table


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    market, bills = load_months(args.factors)
    chosen = shares(load_accounts(), pd.PeriodIndex(market.index))
    if args.stage == "check":
        for idea, held in chosen.loc[START - 1 : END - 1].items():
            print(
                f"{idea}: {int((held == MORE).sum())} of {len(held)} months held more, "
                f"{int((held.diff().dropna() != 0).sum())} changes, {int(held.isna().sum())} missing"
            )
        return
    result = look(market, bills, chosen, STARTS)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
