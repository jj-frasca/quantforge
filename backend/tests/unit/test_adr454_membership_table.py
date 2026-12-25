"""The committed ADR-454 membership table carries the registrant of each listed issuer (ADR-466)."""

import json
from pathlib import Path

import pytest

from app.research.cross_sectional.adr454_classes import ClassKeys, class_keys, load_class_links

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


def committed_keys() -> ClassKeys:
    membership = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in YEARS.items()}
    return class_keys(membership, load_class_links(EVIDENCE / "class-links.json"))


def test_medtronic_keeps_one_class_while_its_registrant_changes_in_2016() -> None:
    keys = committed_keys()
    assert {keys.key(y, "MDT") for y in range(2011, 2027)} == {"0000064670:MDT"}
    assert keys.ciks["0000064670:MDT"] == ("0000064670", "0001613103")


def test_amd_has_two_holding_episodes_and_no_membership_between_them() -> None:
    keys = committed_keys()
    assert {keys.key(y, "AMD") for y in range(2011, 2014)} == {"0000002488:AMD"}
    assert not [y for y in (2014, 2015, 2016) if (y, "AMD") in keys.by_row]
    assert {keys.key(y, "AMD") for y in range(2017, 2027)} == {"0000002488:AMD@2017"}


def test_issuers_that_left_and_returned_are_the_ten_in_the_source_checklist() -> None:
    years: dict[str | None, set[int]] = {}
    for year, snapshot in YEARS.items():
        for _, cik, *_ in snapshot["rows"]:
            years.setdefault(cik, set()).add(int(year))
    returned = {cik for cik, held in years.items() if len(held) <= max(held) - min(held)}
    assert returned == {
        "0000002488",  # AMD
        "0000033213",  # EQT
        "0000097210",  # TER
        "0000895126",  # CHK, EXE
        "0000898293",  # JBL
        "0001004980",  # PCG
        "0001274494",  # FSLR
        "0001283699",  # PCS, TMUS
        "0001336920",  # SAI, LDOS
        "0001418135",  # DPS, KDP
    }
