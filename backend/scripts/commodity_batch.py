"""Run the pre-registered commodity batch once (ADR-529).

Usage: PYTHONPATH=. uv run python scripts/commodity_batch.py INDUSTRY_ZIP FACTOR_ZIP PRICES_XLSX OUT
"""

import argparse
import hashlib
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.commodity_batch import REASONS, run_once
from app.research.lab.industry_batch import IndustryPanel, build_panel

INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
PRICES_SHA256 = "d7a0549513bec7dc4e3d86973f9ff723082cfd045b2c4a3283b6a4088ecc4e14"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
# The third sheet, "Monthly Indices": where each index has its title, and how the title starts.
COLUMNS = {
    "energy_lag": ("C6", "Energy"),
    "metals_lag": ("O7", "Metals"),
    "farm_lag": ("E7", "Agriculture"),
}


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def read_prices(path: Path) -> pd.DataFrame:
    """A row for every month, a column for every idea's price index."""
    with zipfile.ZipFile(path) as archive:
        strings = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        sheet = ET.fromstring(archive.read("xl/worksheets/sheet3.xml"))
    texts = ["".join(t.text or "" for t in item.iter(f"{NS}t")) for item in strings]
    cells = {}
    for cell in sheet.iter(f"{NS}c"):
        value = cell.findtext(f"{NS}v")
        if value is not None:
            cells[cell.attrib["r"]] = texts[int(value)] if cell.get("t") == "s" else value
    for place, title in COLUMNS.values():
        if not cells.get(place, "").startswith(title):
            raise ValueError(f"column {place} is not {title}")
    rows = {
        pd.Period(text.replace("M", "-"), "M"): [
            float(cells[COLUMNS[idea][0][0] + place[1:]]) for idea in REASONS
        ]
        for place, text in cells.items()
        if re.fullmatch(r"A\d+", place) and re.fullmatch(r"\d{4}M\d\d", text)
    }
    return pd.DataFrame.from_dict(rows, orient="index", columns=list(REASONS))


def load(
    industry_zip: Path, factor_zip: Path, prices_xlsx: Path
) -> tuple[IndustryPanel, pd.DataFrame]:
    _check(prices_xlsx, PRICES_SHA256)
    industries = build_panel(
        _library_text(industry_zip, INDUSTRY_SHA256), _library_text(factor_zip, FACTOR_SHA256)
    )
    return industries, read_prices(prices_xlsx)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("industry_zip", "factor_zip", "prices_xlsx", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    target = args.out / "result.json"
    if target.exists():
        raise SystemExit(f"{target} exists; this batch runs once")
    result = run_once(*load(args.industry_zip, args.factor_zip, args.prices_xlsx))
    args.out.mkdir(parents=True, exist_ok=True)
    target.write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
