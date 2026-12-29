"""Judge the regulated industries with few new rules, once (ADR-562).

Usage: PYTHONPATH=. uv run python scripts/new_rules.py check INDUSTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/new_rules.py run INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.industry_batch import HOLD, IndustryPanel, build_panel, parse_sections
from app.research.lab.new_rules import START, fewest, look, scores

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-562"
RULES_SHA256 = "45317ed0da978e36659cb2d4dd3bb77a7281551a3599b02e38135d8d5cffbfda"
REGULATORS_SHA256 = "b07cd5fe0c5cc6194a70953d4994871f607490d95e85ba12992c1cc4a137f58a"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

Data = tuple[IndustryPanel, pd.Series, pd.DataFrame, dict[str, list[str]]]


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def tables() -> tuple[pd.DataFrame, dict[str, list[str]]]:
    """Rules published each month by each agency, and the agencies of each industry."""
    _check(EVIDENCE / "rules.csv", RULES_SHA256)
    _check(EVIDENCE / "regulators.csv", REGULATORS_SHA256)
    rules = pd.read_csv(EVIDENCE / "rules.csv", index_col="month")
    rules.index = pd.PeriodIndex(rules.index, freq="M")
    pairs = pd.read_csv(EVIDENCE / "regulators.csv")
    return rules, {str(k): list(v) for k, v in pairs.groupby("industry")["regulator"]}


def load(industry_zip: Path, factor_zip: Path) -> Data:
    factors = _library_text(factor_zip, FACTOR_SHA256)
    (factor,) = parse_sections(factors).values()
    industries = build_panel(_library_text(industry_zip, INDUSTRY_SHA256), factors)
    return industries, factor["RF"] / 100.0, *tables()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "run"))
    parser.add_argument("industry_zip", type=Path)
    parser.add_argument("factor_zip", type=Path)
    parser.add_argument("out", type=Path, nargs="?")
    args = parser.parse_args(argv)
    if (args.mode == "run") != (args.out is not None):
        parser.error("run needs OUT_DIR, and check takes none")
    if args.out is not None and (args.out / "result.json").exists():
        raise SystemExit(f"{args.out / 'result.json'} exists; this idea runs once")
    industries, bills, rules, regulators = load(args.industry_zip, args.factor_zip)
    if args.out is None:
        names = sorted(regulators)
        score = scores(rules, regulators)[names].loc[START - 1 : END - 1]
        live = (industries.firms[names] > 0).loc[score.index]
        held = fewest(score, live) > 0.0
        changed = held.astype(int).diff().abs().sum(axis=1).iloc[1:].mean() / 2.0
        print(f"{len(score)} months, {HOLD} of {live.sum(axis=1).min()} industries held")
        print(f"{changed:.2f} industries replaced a month")
        print(held.mean().round(2).to_string())
        return
    found = look(industries, bills, rules, regulators)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
