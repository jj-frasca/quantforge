"""Profit earned on the money a company added (FINDING-420)."""

from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.equity.capital_returns import (
    CapitalYear,
    capital_years,
    gaps,
    new_money,
)


def _year(profit: float, capital: float, **other: float) -> CapitalYear:
    return CapitalYear(**{"operating_profit": profit, "equity": capital} | other)


def test_capital_is_equity_and_debt_less_spare_cash() -> None:
    year = _year(100, 500, debt=200, spare_cash=150, amortization=10, write_downs=5)
    assert year.capital == 550
    assert year.profit == 115


def test_new_money_counts_what_was_later_written_off_or_amortized() -> None:
    years = {
        "2019-12-31": _year(100, 1000, amortization=99, write_downs=99),
        "2020-12-31": _year(80, 1100, amortization=10, write_downs=40),
        "2021-12-31": _year(150, 1200, amortization=10),
    }
    found = new_money(years, "2019-12-31", "2021-12-31")
    assert found.added == 1200 - 1000 + 10 + 40 + 10
    assert found.profit_change == 160 - 298
    assert found.return_on_added == pytest.approx(0.75 * (160 - 298) / 260)


def test_no_return_is_given_when_little_money_was_added() -> None:
    years = {"2019-12-31": _year(100, 1000), "2021-12-31": _year(200, 1040)}
    assert new_money(years, "2019-12-31", "2021-12-31").return_on_added is None


def test_a_missing_year_is_refused() -> None:
    with pytest.raises(KeyError):
        new_money({"2019-12-31": _year(1, 1)}, "2019-12-31", "2021-12-31")


@given(st.floats(0, 1e4), st.floats(0, 1e3))
def test_a_write_down_changes_neither_profit_nor_money_added(capital: float, loss: float) -> None:
    start = _year(100, 1000)
    plain = {"2020-12-31": start, "2021-12-31": _year(150, capital)}
    hit = {"2020-12-31": start, "2021-12-31": _year(150 - loss, capital - loss, write_downs=loss)}
    a, b = (new_money(y, "2020-12-31", "2021-12-31") for y in (plain, hit))
    assert a.added == pytest.approx(b.added, abs=1e-6)
    assert a.profit_change == pytest.approx(b.profit_change, abs=1e-6)


def _row(end: str, value: float, start: str | None = None) -> dict[str, Any]:
    row = {"end": end, "val": value * 1e6, "accn": "a", "filed": "2026-02-01", "form": "10-K"}
    return row | ({"start": start} if start else {})


def _facts(**tags: list[dict[str, Any]]) -> dict[str, Any]:
    return {"facts": {"us-gaap": {t: {"units": {"USD": rows}} for t, rows in tags.items()}}}


END, START = "2025-12-31", "2025-01-01"


def test_years_are_read_from_filed_tags_in_millions() -> None:
    facts = _facts(
        OperatingIncomeLoss=[_row(END, 90, START)],
        AmortizationOfIntangibleAssets=[_row(END, 7, START)],
        GoodwillImpairmentLoss=[_row(END, 3, START)],
        AssetImpairmentCharges=[_row(END, 5, START)],
        StockholdersEquity=[_row(END, 400), _row("2025-09-30", 1)],
        LongTermDebtNoncurrent=[_row(END, 50)],
        LongTermDebtCurrent=[_row(END, 5)],
        CashAndCashEquivalentsAtCarryingValue=[_row(END, 30)],
        ShortTermInvestments=[_row(END, 10)],
    )
    assert capital_years(facts) == {
        END: CapitalYear(
            operating_profit=90,
            amortization=7,
            write_downs=5,
            equity=400,
            debt=55,
            spare_cash=40,
        )
    }


def test_operating_profit_falls_back_to_pretax_profit_plus_interest() -> None:
    pretax = (
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxes"
        "ExtraordinaryItemsNoncontrollingInterest"
    )
    facts = _facts(
        **{pretax: [_row(END, 80, START)]},
        InterestExpense=[_row(END, 9, START)],
        StockholdersEquity=[_row(END, 400)],
    )
    assert capital_years(facts)[END].operating_profit == 89


def test_a_year_without_equity_is_left_out() -> None:
    assert capital_years(_facts(OperatingIncomeLoss=[_row(END, 90, START)])) == {}


def test_amortization_is_read_from_the_cash_flow_line_when_filed_only_there() -> None:
    facts = _facts(
        OperatingIncomeLoss=[_row(END, 90, START)],
        AdjustmentForAmortization=[_row(END, 47, START)],
        StockholdersEquity=[_row(END, 400)],
    )
    assert capital_years(facts)[END].amortization == 47


def test_a_moved_year_end_and_a_missing_year_are_reported() -> None:
    ends = ["2020-04-30", "2021-04-30", "2022-06-30", "2024-06-30"]
    assert gaps(ends) == [("2021-04-30", "2022-06-30"), ("2022-06-30", "2024-06-30")]


def test_a_53_week_year_is_not_a_gap() -> None:
    assert gaps(["2022-12-31", "2024-01-06"]) == []
