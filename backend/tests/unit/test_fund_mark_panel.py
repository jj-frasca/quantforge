"""ADR-474 section 5: matching printed holdings to share classes."""

import pytest

from app.data.fund_mark_panel import (
    Alias,
    Observation,
    bound_observations,
    match_marks,
    months_between,
)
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


def test_a_row_too_coarse_to_price_does_not_make_a_name_ambiguous() -> None:
    """Newell 2018-06: a small holding gave 24.39 +/- 1.39 beside 25.79 rows in the same report."""
    coarse = Observation("a", "a", "nike", "", None, ImpliedPrice(24.39, 1.388))
    rows = [_o("a", "nike", 25.79), coarse, _o("b", "nike", 25.79, "b")]
    mark = match_marks(rows, [NIKE], "2018-06")["nike-b"]
    assert (mark.status, mark.price) == ("admitted", 25.79)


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


def test_an_alias_without_a_letter_takes_any_letter() -> None:
    chipotle = Alias("cmg", "chipotle mexican grill", "", "2011-06", "2026-06")
    rows = [_o("a", chipotle.issuer, 400.0, "a"), _o("b", chipotle.issuer, 400.0)]
    assert match_marks(rows, [chipotle], "2013-05")["cmg"].status == "admitted"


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


def test_two_securities_under_one_name_are_a_conflict() -> None:
    rows = [_o("a", "nike", 50.0, "", "US1"), _o("b", "nike", 50.0, "", "US2")]
    mark = match_marks(rows, [NIKE], "2013-05")["nike-b"]
    assert (mark.status, mark.price) == ("conflict", None)


def _document(family: str, scale: float = 1.0, n: int = 60, doc: str = "") -> list[Observation]:
    """A schedule whose prices move by a different amount per holding when ``scale`` is not 1."""
    return [
        _o(family, f"issuer {i}", (20.0 + i) * (scale if i % 2 else 1 / scale), doc=doc)
        for i in range(n)
    ]


def test_schedules_that_match_the_month_are_kept() -> None:
    rows = [*_document("a"), *_document("b")]
    assert bound_observations(rows) == rows


def test_an_older_schedule_inside_a_filing_is_dropped_whole() -> None:
    current = [*_document("a"), *_document("b")]
    stale = [*_document("c", 1.2), _o("c", "departed", 123.68)]
    assert bound_observations([*current, *stale]) == current


def test_two_old_schedules_cannot_confirm_a_departed_member() -> None:
    current = [*_document("a"), *_document("b")]
    stale = [
        row
        for family in ("c", "d")
        for row in [*_document(family, 1.2), _o(family, "departed", 123.68)]
    ]
    gone = Alias("gone", "departed", "", "2011-06", "2026-06")
    assert match_marks([*current, *stale], [gone], "2012-08")["gone"].status == "admitted"
    kept = bound_observations([*current, *stale])
    assert match_marks(kept, [gone], "2012-08")["gone"].status == "missing"


def test_one_filing_keeps_its_current_schedule_and_loses_the_old_one() -> None:
    other = _document("b")
    mixed = [*_document("a", n=60), *_document("a", 1.2, n=60)]
    kept = [o for o in bound_observations([*other, *mixed]) if o.family == "a"]
    assert kept
    assert all(o in _document("a") for o in kept)


def test_a_schedule_with_too_few_known_neighbours_is_dropped() -> None:
    rows = [*_document("a"), *_document("b"), _o("c", "issuer 1", 21.0)]
    assert [o for o in bound_observations(rows) if o.family == "c"] == []


def test_expected_months_do_not_depend_on_what_was_found() -> None:
    assert months_between("2011-11", "2012-02") == ["2011-11", "2011-12", "2012-01", "2012-02"]
    assert len(months_between("2011-06", "2026-06")) == 181


@pytest.mark.parametrize("bad", ["2012-13", "2012-1", "2012"])
def test_a_malformed_month_is_refused(bad: str) -> None:
    with pytest.raises(ValueError, match="YYYY-MM"):
        months_between("2011-01", bad)


def test_a_printed_letter_outranks_a_bare_name() -> None:
    """Two funds printed Comcast's special class without a letter beside its class A."""
    rows = [
        _o("a", "nike", 50.0, "b"),
        _o("b", "nike", 50.0, "b"),
        _o("a", "nike", 48.0, doc="a2"),
        _o("b", "nike", 48.0, doc="b2"),
    ]
    mark = match_marks(rows, [NIKE], "2013-05")["nike-b"]
    assert (mark.status, mark.price) == ("admitted", 50.0)
