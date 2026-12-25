"""The committed dividend table agrees with its reviewed filings (ADR-477)."""

import csv
import gzip
import json
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence" / "ADR-477"


def _rows() -> dict[tuple[str, str], dict[str, str]]:
    with gzip.open(EVIDENCE / "dividends.csv.gz", "rt") as handle:
        return {(r["class_key"], r["quarter_end"]): r for r in csv.DictReader(handle)}


def _reviewed() -> list[dict[str, object]]:
    return json.loads((EVIDENCE / "reviewed.json").read_text())["dividends"]


def test_every_reviewed_quarter_is_in_the_table_and_marked_as_filed() -> None:
    rows = _rows()
    for entry in _reviewed():
        row = rows[str(entry["class_key"]), str(entry["quarter_end"])]
        assert row["source"] == "filing"
        assert row["status"] == "used"


def test_reviewed_quarters_name_an_sec_filing() -> None:
    for entry in _reviewed():
        assert str(entry["source"]).startswith("https://www.sec.gov/Archives/edgar/data/")


def test_dividends_are_never_negative_and_review_is_rare() -> None:
    rows = list(_rows().values())
    assert all(float(r["dividend"]) >= 0 for r in rows)
    assert sum(r["status"] == "review" for r in rows) < 10
