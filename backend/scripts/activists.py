"""Judge closed-end funds after an outside investor reports a large stake, once (ADR-568).

Usage: PYTHONPATH=. uv run python scripts/activists.py check FUNDS_CSV HEDGES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/activists.py run FUNDS_CSV HEDGES_CSV FACTOR_ZIP OUT_DIR

The fund and hedge tables are those of ADR-549 and stay outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.activists import (
    MONTHS_HELD,
    allowed_funds,
    arrivals,
    choose,
    look,
)
from app.research.lab.bonds_on_top import END
from app.research.lab.fund_discounts import START, FundPanel, exposures
from app.research.lab.industry_batch import parse_sections

FILINGS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-568/filings.csv"
FILINGS_SHA256 = "2283a1a5b231dd1cb38d5e9ed0075a2713ba05020c6be923423b151a17f46a85"
FUNDS_SHA256 = "dbff041e9a7771b363f1a3a1cad9a71c4a16e8cfde411d173282de0493560e44"
HEDGES_SHA256 = "50d9db9f2a0a8e45ff74c52796caf623fe5138e985155cdbc8f9167686fc9457"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

Data = tuple[pd.Series, pd.Series, FundPanel, pd.DataFrame, pd.DataFrame]


def registered(path: Path, digest: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_filings() -> pd.DataFrame:
    return pd.read_csv(registered(FILINGS, FILINGS_SHA256), dtype=str)


def load_table(path: Path, digest: str, column: str) -> pd.DataFrame:
    rows = pd.read_csv(registered(path, digest))
    rows["month"] = pd.PeriodIndex(rows["month"], freq="M")
    return rows.pivot(index="month", columns="fund", values=column)


def load(funds: Path, hedges: Path, factor_zip: Path) -> Data:
    with zipfile.ZipFile(registered(factor_zip, FACTOR_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    (factor,) = parse_sections(text).values()
    bills = factor["RF"] / 100.0
    panel = FundPanel(*(load_table(funds, FUNDS_SHA256, name) for name in FundPanel._fields))
    owed = load_table(hedges, HEDGES_SHA256, "price_return")
    return factor["Mkt-RF"] / 100.0 + bills, bills, panel, owed, load_filings()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "run"))
    for name in ("funds", "hedges", "factor_zip"):
        parser.add_argument(name, type=Path)
    parser.add_argument("out", type=Path, nargs="?")
    args = parser.parse_args(argv)
    if (args.mode == "run") != (args.out is not None):
        parser.error("run needs OUT_DIR, and check takes none")
    if args.out is not None and (args.out / "result.json").exists():
        raise SystemExit(f"{args.out / 'result.json'} exists; this idea runs once")
    market, bills, panel, hedges, filings = load(args.funds, args.hedges, args.factor_zip)
    if args.out is None:
        allowed = allowed_funds(panel, exposures(panel, hedges, bills))
        months = pd.period_range(START - 1 - MONTHS_HELD, END - 1, freq="M")
        parts = choose(arrivals(filings, allowed.columns, months), allowed)
        held = (parts > 0.0).sum(axis=1)
        print(f"{len(parts)} months, {held.min()} to {held.max()} funds held")
        print(held.groupby(held.index.year).mean().round(1).to_dict())
        print(f"{parts.sum(axis=1).mean():.2f} of the money on top used on average")
        returns = panel.price_return.loc[START:END].isna().to_numpy()
        print(f"{int(((parts > 0.0).to_numpy() & returns).sum())} missing returns of held funds")
        return
    found = look(market, bills, panel, hedges, filings)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
