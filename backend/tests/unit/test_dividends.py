"""Quarterly dividends per share from XBRL facts (ADR-477)."""

from datetime import date

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.dividends import (
    Fact,
    in_dollars,
    on_final_basis,
    quarterly_dividends,
    replace_quarters,
)

QUARTERS = [
    (date(2013, 1, 1), date(2013, 3, 31)),
    (date(2013, 4, 1), date(2013, 6, 30)),
    (date(2013, 7, 1), date(2013, 9, 30)),
    (date(2013, 10, 1), date(2013, 12, 31)),
]
MONTHS = ["2013-03", "2013-06", "2013-09", "2013-12"]
START = QUARTERS[0][0]


def _quarter(i: int, value: float, filed: date | None = None) -> Fact:
    start, end = QUARTERS[i]
    return Fact(
        start, end, value, filed or date(end.year + (end.month == 12), end.month % 12 + 1, 28)
    )


def _to_date(i: int, value: float) -> Fact:
    return Fact(START, QUARTERS[i][1], value, date(2014, 2, 20))


@given(st.lists(st.floats(0.01, 5), min_size=4, max_size=4))
def test_the_fourth_quarter_is_the_remainder_of_the_year(paid: list[float]) -> None:
    facts = [_quarter(i, paid[i]) for i in range(3)] + [_to_date(3, sum(paid))]
    found = quarterly_dividends([facts])
    assert list(found) == MONTHS
    assert list(found.values()) == pytest.approx(paid, abs=1e-9)


@given(st.lists(st.floats(0, 5), min_size=1, max_size=4), st.floats(1.1, 20))
def test_quarters_add_up_to_the_annual_figure(paid: list[float], multiple: float) -> None:
    annual = max(paid) * multiple + 0.01
    facts = [_quarter(i, v) for i, v in enumerate(paid)] + [_to_date(3, annual)]
    found = quarterly_dividends([facts])
    assert sum(found.values()) == pytest.approx(annual, rel=0.0201)
    assert min(found.values()) >= 0


def test_a_quarterly_rate_tagged_as_the_annual_figure_is_ignored() -> None:
    facts = [_quarter(i, 0.1) for i in range(4)] + [_to_date(3, 0.1)]
    assert sum(quarterly_dividends([facts]).values()) == pytest.approx(0.4)


def test_two_sources_outvote_one_on_the_annual_figure() -> None:
    declared = [_to_date(3, 1.5)]
    paid = [_to_date(3, 2.0)]
    cash = [_quarter(i, v) for i, v in enumerate((0.4, 0.5, 0.5, 0.61))] + [_to_date(3, 2.01)]
    found = quarterly_dividends([declared, paid, cash])
    assert list(found.values()) == pytest.approx([0.4, 0.5, 0.5, 0.61])


def test_quarters_without_a_dividend_stay_empty_when_the_rest_explains_the_year() -> None:
    facts = [_quarter(1, 2.75), _to_date(3, 2.75)]
    assert list(quarterly_dividends([facts]).values()) == [0, 2.75, 0, 0]


def test_a_year_to_date_figure_tagged_as_a_quarter_is_replaced() -> None:
    facts = [
        _quarter(0, 0.56),
        _quarter(1, 1.12),
        _quarter(2, 0.8),
        _to_date(1, 1.12),
        _to_date(2, 1.92),
        _to_date(3, 2.72),
    ]
    assert list(quarterly_dividends([facts]).values()) == pytest.approx([0.56, 0.56, 0.8, 0.8])


def test_the_source_that_adds_up_to_the_year_is_used() -> None:
    declared = [_quarter(i, 0.3) for i in range(4)] + [_to_date(3, 8.2)]
    paid = [_quarter(0, 0.3), _quarter(1, 7.3), _quarter(2, 0.3), _quarter(3, 0.3)]
    assert list(quarterly_dividends([declared, paid]).values()) == [0.3, 7.3, 0.3, 0.3]


def test_only_an_annual_figure_is_split_evenly() -> None:
    assert quarterly_dividends([[_to_date(3, 2.0)]]) == dict.fromkeys(MONTHS, 0.5)


def test_figures_filed_in_millions_are_rescaled() -> None:
    assert quarterly_dividends([[_quarter(0, 970000.0)]]) == {"2013-03": pytest.approx(0.97)}


def test_the_first_filed_figure_is_used() -> None:
    later = _quarter(0, 0.25, filed=date(2014, 4, 28))
    assert quarterly_dividends([[later, _quarter(0, 0.5)]]) == {"2013-03": 0.5}


def test_a_year_to_date_figure_fills_a_quarter_without_an_annual_figure() -> None:
    facts = [_quarter(0, 0.4), _to_date(1, 0.9)]
    assert quarterly_dividends([facts]) == pytest.approx({"2013-03": 0.4, "2013-06": 0.5})


def test_a_fiscal_quarter_belongs_to_the_nearest_month_end() -> None:
    fact = Fact(date(2012, 5, 7), date(2012, 9, 2), 0.275, date(2012, 10, 19))
    assert quarterly_dividends([[fact]]) == {"2012-08": 0.275}


def test_figures_are_restated_by_splits_after_they_were_filed() -> None:
    before = _quarter(0, 1.0, filed=date(2013, 4, 25))
    after = _quarter(1, 0.5, filed=date(2013, 7, 25))
    restated = on_final_basis([before, after], [(date(2013, 6, 10), 2.0)])
    assert [f.value for f in restated] == [0.5, 0.5]


def test_an_uneven_retail_calendar_keeps_four_quarters() -> None:
    """Kroger's quarters last 16, 12, 12 and 12 weeks and end in May, August, November and January."""
    ends = [date(2013, 5, 25), date(2013, 8, 17), date(2013, 11, 9), date(2014, 2, 1)]
    starts = [date(2013, 2, 3), date(2013, 5, 26), date(2013, 8, 18)]
    facts = [
        Fact(a, b, v, date(2014, 1, 5))
        for a, b, v in zip(starts, ends, (0.15, 0.15, 0.165), strict=False)
    ]
    facts.append(Fact(starts[0], ends[3], 0.63, date(2014, 4, 1)))
    found = quarterly_dividends([facts])
    assert list(found) == ["2013-04", "2013-07", "2013-10", "2014-01"]
    assert list(found.values()) == pytest.approx([0.15, 0.15, 0.165, 0.165])


def test_a_dividend_above_the_share_price_was_filed_in_thousandths() -> None:
    assert in_dollars(62.5, 50.0) == 0.0625
    assert in_dollars(103.75, 122.0) == 103.75
    assert in_dollars(0.5, None) == 0.5


@given(value=st.floats(0, 1e3), price=st.floats(0.1, 1e4))
def test_scaling_never_raises_a_dividend(value: float, price: float) -> None:
    assert in_dollars(value, price) in (value, value / 1000)


def test_another_companys_fiscal_year_under_the_same_registrant_is_ignored() -> None:
    """Amcor's 2025 filings carry Berry Global's years, which end in September."""
    own = [
        Fact(date(y, 1, 1), date(y, 12, 31), 2.0, date(y + 1, 2, 20)) for y in (2012, 2013, 2014)
    ]
    merged = Fact(date(2012, 10, 1), date(2013, 9, 28), 5.0, date(2015, 4, 29))
    quarters = [_quarter(i, 0.5) for i in range(3)]
    assert quarterly_dividends([[*own, *quarters, merged]]) == quarterly_dividends(
        [[*own, *quarters]]
    )


def test_a_quarters_rate_tagged_as_annual_does_not_erase_quarters_known_from_cash() -> None:
    """AIG tagged 0.32 for the whole of 2020, and its year-to-date cash shows four payments."""
    rate = [Fact(START, QUARTERS[3][1], 0.32, date(2016, 2, 20))]
    cash = [_to_date(i, 0.32 * (i + 1)) for i in range(4)]
    assert list(quarterly_dividends([rate, cash]).values()) == pytest.approx([0.32] * 4)


def test_year_to_date_figures_that_repeat_the_quarterly_rate_are_not_totals() -> None:
    """Visa tags $0.59 for three, six, nine and twelve months of the same fiscal year."""
    facts = [_quarter(i, 0.59) for i in range(3)] + [_to_date(i, 0.59) for i in (1, 2, 3)]
    assert quarterly_dividends([facts]) == pytest.approx(dict.fromkeys(MONTHS, 0.59))


def test_a_rate_raised_during_the_year_is_still_read_as_a_rate() -> None:
    facts = [_quarter(i, v) for i, v in enumerate((0.5, 0.5, 0.6))]
    facts += [_to_date(i, v) for i, v in ((1, 0.5), (2, 0.6), (3, 0.6))]
    assert list(quarterly_dividends([facts]).values()) == pytest.approx([0.5, 0.5, 0.6, 0.6])


def test_one_payment_a_year_is_not_a_rate() -> None:
    facts = [_quarter(0, 1.0), _quarter(1, 0.0), _quarter(2, 0.0)]
    facts += [_to_date(i, 1.0) for i in (1, 2, 3)]
    assert list(quarterly_dividends([facts]).values()) == [1.0, 0, 0, 0]


def test_quarters_read_from_a_filing_replace_everything_tagged_between_them() -> None:
    tagged = {"2013-03": 0.1, "2013-07": 0.9, "2013-09": 0.8, "2013-12": 0.3}
    filed = {"2013-06": 0.2, "2013-09": 0.0}
    assert replace_quarters(tagged, filed) == {
        "2013-03": 0.1,
        "2013-06": 0.2,
        "2013-09": 0.0,
        "2013-12": 0.3,
    }
    assert replace_quarters({}, filed) == filed


def test_a_quarter_filed_a_year_after_the_year_to_date_figure_does_not_make_it_a_rate() -> None:
    """TechnipFMC paid once in 2020; its 2021 reports repeat the $0.13 for later quarters."""
    facts = [_quarter(0, 0.13), _quarter(1, 0.13, date(2014, 7, 29))]
    facts += [Fact(START, QUARTERS[1][1], 0.13, date(2013, 7, 31)), _to_date(3, 0.13)]
    assert sum(quarterly_dividends([facts]).values()) == pytest.approx(0.13)


def test_a_run_without_a_first_quarter_is_not_a_rate() -> None:
    facts = [_quarter(1, 2.05), _quarter(2, 2.05), _to_date(1, 2.05), _to_date(2, 2.05)]
    assert sum(quarterly_dividends([[*facts, _to_date(3, 2.05)]]).values()) == pytest.approx(2.05)
