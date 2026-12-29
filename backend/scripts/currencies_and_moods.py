"""Judge countries with a cheap currency or gloomy consumers, once each (ADR-566, ADR-567).

Usage: PYTHONPATH=. uv run python scripts/currencies_and_moods.py IDEA FIGURES_CSV COUNTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/currencies_and_moods.py IDEA ... --out OUT_DIR

Without --out it counts positions and prints no return. The figures and the return files stay
outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.currencies_and_moods import END, REASONS, STARTS, look, scores
from app.research.lab.follow_americans import dollar_returns, positions
from app.research.lab.industry_batch import parse_sections

FIGURES_SHA256 = {
    "cheap_currencies": "2f05de87741613316d3bd18ee5fbe3fe57daf26dcd4a53a857b567fd35694b65",
    "gloomy_consumers": "699e8d2e82ad40ed26d7a8d701e6bdee1152940d9aaf8dfa7c3e3478dc17af3b",
}
COUNTRIES_SHA256 = "6041ff104726d6aadfea76c4ef25af35594e799b90064b76b6bb83bd4acb0091"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def registered(path: Path, digest: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_figures(path: Path, idea: str) -> pd.DataFrame:
    rows = pd.read_csv(registered(path, FIGURES_SHA256[idea]))
    rows["month"] = pd.PeriodIndex(rows["month"], freq="M")
    return rows.pivot(index="month", columns="country", values="rate")


def load_returns(
    country_zip: Path, factor_zip: Path, names: list[str]
) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
    """Monthly returns of US shares, of bills and of each country's shares, all in dollars."""
    with zipfile.ZipFile(registered(country_zip, COUNTRIES_SHA256)) as archive:
        found = {n: dollar_returns(archive.read(f"{n}.Dat").decode("latin1")) for n in names}
    with zipfile.ZipFile(registered(factor_zip, FACTOR_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    (factor,) = parse_sections(text).values()
    bills = factor["RF"] / 100.0
    return factor["Mkt-RF"] / 100.0 + bills, bills, pd.DataFrame(found)[names]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("idea", choices=tuple(REASONS))
    for name in ("figures_csv", "country_zip", "factor_zip"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if args.out is not None and (args.out / "result.json").exists():
        raise SystemExit(f"{args.out / 'result.json'} exists; this idea runs once")
    figures = load_figures(args.figures_csv, args.idea)
    market, bills, countries = load_returns(
        args.country_zip, args.factor_zip, list(figures.columns)
    )
    if args.out is None:
        score = scores(args.idea, figures).loc[STARTS[args.idea] - 1 : END - 1]
        score = score.where(countries.loc[score.index].notna())
        parts = positions(score)
        counted = score.notna().sum(axis=1)
        print(f"{len(parts)} months, {counted.min()} to {counted.max()} countries ranked")
        print(f"trades {parts.diff().abs().sum(axis=1).mean() * 12.0:.1f} a year")
        print("held", (parts > 0.0).mean().round(2).to_dict())
        print("owed", (parts < 0.0).mean().round(2).to_dict())
        return
    found = look(args.idea, market, bills, countries, figures)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
