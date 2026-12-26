"""Freeze the pages' growth and margin estimates, and later compare them with filings (ADR-514).

No price, return, order or signal. From backend/:
    PYTHONPATH=. uv run python scripts/business_forecast.py freeze FOLDER INDUSTRY_CSV
    PYTHONPATH=. uv run python scripts/business_forecast.py look growth FOLDER
    PYTHONPATH=. uv run python scripts/business_forecast.py look margin FOLDER

Each command downloads what it needs from the SEC into FOLDER. INDUSTRY_CSV has a company number and
its SEC industry code on each line. A look runs once, and not before its date.
"""

import argparse
import hashlib
import json
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd

from app.research.equity import base_rates as br
from app.research.equity.business_forecast import freeze, growth_look, margin_look
from app.research.equity.margin_history import DOSSIER_TAGS, dossier_earnings
from app.research.equity.sec_frames import fetch_frame

DOCS = Path(__file__).resolve().parents[2] / "docs"
EVIDENCE = DOCS / "evidence/ADR-514"
ESTIMATES = EVIDENCE / "estimates.csv"
SHA256 = "1044fefe0cf4045e5d16dbe7972f92d1f2e4b9a277ffbeb9f3eef7ecf2757bae"
OPENS = {"growth": date(2027, 9, 1), "margin": date(2028, 5, 1)}
MARGIN_TAGS = (
    *br.REVENUE,
    *br.OPERATING_CASH,
    *br.CAPITAL_SPENDING,
    *br.STOCK_PAY,
    *br.INTEREST,
    *DOSSIER_TAGS,
)


def fetch(folder: Path, tags: Iterable[str], periods: Iterable[int | str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(tag, period) for tag in tags for period in periods]
    missing = [job for job in jobs if not (folder / f"{job[0]}_{job[1]}.json").exists()]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: fetch_frame(folder, *job), missing))


def _figures(folder: Path, tag: str, period: int | str) -> dict[int, float]:
    rows = json.loads((folder / f"{tag}_{period}.json").read_text())["data"]
    return {int(row["cik"]): float(row["val"]) for row in rows}


def quarterly_revenue(folder: Path, periods: list[str]) -> pd.DataFrame:
    """The largest revenue figure of each company and quarter, as in ADR-492."""
    return pd.DataFrame(
        {
            period: pd.DataFrame({tag: _figures(folder, tag, period) for tag in br.REVENUE}).max(
                axis=1
            )
            for period in periods
        }
    )


def yearly_margins(folder: Path, years: range) -> pd.DataFrame:
    """Owner-earnings margins by the pages' own rules."""
    columns = {}
    for year in years:
        rows: dict[int, dict[str, float]] = {}
        for tag in MARGIN_TAGS:
            for cik, value in _figures(folder, tag, year).items():
                rows.setdefault(cik, {})[tag] = value
        found = {cik: dossier_earnings(row) for cik, row in rows.items()}
        columns[year] = pd.Series({c: f[1] / f[0] for c, f in found.items() if f and f[0] > 0.0})
    return pd.DataFrame(columns)


def estimates() -> pd.DataFrame:
    if hashlib.sha256(ESTIMATES.read_bytes()).hexdigest() != SHA256:
        raise SystemExit("the frozen estimates have changed")
    # Without this, a company whose symbol is NA would be read as missing.
    return pd.read_csv(ESTIMATES, index_col="symbol", keep_default_na=False, na_values=[""])


def _freeze(folder: Path, industry: Path) -> None:
    if ESTIMATES.exists():
        raise SystemExit("the estimates are already frozen")
    periods = [f"{year}Q{quarter}" for year in (2025, 2026) for quarter in (1, 2, 3)]
    fetch(folder, br.REVENUE, periods)
    codes = pd.read_csv(industry, header=None, index_col=0)[1]
    table = freeze(DOCS / "equity", quarterly_revenue(folder, periods), codes.to_dict())
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    table.to_csv(ESTIMATES, float_format="%.6g")
    print(len(table), "companies,", int(table["trend"].notna().sum()), "with filed growth")
    print("sha256", hashlib.sha256(ESTIMATES.read_bytes()).hexdigest())


def _look(question: str, folder: Path) -> None:
    today = datetime.now(UTC).date()
    if today < OPENS[question]:
        raise SystemExit(f"this look opens on {OPENS[question]}")
    target = EVIDENCE / f"{question}.json"
    if target.exists():
        raise SystemExit("this look has already been taken")
    frozen = estimates()
    if question == "growth":
        periods = [f"{year}Q{quarter}" for year in (2026, 2027) for quarter in (1, 2)]
        fetch(folder, br.REVENUE, periods)
        result = growth_look(frozen, quarterly_revenue(folder, periods))
    else:
        years = range(2022, 2028)
        fetch(folder, MARGIN_TAGS, years)
        result = margin_look(frozen, yearly_margins(folder, years))
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir())}
    body = result.model_dump() | {"taken": today.isoformat(), "files": files}
    target.write_text(json.dumps(body, indent=1) + "\n")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    freezing = commands.add_parser("freeze")
    freezing.add_argument("folder", type=Path)
    freezing.add_argument("industry", type=Path)
    looking = commands.add_parser("look")
    looking.add_argument("question", choices=sorted(OPENS))
    looking.add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    if args.command == "freeze":
        _freeze(args.folder, args.industry)
    else:
        _look(args.question, args.folder)


if __name__ == "__main__":
    main()
