"""The committed ADR-479 table covers every step of ADR-475 and every ADR-478 ending."""

import csv
import gzip
import json
from collections import Counter
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence"


def _rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for path in sorted((EVIDENCE / "ADR-479").glob("returns-*.csv.gz")):
        with gzip.open(path, "rt") as handle:
            rows += csv.DictReader(handle)
    return rows


def test_every_step_between_marks_and_every_ending_is_in_the_table() -> None:
    rows = _rows()
    examined = json.loads((EVIDENCE / "ADR-475" / "splits.json").read_text())["steps_examined"]
    endings = json.loads((EVIDENCE / "ADR-478" / "values.json").read_text())["values"]
    kinds = Counter(r["ending"] for r in rows)
    assert kinds["0"] == examined
    assert kinds["1"] == len(endings)


def test_a_class_that_stops_before_a_june_has_an_ending_or_a_pending_reason() -> None:
    last: dict[str, str] = {}
    for r in _rows():
        last[r["class_key"]] = max(last.get(r["class_key"], ""), r["by"])
    table = json.loads((EVIDENCE / "ADR-478" / "terminals.json").read_text())
    known = {e["class_key"] for e in [*table["terminals"], *table["pending"]]}
    stray = [k for k, m in last.items() if not m.endswith("-06") and k not in known]
    assert stray == []


def test_an_uncomputed_return_always_says_why() -> None:
    for r in _rows():
        if not r["gross"]:
            assert "unpriced" in r["flags"]
