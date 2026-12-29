"""Run the look at discounts on companies' new shares once (ADR-576).

Usage: PYTHONPATH=. uv run python scripts/plan_discounts.py check CLOSES
       PYTHONPATH=. uv run python scripts/plan_discounts.py run CLOSES DAILY_ZIP OUT_DIR

`check` counts purchases with prices and prints no gain. `run` refuses to run twice. CLOSES holds
day, ticker and close, and stays outside the repository. DAILY_ZIP is Kenneth French's file of
daily factors. The plans are in docs/evidence/ADR-576.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.plan_discounts import fill, look, purchases

PLANS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-576/plans.csv"
PLANS_SHA256 = "b1d58b4d906be648de64ce44580087499fac40c7efcf5df1872bf904ee913eb5"
CLOSES_SHA256 = "df63c551686566010f3ba0aeee96d7f3593931fbc5c534f25ed3028002fcff3f"
DAILY_SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"
START, END = "2007-01", "2026-10"


def _registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_market(path: Path) -> pd.Series:
    """Daily total returns of US shares."""
    with zipfile.ZipFile(_registered(path, DAILY_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    excess, bills = header.index("Mkt-RF"), header.index("RF")
    kept = [row for row in rows if len(row[0]) == 8 and row[0].isdigit()]
    returns = [(float(row[excess]) + float(row[bills])) / 100.0 for row in kept]
    return pd.Series(returns, index=pd.DatetimeIndex([row[0] for row in kept]))


def load_plans() -> pd.DataFrame:
    return pd.read_csv(_registered(PLANS, PLANS_SHA256), parse_dates=["first_day", "last_day"])


def load_closes(path: Path) -> pd.DataFrame:
    table = pd.read_csv(_registered(path, CLOSES_SHA256), parse_dates=["day"])
    return table.pivot(index="day", columns="ticker", values="close")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    checked = stages.add_parser("check")
    checked.add_argument("closes", type=Path)
    added = stages.add_parser("run")
    added.add_argument("closes", type=Path)
    added.add_argument("daily", type=Path)
    added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "check":
        closes = load_closes(args.closes)
        days = pd.bdate_range("2006-12-01", f"{END}-30")
        found = purchases(load_plans(), days)
        found = found[found["month"].between(pd.Period(START, "M"), pd.Period(END, "M"))]
        filled = fill(found.reset_index(drop=True), closes, pd.Series(0.0, index=days))
        filled["priced"] = filled["dollars"].notna()
        counts = filled.groupby("ticker")["priced"].agg(["size", "sum"])
        money = filled[filled["priced"]].groupby(filled["bought"].dt.year)["amount"].sum()
        print(f"{len(filled)} purchases, {int(filled['priced'].sum())} with prices")
        print(", ".join(f"{name} {row['sum']}/{row['size']}" for name, row in counts.iterrows()))
        print(", ".join(f"{year}: ${total:,.0f}" for year, total in money.items()))
        return
    if (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    result = look(load_plans(), load_closes(args.closes), load_market(args.daily), START, END)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
