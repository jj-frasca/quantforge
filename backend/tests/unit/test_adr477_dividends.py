"""The committed dividend table agrees with its reviewed filings (ADR-477)."""

import csv
import gzip
import json
from pathlib import Path
from typing import Any

import pytest

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence" / "ADR-477"


def _rows() -> dict[tuple[str, str], dict[str, str]]:
    with gzip.open(EVIDENCE / "dividends.csv.gz", "rt") as handle:
        return {(r["class_key"], r["quarter_end"]): r for r in csv.DictReader(handle)}


def _reviewed(part: str = "dividends") -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = json.loads((EVIDENCE / "reviewed.json").read_text())[part]
    return entries


def test_every_reviewed_quarter_is_in_the_table_and_marked_as_filed() -> None:
    rows = _rows()
    for entry in _reviewed():
        row = rows[str(entry["class_key"]), str(entry["quarter_end"])]
        assert row["source"] == "filing"
        assert row["status"] == "used"


def test_reviewed_quarters_name_an_sec_filing() -> None:
    for entry in _reviewed() + _reviewed("periods"):
        assert str(entry["source"]).startswith("https://www.sec.gov/Archives/edgar/data/")


def test_dividends_are_never_negative_and_review_is_rare() -> None:
    rows = list(_rows().values())
    assert all(float(r["dividend"]) >= 0 for r in rows)
    assert sum(r["status"] == "review" for r in rows) < 10


def test_every_quarter_read_from_an_annual_report_replaces_the_tags() -> None:
    rows = _rows()
    stated = {(e["class_key"], q) for e in _reviewed("periods") for q in e["quarters"]}
    assert len(stated) == sum(len(e["quarters"]) for e in _reviewed("periods"))
    missing = {k for k in stated if k not in rows}
    assert not missing
    assert {rows[k]["source"] for k in stated} == {"filing"}


def test_preferred_dividends_and_quarterly_rates_are_read_as_the_filings_state_them() -> None:
    rows = _rows()

    def year(key: str, *months: str) -> float:
        return sum(float(rows[key, m]["dividend"]) for m in months)

    calendar = ("2014-03", "2014-06", "2014-09", "2014-12")
    assert year("0000719739:SIVB", "2022-03", "2022-06", "2022-09", "2022-12") == 0
    assert year("0000849213:PCL", *calendar) == pytest.approx(1.76)
    assert year("0001524472:XYL", *calendar) == pytest.approx(0.512)
    # $0.33 a quarter before the four-for-one split of March 2015.
    assert year("0001403161:V", "2013-03") == pytest.approx(0.0825)
