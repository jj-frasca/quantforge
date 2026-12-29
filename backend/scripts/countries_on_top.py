"""Run the look at other countries' shares on top of US shares once (ADR-546).

Usage: PYTHONPATH=. uv run python scripts/countries_on_top.py check COUNTRY_ZIP FACTOR_ZIP DAILY_ZIP
       PYTHONPATH=. uv run python scripts/countries_on_top.py run COUNTRY_ZIP FACTOR_ZIP DAILY_ZIP OUT

`check` counts countries and positions, and prints no return. `run` refuses to run twice. The three
files are from Kenneth French's data library and stay outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.countries_on_top import END, START, look, month_before_last_day, positions

COUNTRIES_SHA256 = "6041ff104726d6aadfea76c4ef25af35594e799b90064b76b6bb83bd4acb0091"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
DAILY_SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"

# Malaysia's returns stop in 2001.
LEFT_OUT = "Malaysia"


def registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_factors(path: Path, checksum: str, digits: int) -> tuple[pd.Series, pd.Series]:
    """Returns of the US market and of bills, by month (6 digits) or by day (8 digits)."""
    with zipfile.ZipFile(registered(path, checksum)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    kept = [row for row in rows if len(row[0]) == digits and row[0].isdigit()]
    form = "%Y%m" if digits == 6 else "%Y%m%d"
    index = pd.to_datetime([row[0] for row in kept], format=form)
    excess, bills = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in kept], index=index)
        for name in ("Mkt-RF", "RF")
    )
    return excess + bills, bills


def load_countries(path: Path) -> pd.DataFrame:
    """Each country's market return in dollars, from the first table of its file."""
    found = {}
    with zipfile.ZipFile(registered(path, COUNTRIES_SHA256)) as archive:
        for name in sorted(archive.namelist()):
            rows = [line.split() for line in archive.read(name).decode("latin1").splitlines()]
            first = next(
                i for i, row in enumerate(rows) if row[:3] == ["Value-Weight", "Dollar", "Returns"]
            )
            values = {}
            for row in rows[first + 3 :]:
                if len(row) < 2 or len(row[0]) != 6:
                    break
                values[row[0]] = float(row[1]) / 100.0
            index = pd.PeriodIndex([f"{key[:4]}-{key[4:]}" for key in values], freq="M")
            found[Path(name).stem] = pd.Series(list(values.values()), index=index)
    table = pd.DataFrame(found).drop(columns=LEFT_OUT)
    if (table <= -0.99).any().any():
        raise SystemExit("a return is marked as missing")
    return table


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        for name in ("countries", "factors", "daily"):
            added.add_argument(name, type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    monthly = load_factors(args.factors, FACTORS_SHA256, 6)
    market, bills = (series.set_axis(series.index.to_period("M")) for series in monthly)
    countries = load_countries(args.countries)
    us_month = month_before_last_day(load_factors(args.daily, DAILY_SHA256, 8)[0])
    if args.stage == "check":
        number = countries.notna().sum(axis=1)
        print(f"{number.loc[START]} countries at the start, {number.loc[END]} at the end")
        for idea, parts in positions(countries, bills, us_month).items():
            used = parts.fillna(0.0).loc[START - 1 : END - 1]
            traded = used.diff().abs().sum(axis=1).mean() * 12.0
            print(
                f"{idea}: net {used.sum(axis=1).mean():+.2f} of the money, trades {traded:.1f} a year"
            )
        return
    result = look(market, bills, countries, us_month)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
