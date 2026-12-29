"""The committed ADR-474 alias table names only known classes, never two at once."""

import json
from pathlib import Path

import pytest

from app.data.fund_mark_panel import Alias, match_marks
from app.research.cross_sectional.adr454_classes import class_keys, load_class_links

EVIDENCE = Path(__file__).parents[3] / "docs/evidence"


@pytest.fixture(scope="module")
def aliases() -> list[Alias]:
    table = json.loads((EVIDENCE / "ADR-474/aliases.json").read_text())
    return [Alias(**a) for a in table["aliases"]]


@pytest.fixture(scope="module")
def known() -> set[str]:
    years = json.loads((EVIDENCE / "ADR-454/membership-2011-2026.json").read_text())["years"]
    rows = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in years.items()}
    return set(class_keys(rows, load_class_links(EVIDENCE / "ADR-454/class-links.json")).ciks)


def test_every_class_has_an_alias_and_every_alias_a_class(
    aliases: list[Alias], known: set[str]
) -> None:
    assert {a.class_key for a in aliases} == known


def test_no_printed_name_fits_two_classes_in_any_month(aliases: list[Alias]) -> None:
    for year in range(2011, 2027):
        for month in range(1, 13):
            match_marks([], aliases, f"{year}-{month:02d}")


def test_aliases_stay_inside_the_window(aliases: list[Alias]) -> None:
    assert all("2011-06" <= a.first <= a.last <= "2026-06" for a in aliases)
    assert all(
        (len(a.share_class) <= 1 and a.share_class.isalpha()) or not a.share_class for a in aliases
    )


@pytest.mark.parametrize(
    ("issuer", "month", "key"),
    [
        ("chubb", "2013-06", "0000020171:CB"),
        ("chubb", "2015-12", "0000020171:CB"),
        # ACE closed its purchase of Chubb on 2016-01-15 and took the name.
        ("chubb", "2016-01", "0000896159:ACE"),
        ("chubb", "2017-06", "0000896159:ACE"),
        ("broadcom", "2013-06", "0001054374:BRCM"),
        ("broadcom", "2017-06", "0001441634:AVGO"),
        ("ingersoll rand", "2019-06", "0001466258:IR"),
        ("ingersoll rand", "2021-06", "0001699150:IR"),
        ("arconic", "2016-12", "0000004281:AA"),
        # Funds still printed the old name at the first June after a rename.
        ("wyndham worldwide", "2018-06", "0001361658:WYN"),
        ("apollo group", "2014-06", "0000929887:APOL"),
    ],
)
def test_a_reused_name_follows_the_company_that_had_it(
    aliases: list[Alias], issuer: str, month: str, key: str
) -> None:
    named = {a.class_key for a in aliases if a.issuer == issuer and a.first <= month <= a.last}
    assert named == {key}


@pytest.mark.parametrize(
    ("issuer", "month"), [("alcoa", "2016-12"), ("gannett", "2015-06"), ("arconic", "2020-06")]
)
def test_a_separated_company_that_took_the_name_is_not_the_parent(
    aliases: list[Alias], issuer: str, month: str
) -> None:
    assert not [a for a in aliases if a.issuer == issuer and a.first <= month <= a.last]


def test_a_class_still_in_the_index_has_a_name_in_every_month_it_is_held(
    aliases: list[Alias],
) -> None:
    """Amazon's name ended in 2021-06 by mistake, and five memberships had no prices."""
    years = json.loads((EVIDENCE / "ADR-454/membership-2011-2026.json").read_text())["years"]
    rows = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in years.items()}
    keys = class_keys(rows, load_class_links(EVIDENCE / "ADR-454/class-links.json"))
    current = {keys.by_row[2026, ticker] for ticker, _ in rows[2026]}
    held: dict[str, set[str]] = {}
    for (year, _), key in keys.by_row.items():
        if key in current and year < 2026:
            held.setdefault(key, set()).update(
                f"{year + (m > 12)}-{(m - 1) % 12 + 1:02d}" for m in range(6, 19)
            )
    named = {
        (key, month)
        for key, months in held.items()
        for month in months
        if any(a.class_key == key and a.first <= month <= a.last for a in aliases)
    }
    assert {(k, m) for k, months in held.items() for m in months} - named == set()


def test_a_bare_name_never_shares_its_months_with_another_class(aliases: list[Alias]) -> None:
    """Bare rows count only for an issuer with one class that month; WBD lost 2022-04..06 so."""
    overlaps = {
        (bare.issuer, bare.class_key, other.class_key)
        for bare in aliases
        if not bare.share_class
        for other in aliases
        if other.issuer == bare.issuer
        and other.class_key != bare.class_key
        and max(bare.first, other.first) <= min(bare.last, other.last)
    }
    assert overlaps == set()
