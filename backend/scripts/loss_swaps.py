"""Run the look at selling funds at a loss for the tax saving once (ADR-583).

Usage: PYTHONPATH=. uv run python scripts/loss_swaps.py check TOTAL_ZIP PRICE_ZIP FACTORS_ZIP
       PYTHONPATH=. uv run python scripts/loss_swaps.py run TOTAL_ZIP PRICE_ZIP OUT_DIR

`check` rebuilds the market from the sectors and prints no gain. `run` refuses to run twice.
The zips are Kenneth French's 12 industry portfolios, with and without dividends.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.loss_swaps import look

TOTAL_SHA256 = "3b8d703f4835e549c044dc94e404d1270fcfb712a6cbffef95bd5ae3ca2e2e7c"
PRICE_SHA256 = "771b4582b3a3defd610e749e11a4997c557890c86ef6ef9da389715d05fccf6e"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
MISSING = -99.0


def monthly_table(text: str, title: str) -> pd.DataFrame:
    """The monthly table under `title`; missing values are refused."""
    lines = [line.strip() for line in text.splitlines()]
    begin = next(i for i, line in enumerate(lines) if line.startswith(title)) + 1
    names = lines[begin].split(",")[1:]
    rows = {}
    for line in lines[begin + 1 :]:
        cells = [cell.strip() for cell in line.split(",")]
        if len(cells[0]) != 6 or not cells[0].isdigit():
            break
        rows[pd.Period(f"{cells[0][:4]}-{cells[0][4:]}", "M")] = [float(x) for x in cells[1:]]
    table = pd.DataFrame.from_dict(rows, orient="index", columns=names)
    if (table <= MISSING).any(axis=None) or table.empty:
        raise SystemExit(f"{title}: a value is missing")
    return table


def _text(path: Path, checksum: str) -> str:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def load(total: Path, price: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Total returns, price returns and each sector's worth when the month starts."""
    texts = _text(total, TOTAL_SHA256), _text(price, PRICE_SHA256)
    returns = [monthly_table(text, "Average Value Weighted Returns -- Monthly") for text in texts]
    firms = monthly_table(texts[0], "Number of Firms in Portfolios")
    size = firms * monthly_table(texts[0], "Average Firm Size")
    return returns[0] / 100.0, returns[1] / 100.0, size


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["check", "run"])
    parser.add_argument("total", type=Path)
    parser.add_argument("price", type=Path)
    parser.add_argument("last", type=Path, help="the factor zip for check, a folder for run")
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.last / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    total, price, size = load(args.total, args.price)
    if args.stage == "check":
        lines = [line.split(",") for line in _text(args.last, FACTORS_SHA256).splitlines()]
        kept = [row for row in lines if len(row[0].strip()) == 6 and row[0].strip().isdigit()]
        months = pd.PeriodIndex([row[0].strip() for row in kept], freq="M")
        market = pd.Series([(float(row[1]) + float(row[4])) / 100.0 for row in kept], months)
        built = (total * size).sum(axis=1) / size.sum(axis=1)
        gap = (built - market).dropna().abs()
        print(f"{len(gap)} months, {total.index[0]} to {total.index[-1]}")
        print(f"middle gap to the market {gap.median():.5f}, largest {gap.max():.5f}")
        print(f"lowest dividend of a sector in a month {(total - price).min(axis=None):.5f}")
        return
    result = look(total, price, size)
    args.last.mkdir(parents=True, exist_ok=True)
    (args.last / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
