"""Judge whether the countries Americans buy do better, once (ADR-564).

Usage: PYTHONPATH=. uv run python scripts/follow_americans.py check COUNTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/follow_americans.py run COUNTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.follow_americans import END, START, dollar_returns, look, positions, scores
from app.research.lab.industry_batch import parse_sections

FLOWS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-564/flows.csv"
FLOWS_SHA256 = "69209a6f62ffdfe3d42f8612f9553a8a91285b5b2143be360e66bf3ec1dcdb4f"
COUNTRIES_SHA256 = "6041ff104726d6aadfea76c4ef25af35594e799b90064b76b6bb83bd4acb0091"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

Data = tuple[pd.Series, pd.Series, pd.DataFrame, pd.DataFrame, pd.DataFrame]


def registered(path: Path, digest: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_countries(path: Path, names: list[str]) -> pd.DataFrame:
    """Each country's monthly market return in dollars."""
    with zipfile.ZipFile(registered(path, COUNTRIES_SHA256)) as archive:
        found = {n: dollar_returns(archive.read(f"{n}.Dat").decode("latin1")) for n in names}
    return pd.DataFrame(found)[names]


def load_flows() -> tuple[pd.DataFrame, pd.DataFrame]:
    """What Americans paid for a country's shares and got for them, in millions of dollars."""
    rows = pd.read_csv(registered(FLOWS, FLOWS_SHA256))
    rows["month"] = pd.PeriodIndex(rows["month"], freq="M")
    bought, sold = (
        rows.pivot(index="month", columns="country", values=name).astype(float)
        for name in ("bought", "sold")
    )
    return bought, sold


def load(country_zip: Path, factor_zip: Path) -> Data:
    bought, sold = load_flows()
    countries = load_countries(country_zip, list(bought.columns))
    with zipfile.ZipFile(registered(factor_zip, FACTOR_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    (factor,) = parse_sections(text).values()
    market = (factor["Mkt-RF"] + factor["RF"]) / 100.0
    return market, factor["RF"] / 100.0, countries, bought, sold


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "run"))
    parser.add_argument("country_zip", type=Path)
    parser.add_argument("factor_zip", type=Path)
    parser.add_argument("out", type=Path, nargs="?")
    args = parser.parse_args(argv)
    if (args.mode == "run") != (args.out is not None):
        parser.error("run needs OUT_DIR, and check takes none")
    if args.out is not None and (args.out / "result.json").exists():
        raise SystemExit(f"{args.out / 'result.json'} exists; this idea runs once")
    market, bills, countries, bought, sold = load(args.country_zip, args.factor_zip)
    if args.out is None:
        score = scores(bought, sold).loc[START - 1 : END - 1]
        parts = positions(score.where(countries.loc[score.index].notna()))
        counted = score.notna().sum(axis=1)
        print(f"{len(parts)} months, {counted.min()} to {counted.max()} countries ranked")
        print(f"trades {parts.diff().abs().sum(axis=1).mean() * 12.0:.1f} a year")
        print("held", (parts > 0.0).mean().round(2).to_dict())
        print("owed", (parts < 0.0).mean().round(2).to_dict())
        return
    found = look(market, bills, countries, bought, sold)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
