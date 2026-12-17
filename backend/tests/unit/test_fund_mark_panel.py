"""ADR-474 section 5: matching printed holdings to share classes."""

import pytest

from app.data.fund_mark_panel import Alias, Observation, match_marks
from app.data.fund_schedules import ImpliedPrice


def _o(
    family: str, issuer: str, price: float, letter: str = "", isin: str | None = None, doc: str = ""
) -> Observation:
    return Observation(family, doc or family, issuer, letter, isin, ImpliedPrice(price, 0.001))


NIKE = Alias("nike-b", "nike", "b", "2011-06", "2026-06")


def test_a_letter_and_a_bare_name_both_match_the_only_class() -> None:
    marks = match_marks([_o("a", "nike", 50.0, "b"), _o("b", "nike", 50.0)], [NIKE], "2013-05")
    assert (marks["nike-b"].status, marks["nike-b"].price) == ("admitted", 50.0)


def test_another_class_of_the_same_issuer_is_not_used() -> None:
    rows = [_o("a", "nike", 80.0, "a"), _o("b", "nike", 80.0, "a")]
    assert match_marks(rows, [NIKE], "2013-05")["nike-b"].status == "missing"


def test_bare_names_for_two_classes_in_one_document_are_ambiguous() -> None:
    rows = [_o("a", "nike", 50.0), _o("a", "nike", 80.0), _o("b", "nike", 50.0, "b")]
    assert match_marks(rows, [NIKE], "2013-05")["nike-b"].status == "single_family"


def test_an_isin_carries_the_letter_between_documents() -> None:
    fox = [
        Alias("fox-a", "fox", "a", "2019-04", "2026-06"),
        Alias("fox-b", "fox", "b", "2019-04", "2026-06"),
    ]
    rows = [
        _o("a", "fox", 30.0, "a", "US1"),
        _o("a", "fox", 29.0, "b", "US2"),
        _o("b", "fox", 30.0, "", "US1"),
        _o("b", "fox", 29.0, "", "US2"),
    ]
    marks = match_marks(rows, fox, "2022-06")
    assert (marks["fox-a"].price, marks["fox-b"].price) == (30.0, 29.0)
    no_isin = [_o("b", "fox", 30.0), _o("c", "fox", 30.0)]
    assert match_marks(no_isin, fox, "2022-06")["fox-a"].status == "missing"


def test_an_isin_with_two_letters_is_not_trusted() -> None:
    rows = [
        _o("a", "nike", 50.0, "a", "US1"),
        _o("b", "nike", 50.0, "b", "US1"),
        _o("c", "nike", 50.0, "", "US1"),
    ]
    marks = match_marks(rows, [NIKE], "2013-05")
    assert marks["nike-b"].families == ("b", "c")


def test_an_alias_applies_only_in_its_own_months() -> None:
    gas = [
        Alias("nicor", "nicor", "", "2011-06", "2011-11"),
        Alias("agl", "agl resources", "", "2011-06", "2016-06"),
    ]
    rows = [_o("a", "nicor", 50.0), _o("b", "nicor", 50.0)]
    assert match_marks(rows, gas, "2011-11")["nicor"].status == "admitted"
    assert "nicor" not in match_marks(rows, gas, "2011-12")


def test_one_name_for_two_classes_in_one_month_is_refused() -> None:
    clash = [NIKE, Alias("other", "nike", "b", "2012-01", "2013-12")]
    with pytest.raises(ValueError, match="nike"):
        match_marks([], clash, "2013-05")
    match_marks([], clash, "2014-01")
