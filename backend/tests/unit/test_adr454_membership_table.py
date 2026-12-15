"""The committed ADR-454 membership table carries the registrant of each listed issuer (ADR-466)."""

import json
from pathlib import Path

import pytest

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence" / "ADR-454"
YEARS = json.loads((EVIDENCE / "membership-2011-2026.json").read_text())["years"]
OVERRIDES = json.loads((EVIDENCE / "membership-overrides.json").read_text())["overrides"]


def row(year: int, ticker: str) -> list[str | None]:
    [found] = [r for r in YEARS[str(year)]["rows"] if r[0] == ticker]
    return list(found)


@pytest.mark.parametrize(
    ("year", "ticker", "cik"),
    [
        (2013, "NWSA", "0001308161"),  # the old News Corp
        (2014, "NWSA", "0001564708"),  # the 2013 spin-off, same name and ticker
        (2011, "ESRX", "0000885721"),
        (2014, "NAVI", "0001593538"),
        (2015, "MDT", "0000064670"),  # successor had no eligible 10-K yet
        (2016, "MDT", "0001613103"),
        (2019, "DIS", "0001001039"),  # successor had no eligible 10-K yet
        (2020, "DIS", "0001744489"),
        (2019, "FOXA", "0001754301"),  # a spin-off never uses its former parent
        (2020, "VIAC", "0000813828"),
        (2022, "APA", "0001841666"),
    ],
)
def test_member_points_to_the_registrant_of_the_listed_issuer(
    year: int, ticker: str, cik: str
) -> None:
    assert row(year, ticker)[1] == cik


def test_every_override_is_applied_and_names_its_evidence() -> None:
    assert len({(o["year"], o["token"]) for o in OVERRIDES}) == len(OVERRIDES)
    for override in OVERRIDES:
        assert row(override["year"], override["symbol"])[1:] == [override["cik"], "dated override"]
        assert override["revid"] == YEARS[str(override["year"])]["revid"]
        assert override["reason"]
        assert "sec.gov" in override["evidence"] or override["evidence"].startswith("as for")


def test_the_audit_matches_the_committed_table() -> None:
    audit = json.loads((EVIDENCE / "registrant-audit.json").read_text())
    for year, rows in audit["no_eligible_10k"].items():
        for item in rows:
            assert row(int(year), item["ticker"])[1] == item["cik"]
    assert sum(len(rows) for rows in audit["no_eligible_10k"].values()) == 21


def test_every_member_year_has_a_registrant() -> None:
    assert {y: v["unresolved"] for y, v in YEARS.items() if v["unresolved"]} == {}
    assert row(2011, "EP")[1:] == ["0001066107", "hand map"]
    assert row(2013, "JCP")[1:] == ["0001166126", "hand map"]
    assert row(2013, "JDSU")[1:] == ["0000912093", "hand map"]
