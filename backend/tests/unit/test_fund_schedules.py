"""ADR-474: month-end marks from SEC fund schedules, admitted only when two families agree."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.fund_schedules import (
    Holding,
    ImpliedPrice,
    admit_mark,
    implied_prices,
    normalise_issuer,
    parse_schedule,
)


def _table(*rows: tuple[str, ...]) -> str:
    cells = ("".join(f"<td>{c}</td>" for c in row) for row in rows)
    return "<table>" + "".join(f"<tr>{r}</tr>" for r in cells) + "</table>"


def _schedule(unit: float, n: int = 60) -> list[Holding]:
    return [Holding(f"Issuer {i}", 1_000_000.0, 1_000_000.0 * (20 + i) / unit) for i in range(n)]


def test_rows_are_read_with_currency_signs_and_footnotes_in_their_own_cells() -> None:
    html = _table(
        ("", "Shares", "Value ($)"),
        ("Forest Laboratories, Inc.*", "29,103", "", "1,107,078"),
        ("H.J. Heinz Co.", "40,450", "$", "2,923,322", ")"),
        ("Total Common Stocks", "", "9,999,999"),
    )
    assert parse_schedule(html) == [
        Holding("Forest Laboratories, Inc.*", 29_103.0, 1_107_078.0),
        Holding("H.J. Heinz Co.", 40_450.0, 2_923_322.0),
    ]


def test_shares_may_come_before_the_name_with_a_footnote_number_between() -> None:
    html = _table(("165,465", "2", "Dean Foods Co.", "1,803,568"))
    assert parse_schedule(html) == [Holding("Dean Foods Co.", 165_465.0, 1_803_568.0)]


def test_nested_layout_tables_do_not_lose_the_outer_row() -> None:
    inner = _table(("Apple Inc.", "11,200", "5,036,416"))
    html = f"<table><tr><td>{inner}</td></tr></table>"
    assert parse_schedule(html) == [Holding("Apple Inc.", 11_200.0, 5_036_416.0)]


@pytest.mark.parametrize("unit", [1.0, 1000.0])
def test_the_unit_comes_from_the_neighbouring_rows(unit: float) -> None:
    priced = implied_prices(_schedule(unit))
    assert [round(p.price, 6) for p in priced if p] == [20.0 + i for i in range(60)]


def test_one_document_can_switch_units_between_schedules() -> None:
    priced = implied_prices(_schedule(1.0, 200) + _schedule(1000.0, 200))
    assert priced[0] is not None and priced[0].price == pytest.approx(20.0)
    assert priced[-1] is not None and priced[-1].price == pytest.approx(219.0)


def test_a_bond_schedule_has_no_usable_unit() -> None:
    bonds = [Holding(f"Note {i}", 1_000_000.0, 1_010_000.0) for i in range(60)]
    assert implied_prices(bonds) == [None] * 60


def test_the_band_covers_half_a_unit_in_each_number() -> None:
    rows = [*_schedule(1000.0), Holding("Small", 1_000.0, 50.0)]
    small = implied_prices(rows)[-1]
    assert small is not None
    assert small.price == pytest.approx(50.0)
    assert small.band == pytest.approx(0.5 + 0.025)


def _c(family: str, price: float, band: float = 0.001) -> tuple[str, ImpliedPrice]:
    return family, ImpliedPrice(price, band)


def test_two_families_admit_the_narrowest_value() -> None:
    mark = admit_mark([_c("ssga", 39.75, 0.01), _c("shelton", 39.752, 0.002)])
    assert (mark.status, mark.price) == ("admitted", 39.752)
    assert mark.families == ("shelton", "ssga")


def test_one_family_cannot_confirm_itself() -> None:
    mark = admit_mark([_c("ssga", 123.68), _c("ssga", 123.68)])
    assert (mark.status, mark.price) == ("single_family", None)


def test_a_stale_schedule_beside_a_current_one_does_not_win() -> None:
    mark = admit_mark([_c("ssga", 405.0), _c("ssga", 665.24), _c("shelton", 665.24)])
    assert (mark.status, mark.price) == ("admitted", 665.24)


def test_two_supported_values_are_a_conflict() -> None:
    mark = admit_mark([_c("a", 10.0), _c("b", 10.0), _c("a", 20.0), _c("c", 20.0)])
    assert (mark.status, mark.price) == ("conflict", None)


def test_values_one_tick_apart_are_the_same_close() -> None:
    mark = admit_mark([_c("a", 11.32, 0.0002), _c("b", 11.33, 0.0001), _c("c", 11.325, 0.0001)])
    assert (mark.status, mark.price) == ("admitted", 11.33)
    assert admit_mark([_c("a", 11.32, 0.0001), _c("b", 11.34, 0.0001)]).status == "single_family"


def test_a_wide_band_cannot_support_anything() -> None:
    mark = admit_mark([_c("a", 10.0, 0.06), _c("b", 10.0)])
    assert mark.status == "single_family"
    assert admit_mark([_c("a", 10.0, 0.06)]).status == "missing"
    assert admit_mark([]).status == "missing"


@pytest.mark.parametrize(
    ("printed", "expected"),
    [
        ("Forest Laboratories, Inc.*", ("forest laboratories", "")),
        ("Forest Laboratories, Inc., Class A", ("forest laboratories", "a")),
        ("Viacom, Inc. Cl. B (a)", ("viacom", "b")),
        ("H.J. Heinz Co.", ("hj heinz", "")),
        ("Macy\u2019s, Inc. (b)(c)", ("macys", "")),
        ("AT&amp;T Inc.", ("at and t", "")),
        ("The Hershey Company", ("hershey", "")),
    ],
)
def test_issuer_names_are_normalised(printed: str, expected: tuple[str, str]) -> None:
    assert normalise_issuer(printed) == expected


@given(
    price=st.floats(5.0, 400.0),
    shares=st.tuples(st.integers(50_000, 10**7), st.integers(50_000, 10**7)),
    units=st.tuples(st.sampled_from([1.0, 1000.0]), st.sampled_from([1.0, 1000.0])),
)
def test_two_funds_marking_the_same_close_always_agree(
    price: float, shares: tuple[int, int], units: tuple[float, float]
) -> None:
    candidates = []
    for family, n, unit in zip(("a", "b"), shares, units, strict=True):
        rows = [*_schedule(unit), Holding("X", float(n), float(round(n * price / unit)))]
        implied = implied_prices(rows)[-1]
        assert implied is not None
        assert abs(implied.price - price) <= implied.band * (1 + 1e-9)
        candidates.append((family, implied))
    if all(c.band <= 0.005 * c.price for _, c in candidates):
        assert admit_mark(candidates).status == "admitted"
