"""What holders received when a class ended (ADR-478)."""

from datetime import date
from fractions import Fraction

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.fund_mark_panel import Alias, Observation
from app.data.fund_schedules import ImpliedPrice
from app.data.terminal_values import (
    Leg,
    Terminal,
    outside_price,
    outside_window,
    receiving_class,
    terminal_value,
)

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


def test_every_leg_is_valued_in_one_common_month() -> None:
    """A has marks in July and September, B only in September: both are valued in September."""
    aliases = [
        Alias("0000000001:A", "alpha", "", "2012-01", "2013-12"),
        Alias("0000000002:B", "beta", "", "2012-01", "2013-12"),
    ]
    marks = {
        "0000000001:A": {"2012-07": 10.0, "2012-09": 11.0},
        "0000000002:B": {"2012-09": 20.0},
    }
    deal = Terminal(
        "0000000003:T",
        date(2012, 7, 26),
        Fraction(0),
        (Leg("alpha", Fraction(1)), Leg("beta", Fraction(1))),
    )
    value = terminal_value(deal, aliases, marks)
    assert value.month == "2012-09"
    assert value.amount == pytest.approx(31.0)


def test_legs_with_no_common_month_are_unpriced() -> None:
    aliases = [
        Alias("0000000001:A", "alpha", "", "2012-01", "2013-12"),
        Alias("0000000002:B", "beta", "", "2012-01", "2013-12"),
    ]
    marks = {"0000000001:A": {"2012-07": 10.0}, "0000000002:B": {"2012-09": 20.0}}
    deal = Terminal(
        "0000000003:T",
        date(2012, 7, 26),
        Fraction(0),
        (Leg("alpha", Fraction(1)), Leg("beta", Fraction(1))),
    )
    value = terminal_value(deal, aliases, marks)
    assert value.amount is None
    assert value.unpriced == ("alpha", "beta")


def test_a_contingent_right_makes_the_value_a_lower_bound() -> None:
    """Abiomed: $380 plus one CVR of up to $35 is at least $380, not $380."""
    abiomed = _coventry(legs=(), cash=Fraction(380), contingent="one CVR of up to $35.00")
    value = terminal_value(abiomed, ALIASES, MARKS)
    assert value.amount == pytest.approx(380.0)
    assert value.lower_bound
    assert not terminal_value(_coventry(), ALIASES, MARKS).lower_bound


def _row(family: str, issuer: str, price: float, letter: str = "") -> Observation:
    return Observation(family, f"{family}.htm", issuer, letter, None, ImpliedPrice(price, 0.005))


def test_outside_price_needs_two_families_on_the_exact_name() -> None:
    rows = [
        _row("dreyfus", "kraft heinz", 79.47),
        _row("schwab", "kraft heinz", 79.47),
        _row("tiaa", "kraft heinz company foundation", 1.0),
    ]
    assert outside_price(rows, Leg("kraft heinz", Fraction(1))) == pytest.approx(79.47)
    assert outside_price(rows[:1], Leg("kraft heinz", Fraction(1))) is None


def test_outside_price_ignores_a_longer_name_that_starts_the_same() -> None:
    rows = [
        _row("tiaa", "fox factory holding", 69.89),
        _row("vanguard", "fox factory holding", 69.89),
    ]
    assert outside_price(rows, Leg("fox", Fraction(1), "a")) is None


def test_outside_price_counts_a_leg_alias() -> None:
    rows = [
        _row("tiaa", "dell technologies inc vmware", 47.80),
        _row("vanguard", "dell technologies inc vmware", 47.80),
    ]
    leg = Leg("dell technologies", Fraction(1), "v", aliases=("dell technologies inc vmware",))
    assert outside_price(rows, leg) == pytest.approx(47.80)


def test_outside_price_counts_a_bare_row_only_when_no_other_letter_is_printed() -> None:
    bare = [
        _row("fidelity", "baker hughes a ge", 36.89, "a"),
        _row("schwab", "baker hughes a ge", 36.89),
    ]
    leg = Leg("baker hughes a ge", Fraction(1), "a")
    assert outside_price(bare, leg) == pytest.approx(36.89)
    other = [*bare, _row("dws", "baker hughes a ge", 30.0, "b")]
    assert outside_price(other, leg) is None


def test_outside_price_never_prices_depositary_shares() -> None:
    rows = [_row("fidelity", "astrazeneca", 116.94), _row("ssga", "astrazeneca", 116.94)]
    assert outside_price(rows, Leg("astrazeneca", Fraction(2), depositary=True)) is None


def test_outside_window_is_the_effective_month_and_the_two_after() -> None:
    assert outside_window(date(2012, 11, 30)) == ("2012-11", "2012-12", "2013-01")


def test_a_leg_outside_the_panel_is_valued_from_fund_rows() -> None:
    kraft = Leg("kraft heinz", Fraction(1))
    deal = _coventry(legs=(kraft,), cash=Fraction(10), effective=date(2015, 7, 2))
    value = terminal_value(deal, ALIASES, MARKS, {kraft: {"2015-07": 79.47}})
    assert value.month == "2015-07"
    assert value.amount == pytest.approx(89.47)
    assert value.outside == ("kraft heinz",)


def test_a_panel_mark_comes_before_a_fund_row_price() -> None:
    aetna = Leg("aetna", Fraction("0.3885"))
    value = terminal_value(_coventry(), ALIASES, MARKS, {aetna: {"2013-05": 1.0}})
    assert value.amount == pytest.approx(27.30 + 0.3885 * 57.37)
    assert value.outside == ()


def test_fund_row_prices_after_the_window_are_not_used() -> None:
    kraft = Leg("kraft heinz", Fraction(1))
    deal = _coventry(legs=(kraft,), effective=date(2015, 7, 2))
    value = terminal_value(deal, ALIASES, MARKS, {kraft: {"2015-10": 77.97}})
    assert value.amount is None
    assert value.unpriced == ("kraft heinz",)
