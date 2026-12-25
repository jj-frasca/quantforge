"""One stable key per share class across snapshots (ADR-467)."""

import json
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.cross_sectional.adr454_classes import ClassLink, class_keys, load_class_links

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence" / "ADR-454"
A, B, C = "0000000001", "0000000002", "0000000003"

Snapshots = dict[int, list[tuple[str, str | None]]]


def link(year: int, before: tuple[str, str], after: tuple[str, str]) -> ClassLink:
    return ClassLink(year=year, predecessor=before, successor=after, evidence="https://sec.gov/x")


def test_an_unchanged_row_keeps_its_first_key() -> None:
    keys = class_keys({2011: [("T", A)], 2012: [("T", A)]}, [])
    assert keys.key(2011, "T") == keys.key(2012, "T") == f"{A}:T"


def test_a_rename_of_an_issuers_only_class_keeps_the_key() -> None:
    snapshots: Snapshots = {2011: [("VIA.B", A)], 2012: [("VIAB", A)], 2013: [("VIAB", A)]}
    keys = class_keys(snapshots, [])
    assert {keys.key(y, t) for y, [(t, _)] in snapshots.items()} == {f"{A}:VIA.B"}


def test_a_reused_ticker_of_another_issuer_is_another_class() -> None:
    keys = class_keys({2011: [("GAS", A)], 2012: [("GAS", B)]}, [])
    assert (keys.key(2011, "GAS"), keys.key(2012, "GAS")) == (f"{A}:GAS", f"{B}:GAS")


def test_a_ticker_that_moves_to_a_new_class_of_the_same_issuer_is_split() -> None:
    # Google 2014: class A moved from GOOG to GOOGL, and the new class C took GOOG.
    snapshots: Snapshots = {
        2013: [("GOOG", A)],
        2014: [("GOOG", A), ("GOOGL", A)],
        2015: [("GOOGL", A), ("GOOG", A)],
    }
    keys = class_keys(snapshots, [link(2014, (A, "GOOG"), (A, "GOOGL"))])

    assert keys.key(2013, "GOOG") == keys.key(2014, "GOOGL") == keys.key(2015, "GOOGL")
    assert keys.key(2014, "GOOG") == keys.key(2015, "GOOG") == f"{A}:GOOG@2014"


def test_a_successor_registrant_keeps_the_key_and_both_ciks() -> None:
    snapshots: Snapshots = {2019: [("DIS", A)], 2020: [("DIS", B)]}
    keys = class_keys(snapshots, [link(2020, (A, "DIS"), (B, "DIS"))])

    assert keys.key(2020, "DIS") == f"{A}:DIS"
    assert keys.ciks[f"{A}:DIS"] == (A, B)


def test_a_rename_is_not_inferred_for_an_issuer_with_two_classes() -> None:
    keys = class_keys({2021: [("DISCA", A), ("DISCK", A)], 2022: [("WBD", A)]}, [])
    assert keys.key(2022, "WBD") == f"{A}:WBD"


def test_a_member_that_returns_after_a_gap_starts_a_new_key() -> None:
    keys = class_keys({2011: [("T", A)], 2012: [("U", B)], 2013: [("T", A)]}, [])
    assert (keys.key(2011, "T"), keys.key(2013, "T")) == (f"{A}:T", f"{A}:T@2013")


def test_an_unresolved_row_has_no_class_key() -> None:
    keys = class_keys({2011: [("EP", None)]}, [])
    with pytest.raises(KeyError):
        keys.key(2011, "EP")


@pytest.mark.parametrize(
    ("links", "message"),
    [
        ([link(2012, (A, "X"), (B, "T"))], "no predecessor"),
        ([link(2012, (A, "T"), (B, "X"))], "no successor"),
        ([link(2013, (A, "T"), (B, "T"))], "consecutive"),
        ([link(2012, (A, "T"), (B, "T")), link(2012, (A, "T"), (C, "V"))], "twice"),
        ([link(2012, (A, "T"), (B, "T")), link(2012, (A, "U"), (B, "T"))], "twice"),
    ],
)
def test_links_that_do_not_fit_the_table_are_refused(links: list[ClassLink], message: str) -> None:
    snapshots: Snapshots = {
        2011: [("T", A), ("U", A)],
        2012: [("T", B), ("V", C)],
    }
    with pytest.raises(ValueError, match=message):
        class_keys(snapshots, links)


def test_a_link_needs_evidence() -> None:
    with pytest.raises(ValueError, match="evidence"):
        ClassLink(year=2012, predecessor=(A, "T"), successor=(B, "T"), evidence="")


rows = st.lists(
    st.tuples(st.sampled_from("TUVW"), st.sampled_from([A, B, C, None])),
    unique_by=lambda r: r[0],
)


@given(st.lists(rows, min_size=1, max_size=5))
def test_keys_never_merge_two_rows_of_one_snapshot(history: list[list[tuple[str, str]]]) -> None:
    snapshots: Snapshots = {2011 + n: list(r) for n, r in enumerate(history)}
    keys = class_keys(snapshots, [])
    for year, snapshot in snapshots.items():
        resolved = [(t, c) for t, c in snapshot if c]
        assert len({keys.key(year, t) for t, _ in resolved}) == len(resolved)
        assert all(c in keys.ciks[keys.key(year, t)] for t, c in resolved)


def committed() -> Snapshots:
    years = json.loads((EVIDENCE / "membership-2011-2026.json").read_text())["years"]
    return {int(y): [(t, c) for t, c, _ in v["rows"]] for y, v in years.items()}


def test_committed_links_give_each_known_class_one_key() -> None:
    keys = class_keys(committed(), load_class_links(EVIDENCE / "class-links.json"))

    def same(*points: tuple[int, str]) -> bool:
        return len({keys.key(y, t) for y, t in points}) == 1

    assert same((2011, "VIA.B"), (2012, "VIAB"), (2019, "VIAB"))
    assert same((2011, "GOOG"), (2014, "GOOGL"), (2016, "GOOGL"), (2025, "GOOGL"))
    assert same((2014, "GOOG"), (2016, "GOOG"), (2025, "GOOG"))
    assert same((2016, "UA"), (2017, "UAA"), (2021, "UAA"))
    assert same((2019, "DIS"), (2020, "DIS"))
    assert same((2011, "WPI"), (2014, "ACT"), (2015, "AGN"), (2019, "AGN"))
    assert same((2021, "FB"), (2022, "META"))
    assert same((2013, "NWSA"), (2014, "FOXA"), (2018, "FOXA"))
    assert same((2011, "BRK.B"), (2015, "BRK-B"), (2025, "BRK.B"))

    assert not same((2011, "GAS"), (2012, "GAS"))
    assert not same((2013, "GOOG"), (2014, "GOOG"))
    assert not same((2016, "UA"), (2017, "UA"))
    assert not same((2013, "NWSA"), (2014, "NWSA"))
    assert not same((2018, "FOXA"), (2019, "FOXA"))
    assert not same((2014, "AGN"), (2015, "AGN"))
    assert not same((2015, "CB"), (2016, "CB"))
    assert not same((2016, "JCI"), (2017, "JCI"))
    assert not same((2019, "IR"), (2020, "IR"))


def test_every_same_ticker_registrant_change_is_linked_or_listed_as_different() -> None:
    audit = json.loads((EVIDENCE / "registrant-audit.json").read_text())
    table = json.loads((EVIDENCE / "class-links.json").read_text())
    linked = {(x["year"], x["successor"][1]) for x in table["links"]}
    different = {(x["year"], x["ticker"]) for x in table["different_classes"]}
    changes = {(int(c["to"]), c["ticker"]) for c in audit["same_ticker_cik_changes"]}

    assert changes <= linked | different
    assert not linked & different
