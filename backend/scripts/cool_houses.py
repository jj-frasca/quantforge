"""Judge whether countries with cool house prices do better, once (ADR-565).

Usage: PYTHONPATH=. uv run python scripts/cool_houses.py check HOUSES_CSV COUNTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/cool_houses.py run HOUSES_CSV COUNTRY_ZIP FACTOR_ZIP OUT_DIR

The house prices and the return files stay outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.cool_houses import END, START, look, scores
from app.research.lab.follow_americans import dollar_returns, positions
from app.research.lab.industry_batch import parse_sections

HOUSES_SHA256 = "f8c414ba3c0901fe82200f73e0d41d088dfc708d302a54906c659f1be598c8be"
COUNTRIES_SHA256 = "6041ff104726d6aadfea76c4ef25af35594e799b90064b76b6bb83bd4acb0091"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def registered(path: Path, digest: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_houses(path: Path) -> pd.DataFrame:
    rows = pd.read_csv(registered(path, HOUSES_SHA256))
    rows["quarter"] = pd.PeriodIndex(rows["quarter"], freq="Q")
    return rows.pivot(index="quarter", columns="country", values="price")


def load(
    houses: Path, country_zip: Path, factor_zip: Path
) -> tuple[pd.Series, pd.Series, pd.DataFrame, pd.DataFrame]:
    prices = load_houses(houses)
    names = list(prices.columns)
    with zipfile.ZipFile(registered(country_zip, COUNTRIES_SHA256)) as archive:
        found = {n: dollar_returns(archive.read(f"{n}.Dat").decode("latin1")) for n in names}
    with zipfile.ZipFile(registered(factor_zip, FACTOR_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    (factor,) = parse_sections(text).values()
    bills = factor["RF"] / 100.0
    return factor["Mkt-RF"] / 100.0 + bills, bills, pd.DataFrame(found)[names], prices


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "run"))
    for name in ("houses", "country_zip", "factor_zip"):
        parser.add_argument(name, type=Path)
    parser.add_argument("out", type=Path, nargs="?")
    args = parser.parse_args(argv)
    if (args.mode == "run") != (args.out is not None):
        parser.error("run needs OUT_DIR, and check takes none")
    if args.out is not None and (args.out / "result.json").exists():
        raise SystemExit(f"{args.out / 'result.json'} exists; this idea runs once")
    market, bills, countries, prices = load(args.houses, args.country_zip, args.factor_zip)
    if args.out is None:
        score = scores(prices).loc[START - 1 : END - 1]
        score = score.where(countries.loc[score.index].notna())
        parts = positions(score)
        counted = score.notna().sum(axis=1)
        print(f"{len(parts)} months, {counted.min()} to {counted.max()} countries ranked")
        print(f"trades {parts.diff().abs().sum(axis=1).mean() * 12.0:.1f} a year")
        print("held", (parts > 0.0).mean().round(2).to_dict())
        print("owed", (parts < 0.0).mean().round(2).to_dict())
        return
    found = look(market, bills, countries, prices)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
