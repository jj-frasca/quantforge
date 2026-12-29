"""Run the look at countries in the news for danger once (ADR-554).

Usage: PYTHONPATH=. uv run python scripts/countries_in_danger.py check COUNTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/countries_in_danger.py run COUNTRY_ZIP FACTOR_ZIP OUT_DIR

`check` counts positions and prints no return. `run` refuses to run twice. The return files are from
Kenneth French's data library and stay outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.countries_in_danger import START, look, positions
from app.research.lab.countries_on_top import END

DANGER = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-554/danger.csv"

DANGER_SHA256 = "426a8a17a9c656995bccbffa0742652af3df0f4197f0b1bc1e7c13456fe471a3"
COUNTRIES_SHA256 = "6041ff104726d6aadfea76c4ef25af35594e799b90064b76b6bb83bd4acb0091"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

COUNTRIES = (
    "Austrlia",
    "Belgium",
    "Canada",
    "Denmark",
    "Finland",
    "France",
    "Germany",
    "HongKong",
    "Italy",
    "Japan",
    "Nethrlnd",
    "Norway",
    "Spain",
    "Sweden",
    "Swtzrlnd",
    "UK",
)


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
    table = pd.DataFrame(found)[list(COUNTRIES)]
    if (table <= -0.99).any().any():
        raise SystemExit("a return is marked as missing")
    return table


def load_danger(path: Path = DANGER) -> pd.DataFrame:
    table = pd.read_csv(registered(path, DANGER_SHA256))
    return table.set_index(pd.PeriodIndex(table.pop("month"), freq="M"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("countries", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (market, bills), danger = load_months(args.factors), load_danger()
    countries = load_countries(args.countries)
    if args.stage == "check":
        parts = positions(danger).loc[START - 1 : END - 1]
        traded = parts.diff().abs().sum(axis=1).mean() * 12.0
        missing = int(countries.loc[START:END].isna().sum().sum())
        print(f"{len(parts)} months, {int((parts.iloc[0] > 0).sum())} countries held")
        print(f"trades {traded:.1f} a year, {missing} missing returns")
        return
    result = look(market, bills, countries, danger)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
