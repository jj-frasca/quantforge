"""Run the survey look once (ADR-534).

Usage: PYTHONPATH=. uv run python scripts/survey_timing.py check SURVEYS_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/survey_timing.py run SURVEYS_CSV FACTOR_ZIP OUT_DIR

`check` prints how often each idea holds more, and no return. `run` refuses to run twice. ADR-534
says how the survey table was made; it stays outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.survey_timing import END, MORE, STARTS, look, shares

SURVEYS_SHA256 = "79440512ad80f1b2de95e0dbf47ef1e74a6532251a067f08b04e84a782976f4b"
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


def choose(path: Path, months: pd.PeriodIndex) -> pd.DataFrame:
    table = pd.read_csv(registered(path, SURVEYS_SHA256), index_col="month")
    table.index = pd.PeriodIndex(table.index, freq="M")
    forecasts = table[table.index.month.isin([6, 12])]
    return shares(forecasts, table["tightening"].dropna(), months)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("surveys", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    market, bills = load_months(args.factors)
    chosen = choose(args.surveys, pd.PeriodIndex(market.index))
    if args.stage == "check":
        for idea, start in STARTS.items():
            held = chosen[idea].loc[start - 1 : END - 1]
            print(
                f"{idea}: {int((held == MORE).sum())} of {len(held)} months held more, "
                f"{int((held.diff().dropna() != 0).sum())} changes, {int(held.isna().sum())} missing, "
                f"first possible month {held.index[0] + 1 if held.notna().all() else 'unknown'}"
            )
        return
    result = look(market, bills, chosen)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
