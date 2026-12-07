"""ADR-429: valuation prices in each filing's split basis (clean splits only)."""

from datetime import date

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.flow_facts import SelectedFlowFact, SelectedFlowFacts
from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
from app.research.valuation.price_join import attach_filing_basis_prices, is_clean_split


def _fact(filed: str) -> SelectedFlowFact:
    return SelectedFlowFact(tag="EarningsPerShareDiluted", unit="USD/shares", row={"filed": filed})


def _year(fy: int, end: date | None, filed: str | None) -> AnnualFundamentals:
    facts = SelectedFlowFacts(eps=_fact(filed)) if filed is not None else None
    return AnnualFundamentals(
        fiscal_year=fy, period_end=end, revenue=100.0, eps=1.0, flow_facts=facts
    )


def _history(*years: AnnualFundamentals) -> FundamentalsHistory:
    return FundamentalsHistory(
        symbol="SPL",
        cik=1,
        entity_name="Split Co",
        form="10-K",
        accession_number="a",
        source_url="u",
        years=years,
    )


_CLOSES = [
    (date(2021, 12, 31), 10.0),
    (date(2022, 12, 30), 20.0),
    (date(2023, 12, 29), 30.0),
    (date(2024, 6, 3), 40.0),
]


@pytest.mark.parametrize(
    ("ratio", "clean"),
    [
        (4.0, True),
        (0.1, True),
        (1.5, True),
        (2 / 3, True),
        (0.0125, True),
        (1.153, False),
        (1.05, False),
        (0.95, False),
        (1.0, False),
    ],
)
def test_is_clean_split_classifies_vendor_ratios(ratio: float, clean: bool) -> None:
    assert is_clean_split(ratio) is clean


def test_filing_basis_prices_without_splits_equal_the_plain_join() -> None:
    history = _history(
        _year(2021, date(2021, 12, 31), "2022-02-15"), _year(2022, date(2022, 12, 31), "2023-02-15")
    )
    joined, current = attach_filing_basis_prices(history, _CLOSES, [])
    assert [y.price for y in joined.years] == [10.0, 20.0]
    assert current == 40.0


def test_filing_basis_prices_undo_splits_after_each_filing_date() -> None:
    # 2:1 split on 2023-06-01: FY2021/FY2022 filings predate it (pre-split basis -> x2);
    # FY2023 was filed after it, so EDGAR already restated it (factor 1).
    history = _history(
        _year(2021, date(2021, 12, 31), "2022-02-15"),
        _year(2022, date(2022, 12, 31), "2023-02-15"),
        _year(2023, date(2023, 12, 31), "2024-02-15"),
    )
    joined, current = attach_filing_basis_prices(history, _CLOSES, [(date(2023, 6, 1), 2.0)])
    assert [y.price for y in joined.years] == [20.0, 40.0, 30.0]
    assert current == 40.0


def test_split_between_period_end_and_filing_is_already_restated() -> None:
    history = _history(_year(2022, date(2022, 12, 31), "2023-02-15"))
    joined, current = attach_filing_basis_prices(history, _CLOSES, [(date(2023, 1, 20), 4.0)])
    assert joined.years[0].price == 20.0
    assert current == 40.0


def test_current_price_moves_to_the_latest_filing_basis() -> None:
    # Reverse 1:10 after the latest 10-K: today's price is 10x the pre-split basis' quote.
    history = _history(_year(2023, date(2023, 12, 31), "2024-02-15"))
    joined, current = attach_filing_basis_prices(history, _CLOSES, [(date(2024, 4, 1), 0.1)])
    assert joined.years[0].price == pytest.approx(3.0)
    assert current == pytest.approx(4.0)


def test_non_clean_events_are_ignored() -> None:
    history = _history(_year(2021, date(2021, 12, 31), "2022-02-15"))
    joined, current = attach_filing_basis_prices(history, _CLOSES, [(date(2022, 7, 1), 1.153)])
    assert joined.years[0].price == 10.0
    assert current == 40.0


def test_missing_filed_date_with_a_later_split_leaves_price_none() -> None:
    history = _history(_year(2021, date(2021, 12, 31), None))
    joined, current = attach_filing_basis_prices(history, _CLOSES, [(date(2022, 7, 1), 2.0)])
    assert joined.years[0].price is None
    assert current is None


def test_missing_filed_date_without_a_later_split_keeps_the_plain_price() -> None:
    history = _history(_year(2021, date(2021, 12, 31), None))
    joined, current = attach_filing_basis_prices(history, _CLOSES, [(date(2021, 6, 1), 2.0)])
    assert joined.years[0].price == 10.0
    assert current == 40.0


def test_split_just_after_filing_is_ambiguous_and_leaves_price_none() -> None:
    history = _history(_year(2021, date(2021, 12, 31), "2022-02-15"))
    joined, current = attach_filing_basis_prices(history, _CLOSES, [(date(2022, 2, 18), 2.0)])
    assert joined.years[0].price is None
    assert current is None


def test_revenue_filed_date_is_the_fallback() -> None:
    year = AnnualFundamentals(
        fiscal_year=2021,
        period_end=date(2021, 12, 31),
        revenue=100.0,
        flow_facts=SelectedFlowFacts(revenue=_fact("2022-02-15")),
    )
    joined, _ = attach_filing_basis_prices(_history(year), _CLOSES, [(date(2023, 6, 1), 2.0)])
    assert joined.years[0].price == 20.0


def test_year_without_period_end_is_unchanged() -> None:
    history = _history(_year(2021, None, "2022-02-15"))
    joined, current = attach_filing_basis_prices(history, _CLOSES, [(date(2023, 6, 1), 2.0)])
    assert joined.years[0].price is None
    assert current == 80.0  # the latest filing's basis still applies to today's price


def test_empty_closes_give_no_prices() -> None:
    history = _history(_year(2021, date(2021, 12, 31), "2022-02-15"))
    joined, current = attach_filing_basis_prices(history, [], [])
    assert joined.years[0].price is None
    assert current is None


@given(
    st.lists(
        st.tuples(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2025, 1, 1)),
            st.sampled_from([2.0, 3.0, 0.5, 0.1, 1.5]),
        ),
        max_size=4,
    )
)
def test_filing_basis_factor_is_the_product_of_clean_ratios_after_filing(
    splits: list[tuple[date, float]],
) -> None:
    filed = date(2022, 2, 15)
    history = _history(_year(2021, date(2021, 12, 31), filed.isoformat()))
    joined, _ = attach_filing_basis_prices(history, _CLOSES, sorted(splits))
    ambiguous = any(filed < ex <= date(2022, 2, 22) for ex, _ in splits)
    if ambiguous:
        assert joined.years[0].price is None
        return
    expected = 10.0
    for ex, ratio in splits:
        if ex > filed:
            expected *= ratio
    assert joined.years[0].price == pytest.approx(expected, rel=1e-12)
