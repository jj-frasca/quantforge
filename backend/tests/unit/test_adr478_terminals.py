"""The committed terminal table covers every class that lacks a June-end price (ADR-478)."""

import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

from app.research.cross_sectional.adr454_classes import class_keys, load_class_links

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence"


def _table() -> dict[str, list[dict[str, object]]]:
    table: dict[str, list[dict[str, object]]] = json.loads(
        (EVIDENCE / "ADR-478" / "terminals.json").read_text()
    )
    return table


def _without_june_end() -> set[str]:
    marks: dict[str, set[str]] = defaultdict(set)
    for path in (EVIDENCE / "ADR-474").glob("marks-*.csv.gz"):
        with gzip.open(path, "rt") as handle:
            for row in csv.DictReader(handle):
                marks[row["class_key"]].add(row["month"])
    years = json.loads((EVIDENCE / "ADR-454/membership-2011-2026.json").read_text())["years"]
    rows = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in years.items()}
    keys = class_keys(rows, load_class_links(EVIDENCE / "ADR-454/class-links.json"))
    return {
        key
        for (year, _), key in keys.by_row.items()
        if year < 2026 and f"{year + 1}-06" not in marks[key]
    }


def test_every_class_without_a_june_end_price_is_classified_once() -> None:
    table = _table()
    listed = [str(e["class_key"]) for e in [*table["terminals"], *table["pending"]]]
    assert len(listed) == len(set(listed))
    assert _without_june_end() <= set(listed)


def test_every_terminal_names_an_sec_filing() -> None:
    for entry in _table()["terminals"]:
        assert str(entry["source"]).startswith("https://www.sec.gov/Archives/edgar/data/")


def test_every_valued_terminal_is_near_the_last_price() -> None:
    values = json.loads((EVIDENCE / "ADR-478" / "values.json").read_text())["values"]
    valued = {v["class_key"]: v for v in values if v["value"] is not None}
    assert len(valued) > 80
    outside = {k for k, v in valued.items() if not 0.7 < v["value_over_last_price"] < 1.6}
    # WBD has no admitted mark for 2022-04..06, so Series C is valued at July's mark.
    assert outside == {"0001437107:DISCK"}
    assert valued["0001437107:DISCK"]["month"] == "2022-07"
