"""The committed separations explain the parent's price change (ADR-476)."""

import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence" / "ADR-476"


@pytest.fixture(scope="module")
def separations() -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = json.loads((EVIDENCE / "separations.json").read_text())[
        "separations"
    ]
    return found


def test_every_ratio_is_positive_and_names_an_sec_filing() -> None:
    table = json.loads((EVIDENCE / "distributions.json").read_text())["distributions"]
    assert len(table) > 100
    for entry in table:
        assert Fraction(entry["ratio"]) > 0
        assert entry["source"].startswith("https://www.sec.gov/Archives/edgar/data/")


def test_every_separation_has_a_price(separations: list[dict[str, Any]]) -> None:
    assert [e["child"] for e in separations if e["value_per_old_share"] is None] == []


def test_no_company_is_received_twice_in_one_step(separations: list[dict[str, Any]]) -> None:
    steps = [(e["class_key"], e["by"], e["child"]) for e in separations]
    assert len(steps) == len(set(steps))


def test_the_value_received_explains_the_fall(separations: list[dict[str, Any]]) -> None:
    total: dict[tuple[str, str], float] = defaultdict(float)
    for e in separations:
        total[e["class_key"], e["by"]] += e["value_share_of_old_price"]
    for e in separations:
        # Wide, because the market also moves: March 2020 and the rebound after it are in here.
        assert 0.75 < e["parent_change"] + total[e["class_key"], e["by"]] < 1.4, e["class_key"]
