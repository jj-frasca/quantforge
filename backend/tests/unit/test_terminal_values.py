"""What holders received when a class ended (ADR-478)."""

from datetime import date
from fractions import Fraction

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.fund_mark_panel import Alias
from app.data.terminal_values import Leg, Terminal, receiving_class, terminal_value

ALIASES = [
    Alias("0001122304:AET", "aetna", "", "2011-06", "2018-10"),
    Alias("0001174746:ICE", "intercontinentalexchange", "", "2011-06", "2015-04"),
    Alias("0001174746:ICE", "intercontinentalexchange group", "", "2013-11", "2015-05"),
]
MARKS = {"0001122304:AET": {"2013-04": 60.0, "2013-05": 57.37, "2013-06": 63.6}}


def _coventry(**changes: object) -> Terminal:
    fields: dict[str, object] = {
        "class_key": "0001054833:CVH",
        "effective": date(2013, 5, 7),
        "cash": Fraction("27.30"),
        "legs": (Leg("aetna", Fraction("0.3885")),),
    }
    fields.update(changes)
    return Terminal(**fields)  # type: ignore[arg-type]


def test_coventry_is_cash_plus_aetna_shares_at_the_next_month_end() -> None:
    value = terminal_value(_coventry(), ALIASES, MARKS)
    assert value.month == "2013-05"
    assert value.amount == pytest.approx(27.30 + 0.3885 * 57.37)
    assert value.unpriced == ()


def test_cash_only_is_valued_at_the_month_end_of_the_effective_date() -> None:
    value = terminal_value(_coventry(legs=()), ALIASES, MARKS)
    assert value.month == "2013-05"
    assert value.amount == pytest.approx(27.30)


def test_a_leg_without_a_mark_is_reported_not_guessed() -> None:
    late = _coventry(effective=date(2013, 7, 1))
    value = terminal_value(late, ALIASES, MARKS)
    assert value.amount is None
    assert value.unpriced == ("aetna",)


def test_a_name_resolves_to_the_class_that_had_it_on_the_date() -> None:
    assert receiving_class("intercontinentalexchange group", "2013-11", ALIASES) == (
        "0001174746:ICE"
    )
    assert receiving_class("intercontinentalexchange group", "2013-10", ALIASES) is None
    assert receiving_class("bank of montreal", "2011-07", ALIASES) is None


def test_a_name_that_fits_two_classes_is_refused() -> None:
    twice = [*ALIASES, Alias("0000000001:X", "aetna", "", "2013-01", "2013-12")]
    with pytest.raises(ValueError, match="two classes"):
        receiving_class("aetna", "2013-05", twice)


@given(
    cash=st.fractions(min_value=0, max_value=500, max_denominator=100),
    ratio=st.fractions(min_value=0, max_value=5, max_denominator=10000),
)
def test_value_is_linear_in_cash_and_ratio(cash: Fraction, ratio: Fraction) -> None:
    value = terminal_value(_coventry(cash=cash, legs=(Leg("aetna", ratio),)), ALIASES, MARKS).amount
    assert value == pytest.approx(float(cash) + float(ratio) * 57.37)


def test_a_leg_with_a_class_letter_takes_that_class() -> None:
    """Scripps holders received Discovery Series C, not Series A."""
    two = [
        Alias("0001437107:DISCA", "discovery", "a", "2018-04", "2023-04"),
        Alias("0001437107:DISCK", "discovery", "c", "2018-04", "2022-04"),
    ]
    assert receiving_class("discovery", "2018-03", two, "c") is None
    assert receiving_class("discovery", "2018-04", two, "c") == "0001437107:DISCK"
    with pytest.raises(ValueError, match="two classes"):
        receiving_class("discovery", "2018-04", two)


def test_a_leg_without_a_letter_takes_the_class_printed_without_one() -> None:
    """In 2022-04 WBD's bare name is the common stock; the old Series C still had a letter."""
    wbd = [
        Alias("0001437107:DISCA", "warner bros discovery", "", "2022-04", "2026-06"),
        Alias("0001437107:DISCK", "warner bros discovery", "c", "2022-04", "2022-06"),
    ]
    assert receiving_class("warner bros discovery", "2022-04", wbd) == "0001437107:DISCA"
    assert receiving_class("warner bros discovery", "2022-04", wbd, "c") == "0001437107:DISCK"
