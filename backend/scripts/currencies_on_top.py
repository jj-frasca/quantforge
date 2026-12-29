"""Run the look at currencies on top of shares once (ADR-538).

Usage: PYTHONPATH=. uv run python scripts/currencies_on_top.py check YIELDS_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/currencies_on_top.py run YIELDS_CSV FACTOR_ZIP OUT_DIR

`check` prints how often currencies are held, and no return. `run` refuses to run twice. ADR-537
says how the yield table was made; it stays outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.currencies_on_top import START, look, positions
from app.research.lab.foreign_notes import COUNTRIES

EVIDENCE = Path(__file__).parents[2] / "docs/evidence"
US_SHA256 = "da06ad6098541751adbab1ec5db72e2bd72c77052d79b73180455d402e3e920a"
RATES_SHA256 = "9c7e1c0ef383722d4f7640b72479ed0facdf6309c7a922bb5981e9e261a0ddb3"
YIELDS_SHA256 = "ea333fc7024663498dcb277f75e5d0e4535dc51651875e24340bb73c5b32b0ca"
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


def by_country(path: Path, checksum: str, column: str) -> pd.DataFrame:
    table = pd.read_csv(registered(path, checksum))
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return table.pivot(index="month", columns="country", values=column)[list(COUNTRIES)]


def load_us() -> pd.Series:
    path = registered(EVIDENCE / "ADR-535/yields.csv", US_SHA256)
    table = pd.read_csv(path, index_col="month")
    return pd.Series(table["one_year"].to_numpy(), index=pd.PeriodIndex(table.index, freq="M"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("yields", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    market, bills = load_months(args.factors)
    us = load_us()
    months = pd.period_range("1972-12", us.index[-1], freq="M")
    dollars = by_country(EVIDENCE / "ADR-538/rates.csv", RATES_SHA256, "dollars").reindex(months)
    yields = by_country(args.yields, YIELDS_SHA256, "one_year").reindex(months)
    us = us.reindex(months)
    if args.stage == "check":
        for idea, side in positions(dollars, yields, us).items():
            tested = side.loc[START - 1 : months[-2]]
            print(
                f"{idea}: {tested.notna().sum().to_dict()} months with a side, "
                f"held in {(tested == 1.0).sum().to_dict()}, "
                f"{int((tested.diff().abs() == 2.0).sum().sum())} changes of side"
            )
        return
    result = look(market, bills, dollars, yields, us)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
