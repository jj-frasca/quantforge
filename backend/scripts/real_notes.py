"""Run the note rule on a real fund and the S&P 500 once (ADR-539).

Usage: PYTHONPATH=. uv run python scripts/real_notes.py check PRICES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/real_notes.py run PRICES_CSV FACTOR_ZIP OUT_DIR

`check` compares the fund with its own filed yearly returns, and prints no return. `run` refuses to
run twice. ADR-539 says how the price table was made; it stays outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.real_notes import fund_returns, look

PRICES_SHA256 = "7124069f06091c355442bbf383fa5e78145b1918f07b41ec61561387578f6d96"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

# Ideas in the ledger, with the three of ADR-538.
TRIED = 168

# Total returns in percent for years to January, from the fund's filings of May 1996 and May 2001.
FILED = {
    1993: 13.14,
    1994: 10.09,
    1995: -3.90,
    1996: 18.96,
    1997: 1.28,
    1998: 10.78,
    1999: 9.44,
    2000: -4.59,
    2001: 16.07,
}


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


def load_prices(path: Path) -> pd.DataFrame:
    table = pd.read_csv(registered(path, PRICES_SHA256))
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return table.set_index("month")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("prices", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (_, bills), prices = load_months(args.factors), load_prices(args.prices)
    if args.stage == "check":
        returns = fund_returns(prices)
        for year, filed in FILED.items():
            earned = (1.0 + returns.loc[f"{year - 1}-02" : f"{year}-01"]).prod() - 1.0
            print(f"year to January {year}: {earned * 100.0 - filed:+.2f} points from the filing")
        return
    result = look(prices, bills, TRIED)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
