"""The committed split tables are consistent with each other and with the marks (ADR-475)."""

import csv
import gzip
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import pytest

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence"


@pytest.fixture(scope="module")
def marks() -> dict[str, dict[str, float]]:
    found: dict[str, dict[str, float]] = defaultdict(dict)
    for path in (EVIDENCE / "ADR-474").glob("marks-*.csv.gz"):
        with gzip.open(path, "rt") as handle:
            for row in csv.DictReader(handle):
                found[row["class_key"]][row["month"]] = float(row["price"])
    return found


def _steps() -> list[tuple[str, str, str, float]]:
    splits = json.loads((EVIDENCE / "ADR-475" / "splits.json").read_text())
    reviewed = json.loads((EVIDENCE / "ADR-475" / "reviewed.json").read_text())
    return [(e["class_key"], e["after"], e["by"], e["ratio"]) for e in splits["accepted"]] + [
        (e["class_key"], e["after"], e["by"], float(Fraction(e["ratio"])))
        for e in reviewed["splits"]
    ]


def test_no_split_is_counted_twice() -> None:
    steps = [step[:3] for step in _steps()]
    assert len(steps) == len(set(steps)) > 100


def test_every_split_lies_between_two_consecutive_marks(
    marks: dict[str, dict[str, float]],
) -> None:
    for key, after, by, _ in _steps():
        months = sorted(marks[key])
        assert months[months.index(after) + 1] == by


def test_prices_are_continuous_once_splits_are_undone(
    marks: dict[str, dict[str, float]],
) -> None:
    moved = {
        (key, by): marks[key][by] / marks[key][after] * ratio for key, after, by, ratio in _steps()
    }
    separations = json.loads((EVIDENCE / "ADR-476" / "separations.json").read_text())
    separated = {(e["class_key"], e["by"]) for e in separations["separations"]}
    assert {k for k, c in moved.items() if not 0.6 < c < 1.65} <= separated


def test_reviewed_splits_name_an_sec_filing() -> None:
    reviewed = json.loads((EVIDENCE / "ADR-475" / "reviewed.json").read_text())
    for entry in reviewed["splits"]:
        assert entry["source"].startswith("https://www.sec.gov/Archives/edgar/data/")
