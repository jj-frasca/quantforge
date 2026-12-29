"""The committed terminal table covers every class that lacks a June-end price (ADR-478)."""

import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

from app.research.cross_sectional.adr454_calendar import load_pinned_calendar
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


def test_no_class_has_a_month_end_price_after_it_ended() -> None:
    """Old Chubb once had ACE's January 2016 price, because ACE took the name that month."""
    sessions = load_pinned_calendar(EVIDENCE.parents[1]).sessions
    last_session = {day.strftime("%Y-%m"): day.date().isoformat() for day in sessions}
    ended = {str(e["class_key"]): str(e["effective_by"]) for e in _table()["terminals"]}
    late = []
    for path in (EVIDENCE / "ADR-474").glob("marks-*.csv.gz"):
        with gzip.open(path, "rt") as handle:
            late += [
                (row["class_key"], row["month"])
                for row in csv.DictReader(handle)
                if last_session[row["month"]] > ended.get(row["class_key"], "9999")
            ]
    assert late == []


def test_every_terminal_names_an_sec_filing() -> None:
    for entry in _table()["terminals"]:
        assert str(entry["source"]).startswith("https://www.sec.gov/Archives/edgar/data/")


def test_every_valued_terminal_is_near_the_last_price() -> None:
    values = json.loads((EVIDENCE / "ADR-478" / "values.json").read_text())["values"]
    valued = {v["class_key"]: v for v in values if v["value"] is not None}
    assert len(valued) > 80
    assert all(0.7 < v["value_over_last_price"] < 1.6 for v in valued.values())
    # Series C took one WBD share on 2022-04-08; WBD's April mark exists since the alias fix.
    assert valued["0001437107:DISCK"]["month"] == "2022-04"


def test_a_contingent_right_is_reported_as_a_lower_bound() -> None:
    values = json.loads((EVIDENCE / "ADR-478" / "values.json").read_text())["values"]
    with_right = [v for v in values if v["contingent"]]
    assert with_right
    assert all(v["status"] == "lower bound" for v in with_right if v["value"] is not None)


def test_goodrich_is_valued_in_the_month_its_merger_took_effect() -> None:
    """The closing 8-K is dated 2012-08-01, but the merger took effect on 2012-07-26."""
    values = json.loads((EVIDENCE / "ADR-478" / "values.json").read_text())["values"]
    goodrich = next(v for v in values if v["class_key"] == "0000042542:GR")
    assert (goodrich["effective"], goodrich["date_basis"], goodrich["month"]) == (
        "2012-07-26",
        "legal",
        "2012-07",
    )


def test_depositary_legs_stay_unpriced_and_fund_rows_price_the_rest() -> None:
    """Revision 2: Kraft Heinz is priced from fund rows; AstraZeneca ADSs never are."""
    values = json.loads((EVIDENCE / "ADR-478" / "values.json").read_text())["values"]
    by_key = {v["class_key"]: v for v in values}
    assert by_key["0001545158:KRFT"]["priced_from_fund_rows"] == ["kraft heinz"]
    assert by_key["0000899866:ALXN"]["unpriced"] == ["astrazeneca"]
    assert by_key["0001275283:RAI"]["unpriced"] == ["british american tobacco"]


def test_every_pending_class_has_an_adr478_kind() -> None:
    """ADR-478 decision 1: a pending class is acquired, failed, still trading or unresolved."""
    kinds = {str(p["class_key"]): p.get("kind") for p in _table()["pending"]}
    assert set(kinds.values()) <= {"acquired", "failed", "still_trading", "unresolved"}
    assert kinds["0001066107:EP"] == "acquired"
    assert kinds["0001108827:QEP"] == "still_trading"
