"""Readers for the committed tables ADR-480 assembles from, on synthetic files only."""

import gzip
import json
from pathlib import Path

import pytest

from app.data.total_returns import Step
from app.research.cross_sectional.adr480_tables import (
    read_acquired,
    read_june_families,
    read_membership,
    read_steps,
)

STEPS_HEADER = "class_key,after,by,months,gross,split,separation,dividends,ending,flags\n"


def _gz(path: Path, text: str) -> Path:
    path.write_bytes(gzip.compress(text.encode()))
    return path


def test_read_steps_restores_blank_fields_and_keeps_file_order(tmp_path: Path) -> None:
    early = _gz(
        tmp_path / "a.csv.gz",
        STEPS_HEADER
        + "1:A,2011-06,2011-07,1,-0.02000000,,,0.160000,0,\n"
        + "1:A,2011-07,2011-09,2,0.05000000,2,0.5000,,0,gap;large move\n",
    )
    late = _gz(
        tmp_path / "b.csv.gz",
        STEPS_HEADER
        + "1:A,2011-09,2011-10,1,,,,,0,separation unpriced\n"
        + "2:B,2012-05,2012-08,3,,,,,1,ending unpriced\n",
    )
    steps = read_steps([early, late])
    assert steps["1:A"] == [
        Step("1:A", "2011-06", "2011-07", 1, -0.02, 1.0, 0.0, 0.16, False, ()),
        Step("1:A", "2011-07", "2011-09", 2, 0.05, 2.0, 0.5, 0.0, False, ("gap", "large move")),
        Step("1:A", "2011-09", "2011-10", 1, None, 1.0, None, 0.0, False, ("separation unpriced",)),
    ]
    assert steps["2:B"] == [
        Step("2:B", "2012-05", "2012-08", 3, None, 1.0, 0.0, 0.0, True, ("ending unpriced",))
    ]


def test_read_steps_given_out_of_order_steps_raises(tmp_path: Path) -> None:
    path = _gz(
        tmp_path / "a.csv.gz",
        STEPS_HEADER + "1:A,2011-07,2011-08,1,0.01,,,,0,\n" + "1:A,2011-06,2011-07,1,0.01,,,,0,\n",
    )
    with pytest.raises(ValueError, match="1:A"):
        read_steps([path])


def test_read_june_families_counts_june_families_only(tmp_path: Path) -> None:
    path = _gz(
        tmp_path / "marks.csv.gz",
        "class_key,month,price,band,families\n"
        "1:A,2011-06,52.62,0.0,dws+tiaa+vanguard\n"
        "1:A,2011-07,51.32,0.0,dreyfus+schwab\n"
        "2:B,2012-06,10.00,0.0,dreyfus+schwab\n",
    )
    assert read_june_families([path]) == {("1:A", "2011-06"): 3, ("2:B", "2012-06"): 2}


def test_read_acquired_keeps_pending_acquisitions_only(tmp_path: Path) -> None:
    path = tmp_path / "terminals.json"
    pending = [
        {"class_key": "1:A", "kind": "acquired"},
        {"class_key": "2:B", "kind": "still_trading"},
        {"class_key": "3:C", "kind": "failed"},
    ]
    path.write_text(json.dumps({"terminals": [], "pending": pending}))
    assert read_acquired(path) == frozenset({"1:A"})


def test_read_acquired_given_a_pending_entry_without_kind_raises(tmp_path: Path) -> None:
    path = tmp_path / "terminals.json"
    path.write_text(json.dumps({"terminals": [], "pending": [{"class_key": "1:A"}]}))
    with pytest.raises(ValueError, match="1:A"):
        read_acquired(path)


def test_read_membership_returns_ticker_and_cik_by_year(tmp_path: Path) -> None:
    path = tmp_path / "membership.json"
    years = {
        "2011": {"rows": [["MMM", "0000066740", "hand map"], ["XYZ", None, "unresolved"]]},
        "2012": {"rows": [["MMM", "0000066740", "same"]]},
    }
    path.write_text(json.dumps({"years": years}))
    assert read_membership(path) == {
        2011: [("MMM", "0000066740"), ("XYZ", None)],
        2012: [("MMM", "0000066740")],
    }
