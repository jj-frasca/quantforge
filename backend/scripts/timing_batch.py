"""Run one stage of the pre-registered market timing batch (ADR-500).

Usage: PYTHONPATH=. uv run python scripts/timing_batch.py screen DATA_DIR OUT_DIR
       PYTHONPATH=. uv run python scripts/timing_batch.py confirm DATA_DIR OUT_DIR

`confirm` needs the committed screen.json in OUT_DIR, fetches the S&P 500 total return index, and
refuses to run twice.

Retired: the five MACRO files came from FRED, whose terms rule out this use (FINDING-423). Do not rerun.
"""

import argparse
import hashlib
import io
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.industry_batch import parse_sections
from app.research.lab.sp500 import fetch_total_return_closes, month_returns
from app.research.lab.timing_batch import MarketPanel, ScreenResult, confirm, screen

FILES = {
    "49_Industry_Portfolios_CSV.zip": "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e",
    "F-F_Research_Data_Factors_CSV.zip": "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba",
    "AAA.csv": "0496eb93dd282998a7cea7bc83f143f99e74397703b6f774f7c6294190ef1dd4",
    "BAA.csv": "fbc4eed17b66f32488122be12b3622a486f31300f9d55ea4a1269134a94fb5b6",
    "Developed_ex_US_3_Factors_CSV.zip": "1a332cb17a5b4f93e0e887bc8d7c0ee65e9dce4bf7914d8748b17635744c62d4",
    "Developed_ex_US_3_Factors_Daily_CSV.zip": "96f4ea8fa22333718ece91f139e1ba38b372e3d3bd5f3277da30a289d91f8bd3",
    "F-F_Research_Data_Factors_daily_CSV.zip": "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa",
    "GS10.csv": "8c689104d326b3d239b5cfd4af2c6e6843aee6f8cb50d9476447a0adeaf8157a",
    "TB3MS.csv": "276cea746442ecdea400333337901c0c566676a3b8e1626db2f6700ab2932f91",
    "UNRATENSA.csv": "83267876d52b9b69633edb7dba1fe812bdfcec7b21de6af23ae03d4915e4e287",
}
MACRO = ("AAA", "BAA", "GS10", "TB3MS", "UNRATENSA")
MONTHS_LATE = {"UNRATENSA": 1}


def _read(folder: Path, name: str) -> str:
    raw = (folder / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != FILES[name]:
        raise SystemExit(f"{name} is not the registered file")
    if not name.endswith(".zip"):
        return raw.decode()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        (member,) = archive.namelist()
        return archive.read(member).decode("latin-1")


def daily_market(text: str) -> pd.Series:
    """Daily total market returns from a French factor file."""
    rows = [line.split(",") for line in text.splitlines()]
    days = [[c.strip() for c in row] for row in rows if len(row[0].strip()) == 8]
    header = next(row for row in rows if row[0].strip() == "" and len(row) > 1)
    excess, bills = (1 + [c.strip() for c in header[1:]].index(name) for name in ("Mkt-RF", "RF"))
    kept = [day for day in days if day[0].isdigit()]
    index = pd.to_datetime([day[0] for day in kept], format="%Y%m%d")
    values = [(float(day[excess]) + float(day[bills])) / 100.0 for day in kept]
    return pd.Series(values, index=index)


def fred_series(text: str) -> pd.Series:
    frame = pd.read_csv(io.StringIO(text), index_col=0, na_values=["."])
    index = pd.PeriodIndex(frame.index, freq="M")
    return pd.Series(frame.iloc[:, 0].to_numpy(dtype=float), index=index)


def _panel(folder: Path, monthly: str, daily: str) -> MarketPanel:
    (factors,) = parse_sections(_read(folder, monthly)).values()
    return MarketPanel(
        market=(factors["Mkt-RF"] + factors["RF"]) / 100.0,
        bills=factors["RF"] / 100.0,
        daily=daily_market(_read(folder, daily)),
    )


def load_panels(folder: Path) -> tuple[MarketPanel, MarketPanel]:
    home = _panel(
        folder, "F-F_Research_Data_Factors_CSV.zip", "F-F_Research_Data_Factors_daily_CSV.zip"
    )
    abroad = _panel(
        folder, "Developed_ex_US_3_Factors_CSV.zip", "Developed_ex_US_3_Factors_Daily_CSV.zip"
    )
    sections = parse_sections(_read(folder, "49_Industry_Portfolios_CSV.zip"))
    macro = {
        name: fred_series(_read(folder, f"{name}.csv"))
        .reindex(home.market.index)
        .shift(MONTHS_LATE.get(name, 0))
        for name in MACRO
    }
    return (
        MarketPanel(
            market=home.market,
            bills=home.bills,
            daily=home.daily,
            industries=sections["Average Value Weighted Returns -- Monthly"] / 100.0,
            macro=pd.DataFrame(macro),
        ),
        abroad,
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "confirm"))
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    screen_path, confirm_path = args.out / "screen.json", args.out / "confirm.json"
    target = screen_path if args.stage == "screen" else confirm_path
    if target.exists():
        raise SystemExit(f"{target} exists; each stage runs once")
    if args.stage == "confirm" and not screen_path.exists():
        raise SystemExit("run and commit the screen first")
    home, abroad = load_panels(args.data)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.stage == "screen":
        payload = screen(home).model_dump_json(indent=2)
    else:
        screened = ScreenResult.model_validate_json(screen_path.read_text())
        if not screened.survivors:
            raise SystemExit("no rule passed the screen, so the holdout stays closed")
        index = month_returns(fetch_total_return_closes())
        index.to_csv(args.out / "sp500-total-return-monthly.csv", header=["return"])
        payload = confirm(home, index, abroad, screened).model_dump_json(indent=2)
    target.write_text(payload + "\n")


if __name__ == "__main__":
    main()
