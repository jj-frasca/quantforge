"""Company dossiers (ADR-489): filed facts and scenario returns."""

import json
import math
import re
from datetime import date
from decimal import Context, Decimal, localcontext
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.equity.facts import annual_series, latest_period_end, trailing_year
from app.research.equity.scenario import Case, DossierInputs, evaluate

REPO = Path(__file__).resolve().parents[3]
REVENUE_TAGS = {"Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"}


def _inputs(**changes: Any) -> DossierInputs:
    case = {"revenue_growth": 0.0, "final_margin": 0.1, "exit_multiple": 10.0, "claims": 0.0}
    base: dict[str, Any] = {
        "symbol": "XYZ",
        "price": 10.0,
        "price_date": "2026-12-21",
        "shares": 100.0,
        "cash": 0.0,
        "debt": 0.0,
        "after_tax_interest": 0.0,
        "revenue": 1000.0,
        "current_margin": 0.1,
        "years": 3,
        "index_return": 0.08,
        "required_return": 0.10,
        "cases": {"base": case},
    }
    return DossierInputs.model_validate({**base, **changes})


def _case(**changes: float) -> dict[str, Case]:
    values = {"revenue_growth": 0.0, "final_margin": 0.1, "exit_multiple": 10.0, "claims": 0.0}
    return {"base": Case.model_validate({**values, **changes})}


def test_flat_business_returns_its_earnings_yield_without_interest() -> None:
    """100 a year for 3 years plus a 10x exit: 1,300 against a 1,000 market value."""
    row = evaluate(_inputs())["base"]
    assert row.owner_earnings == pytest.approx([100.0, 100.0, 100.0])
    assert row.value_per_share == pytest.approx(13.0)
    assert row.annual_return == pytest.approx(1.3 ** (1 / 3) - 1)
    assert row.excess_over_index == pytest.approx(row.annual_return - 0.08)
    assert row.price_for_required_return == pytest.approx(13.0 / 1.1**3)
    assert row.price_for_index_return == pytest.approx(13.0 / 1.08**3)
    assert row.exit_multiple_needed == pytest.approx((1000 * 1.1**3 - 300) / 100)


def test_margin_moves_in_a_straight_line_to_the_final_margin() -> None:
    row = evaluate(_inputs(cases=_case(final_margin=0.04)))["base"]
    assert row.owner_earnings == pytest.approx([80.0, 60.0, 40.0])


def test_claims_and_debt_reduce_value_and_cash_adds_to_it() -> None:
    row = evaluate(
        _inputs(cash=300.0, debt=50.0, after_tax_interest=1.0, cases=_case(claims=200.0))
    )["base"]
    assert row.value_per_share == pytest.approx(13.47)


def test_interest_is_taken_from_cash_and_debt_from_value_once_each() -> None:
    """Earnings are before interest: 10x values the whole business, then its debt comes off once."""
    row = evaluate(_inputs(debt=400.0, after_tax_interest=20.0))["base"]
    assert row.owner_earnings == pytest.approx([100.0, 100.0, 100.0])
    assert row.value_per_share == pytest.approx((1000 + 300 - 60 - 400) / 100)


def test_debt_without_its_interest_is_refused() -> None:
    with pytest.raises(ValueError, match="interest"):
        _inputs(debt=400.0)


def test_equity_worth_less_than_its_claims_is_a_total_loss() -> None:
    row = evaluate(_inputs(cases=_case(claims=5000.0)))["base"]
    assert row.value_per_share == 0.0
    assert row.annual_return == -1.0
    assert row.price_for_required_return == 0.0


def test_no_exit_multiple_can_rescue_a_final_loss() -> None:
    row = evaluate(_inputs(cases=_case(final_margin=-0.02)))["base"]
    assert row.exit_multiple_needed is None
    assert row.value_per_share == pytest.approx((60 + 20 - 20) / 100)


@pytest.mark.parametrize(
    "bad", [{"price": 0.0}, {"shares": 0.0}, {"years": 0}, {"cash": float("nan")}, {"cases": {}}]
)
def test_unusable_inputs_are_refused(bad: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        _inputs(**bad)


@given(
    growth=st.floats(-0.2, 0.3),
    margin=st.floats(0.01, 0.4),
    multiple=st.floats(1, 40),
    claims=st.floats(0, 300),
)
def test_paying_the_required_price_earns_exactly_the_required_return(
    growth: float, margin: float, multiple: float, claims: float
) -> None:
    cases = _case(revenue_growth=growth, final_margin=margin, exit_multiple=multiple, claims=claims)
    first = evaluate(_inputs(cash=300.0, cases=cases))["base"]
    again = evaluate(_inputs(cash=300.0, cases=cases, price=first.price_for_required_return))
    assert again["base"].annual_return == pytest.approx(0.10, abs=1e-9)
    assert again["base"].exit_multiple_needed == pytest.approx(multiple, rel=1e-6)


def _fact(start: str | None, end: str, val: float, accn: str, filed: str) -> dict[str, Any]:
    form = "10-K" if accn in "ab" else "10-Q"
    row: dict[str, Any] = {"end": end, "val": val, "accn": accn, "filed": filed, "form": form}
    return {**row, "start": start} if start else row


LATEST = date(2026, 9, 26)

FACTS = {
    "facts": {
        "us-gaap": {
            "Cash": {
                "units": {
                    "USD": [
                        _fact("2024-12-29", "2025-12-27", 100.0, "a", "2026-02-24"),
                        _fact("2024-12-29", "2025-12-27", 101.0, "b", "2026-03-24"),
                        _fact("2024-12-29", "2025-09-27", 80.0, "c", "2025-10-23"),
                        _fact("2025-06-29", "2025-09-27", 30.0, "c", "2025-10-23"),
                        _fact("2025-12-28", "2026-09-26", 70.0, "d", "2026-10-22"),
                        _fact("2024-12-29", "2025-09-27", 80.0, "d", "2026-10-22"),
                        _fact("2026-06-28", "2026-09-26", 25.0, "d", "2026-10-22"),
                    ]
                }
            }
        }
    }
}


def test_annual_series_keeps_full_years_and_the_latest_filing() -> None:
    series = annual_series(FACTS, "Cash")
    assert list(series) == ["2025-12-27"]
    assert (series["2025-12-27"].value, series["2025-12-27"].accession) == (101.0, "b")


@pytest.mark.parametrize("form", ["DEF 14A", "DEFR14A", "DEF 14C"])
def test_a_later_proxy_row_does_not_replace_the_annual_report(form: str) -> None:
    wrong = {**_fact("2024-12-29", "2025-12-27", 0.1, "z", "2026-05-01"), "form": form}
    assert annual_series(_filer(Cash=[*ROWS, wrong]), "Cash")["2025-12-27"].accession == "b"
    assert trailing_year(_filer(Cash=[*ROWS, wrong]), "Cash", LATEST) == pytest.approx(91.0)


@pytest.mark.parametrize("form", ["10-Q", "10-Q/A"])
def test_a_quarter_dated_as_a_full_year_does_not_replace_the_annual_report(form: str) -> None:
    quarter = {**_fact("2024-12-29", "2025-03-29", 20.0, "z", "2026-05-01"), "form": form}
    mislabelled = {**quarter, "end": "2025-12-27"}
    rows = [*ROWS, quarter, mislabelled]
    assert annual_series(_filer(Cash=rows), "Cash")["2025-12-27"].accession == "b"
    alone = annual_series(_filer(Cash=[quarter, mislabelled]), "Cash")
    assert alone == {}


@pytest.mark.parametrize("form", ["10-K/A", "8-K", "20-F", "6-K", "10-Q"])
def test_a_later_restatement_replaces_the_annual_report(form: str) -> None:
    recast = {**_fact("2024-12-29", "2025-12-27", 77.0, "r", "2026-11-05"), "form": form}
    assert annual_series(_filer(Cash=[*ROWS, recast]), "Cash")["2025-12-27"].value == 77.0


def test_a_full_year_only_a_quarterly_report_gives_is_kept() -> None:
    only = _fact("2024-12-29", "2025-12-27", 55.0, "q", "2026-05-01")
    assert annual_series(_filer(Cash=[only]), "Cash")["2025-12-27"].value == 55.0


def test_trailing_year_adds_this_year_to_date_and_drops_last_years() -> None:
    assert trailing_year(FACTS, "Cash", LATEST) == pytest.approx(101.0 + 70.0 - 80.0)


def test_trailing_year_without_a_matching_prior_period_refuses() -> None:
    with pytest.raises(ValueError, match="prior year"):
        trailing_year(_filer(Cash=[ROWS[0], ROWS[4]]), "Cash", LATEST)


def _filer(**tags: list[dict[str, Any]]) -> dict[str, Any]:
    return {"facts": {"us-gaap": {k: {"units": {"USD": v}} for k, v in tags.items()}}}


ROWS = FACTS["facts"]["us-gaap"]["Cash"]["units"]["USD"]


def _submissions(*reports: tuple[str, str]) -> dict[str, Any]:
    forms, ends = zip(*reports, strict=True)
    return {"filings": {"recent": {"form": list(forms), "reportDate": list(ends)}}}


def test_the_latest_period_comes_from_the_filing_list_not_the_data_feed() -> None:
    listed = [("8-K", "2026-12-01"), ("10-Q/A", "2026-09-26"), ("10-Q", "2026-06-27")]
    assert latest_period_end(_submissions(*listed)) == date(2026, 9, 26)
    with pytest.raises(ValueError, match="no periodic report"):
        latest_period_end(_submissions(("8-K", "2026-12-01")))


def test_a_feed_that_lacks_the_latest_report_is_refused() -> None:
    with pytest.raises(ValueError, match="not reported to 2026-12-26"):
        trailing_year(FACTS, "Cash", date(2026, 12, 26))


@pytest.mark.parametrize(
    "old",
    [
        pytest.param(ROWS[:2], id="last full year"),
        pytest.param(
            [
                *ROWS[:2],
                _fact("2025-12-28", "2026-06-27", 70.0, "q", "2026-07-20"),
                _fact("2024-12-29", "2025-06-28", 80.0, "q", "2026-07-20"),
            ],
            id="earlier quarter",
        ),
        pytest.param([*ROWS[:2], ROWS[5]], id="restated comparative only"),
    ],
)
def test_a_tag_missing_from_the_latest_report_is_refused(old: list[dict[str, Any]]) -> None:
    with pytest.raises(ValueError, match="not reported to 2026-09-26"):
        trailing_year(_filer(Stale=old, Cash=ROWS), "Stale", LATEST)


def test_a_reported_zero_is_a_value_not_a_missing_tag() -> None:
    rows = [
        ROWS[1],
        _fact("2025-12-28", "2026-09-26", 0.0, "d", "2026-10-22"),
        _fact("2024-12-29", "2025-09-27", 20.0, "d", "2026-10-22"),
    ]
    assert trailing_year(_filer(Cash=rows), "Cash", LATEST) == pytest.approx(81.0)


def test_a_report_that_ends_the_year_needs_no_bridge() -> None:
    assert trailing_year(_filer(Cash=ROWS[:4]), "Cash", date(2025, 12, 27)) == pytest.approx(101.0)


@given(st.permutations(range(4)))
def test_two_possible_comparatives_are_refused_in_any_order(order: list[int]) -> None:
    rows = [
        ROWS[1],
        ROWS[4],
        ROWS[5],
        _fact("2025-01-02", "2025-10-01", 55.0, "d", "2026-10-22"),
    ]
    with pytest.raises(ValueError, match="more than one"):
        trailing_year(_filer(Cash=[rows[i] for i in order]), "Cash", LATEST)


@pytest.mark.parametrize("changed", [1, 4, 5], ids=["full year", "year to date", "comparative"])
@given(order=st.permutations(range(4)))
def test_two_values_for_one_period_in_one_filing_are_refused_in_any_order(
    changed: int, order: list[int]
) -> None:
    rows = [ROWS[1], ROWS[4], ROWS[5], {**ROWS[changed], "val": 55.0}]
    with pytest.raises(ValueError, match="more than one"):
        trailing_year(_filer(Cash=[rows[i] for i in order]), "Cash", LATEST)


def test_repeated_values_and_longer_periods_in_one_filing_are_accepted() -> None:
    since_founding = _fact("2019-01-01", "2025-12-27", 900.0, "b", "2026-03-24")
    assert trailing_year(_filer(Cash=[*ROWS * 2, since_founding]), "Cash", LATEST) == pytest.approx(
        91.0
    )


def test_a_late_amendment_of_an_older_year_does_not_replace_the_latest_quarter() -> None:
    amended = {**ROWS[1], "accn": "z", "filed": "2026-11-10", "form": "10-K/A"}
    latest = latest_period_end(_submissions(("10-K/A", "2025-12-27"), ("10-Q", "2026-09-26")))
    assert trailing_year(_filer(Cash=[*ROWS, amended]), "Cash", latest) == pytest.approx(91.0)


def test_a_year_filed_before_a_division_was_sold_is_not_mixed_with_restated_quarters() -> None:
    restated = _fact("2024-12-29", "2025-09-27", 60.0, "d", "2026-10-22")
    rows = [*ROWS[:5], ROWS[6], restated]
    with pytest.raises(ValueError, match="restated"):
        trailing_year(_filer(Cash=rows), "Cash", LATEST)
    rounded = {**restated, "val": 80.4}
    assert trailing_year(_filer(Cash=[*ROWS[:5], rounded]), "Cash", LATEST) == pytest.approx(90.6)


def test_restated_quarters_are_used_once_the_year_is_restated_too() -> None:
    restated = _fact("2024-12-29", "2025-09-27", 60.0, "d", "2026-10-22")
    recast = {**_fact("2024-12-29", "2025-12-27", 77.0, "r", "2026-11-05"), "form": "8-K"}
    assert trailing_year(
        _filer(Cash=[*ROWS[:5], restated, recast]), "Cash", LATEST
    ) == pytest.approx(87.0)


def test_an_unknown_tag_is_an_error_not_an_empty_series() -> None:
    with pytest.raises(ValueError, match="Nope"):
        annual_series(FACTS, "Nope")


@pytest.mark.parametrize("path", sorted((REPO / "docs" / "equity").glob("*/inputs*.json")))
def test_each_committed_dossier_reproduces_from_its_inputs(path: Path) -> None:
    inputs = DossierInputs.model_validate_json(path.read_text())
    expected = json.loads(path.with_name(path.name.replace("inputs", "result")).read_text())
    actual = evaluate(inputs)
    assert actual.keys() == expected.keys()
    for name, result in actual.items():
        row = result.model_dump()
        saved = expected[name]
        for record in (row, saved):
            _assert_annual_return(
                result.value_per_share / inputs.price,
                inputs.years,
                record.pop("annual_return"),
                record.pop("excess_over_index"),
                inputs.index_return,
            )
        assert row == saved


def _latest_column(readme: str) -> tuple[str, str] | None:
    """The last heading of the yearly figures table and its revenue, in $M."""
    rows = [line.strip("|").split("|") for line in readme.splitlines() if line.startswith("|")]
    revenue = next((i for i, row in enumerate(rows) if row[0].strip() == "Revenue, $M"), None)
    if revenue is None:
        return None
    heading = next(rows[i - 1] for i in range(revenue, 0, -1) if set(rows[i][0]) <= {"-", " "})
    return heading[-1].strip(), rows[revenue][-1].strip()


def _check_latest_column(readme: str, trailing: float | None) -> None:
    column = _latest_column(readme)
    if column is None:
        return
    heading, revenue = column
    assert not re.match(r"To [A-Z]", heading), f"{heading!r} does not say how long it covers"
    twelve_months = re.match(r"(12 months|(Trailing y|Y)ear) to .*20\d\d", heading)
    if twelve_months and "without" not in heading and trailing is not None:
        assert abs(float(revenue.replace(",", "")) - trailing / 1e6) <= 0.5


@pytest.mark.parametrize("path", sorted((REPO / "docs" / "equity").glob("*/README.md")))
def test_each_latest_column_states_its_length_and_matches_the_filed_revenue(path: Path) -> None:
    figures = json.loads(path.with_name("facts.json").read_text())["figures"]
    trailing = next((v["trailing_year"] for k, v in figures.items() if k in REVENUE_TAGS), None)
    _check_latest_column(path.read_text(), trailing)


@pytest.mark.parametrize("path", sorted((REPO / "docs" / "equity").glob("*/facts.json")))
def test_each_missing_trailing_year_says_why(path: Path) -> None:
    for tag, figure in json.loads(path.read_text())["figures"].items():
        assert (figure["trailing_year"] is None) == bool(figure.get("trailing_year_refused")), tag


@pytest.mark.parametrize(
    ("heading", "revenue"),
    [("To September 2026", "1,291"), ("12 months to September 2026", "968")],
)
def test_an_unclear_heading_or_a_nine_month_figure_is_caught(heading: str, revenue: str) -> None:
    table = f"| Year | 2025 | {heading} |\n|---|---|---|\n| Revenue, $M | 1,268 | {revenue} |"
    with pytest.raises(AssertionError):
        _check_latest_column(table, 1_291_469_000.0)


def _assert_annual_return(
    ratio: float, years: int, annual: float, excess: float, index: float
) -> None:
    # libm pow can round differently on macOS and Linux (FINDING-407).
    # Bracket the gross factor before cancellation in the subtraction of 1.
    with localcontext(Context(prec=80)):
        reference = Decimal.from_float(ratio) ** Decimal.from_float(1 / years)
    nearest = float(reference)
    rounded = Decimal.from_float(nearest)
    allowed = {nearest - 1.0}
    if rounded != reference:
        direction = math.inf if rounded < reference else -math.inf
        allowed.add(math.nextafter(nearest, direction) - 1.0)
    assert annual in allowed
    assert excess == annual - index


def test_dossier_replay_accepts_only_bracketing_growth_factors() -> None:
    # A non-exact square root. Both adjacent floats bracket the true root.
    upper = math.sqrt(2.0)
    lower = math.nextafter(upper, 0.0)
    for growth in (lower, upper):
        annual = growth - 1
        _assert_annual_return(2.0, 2, annual, annual - 0.08, 0.08)
    for growth in (math.nextafter(lower, 0.0), math.nextafter(upper, math.inf)):
        annual = growth - 1
        with pytest.raises(AssertionError):
            _assert_annual_return(2.0, 2, annual, annual - 0.08, 0.08)
    with pytest.raises(AssertionError):
        _assert_annual_return(2.0, 2, upper - 1, lower - 1 - 0.08, 0.08)
    with pytest.raises(AssertionError):
        _assert_annual_return(1.0, 3, upper - lower, upper - lower - 0.08, 0.08)


@pytest.mark.parametrize("annual", [-0.08411385262634063, -0.08411385262634075])
def test_dossier_replay_accepts_both_observed_nrds_roundings(annual: float) -> None:
    _assert_annual_return(6.215455950540957 / 8.09, 3, annual, annual - 0.08, 0.08)


@given(
    years=st.integers(1, 5),
    entry=st.integers(0, 9999),
    sale=st.integers(0, 9999),
    claims=st.integers(0, 2000),
)
def test_net_ceiling_funds_hurdles_and_costs_cannot_help(years, entry, sale, claims):
    from app.research.equity.trading_costs import net_preview

    inputs = _inputs(years=years, cases=_case(claims=claims))
    gross = evaluate(inputs)["base"]
    zero = net_preview(inputs, 0, 0)["cases"]["base"]
    assert zero["net_annual_return"] == gross.annual_return
    assert zero["quoted_price_for_index"] == gross.price_for_index_return
    assert zero["quoted_price_for_required"] == gross.price_for_required_return
    row = net_preview(inputs, entry, sale)["cases"]["base"]
    assert row["net_annual_return"] <= gross.annual_return
    if gross.value_per_share == 0:
        assert row["net_annual_return"] == -1
        assert row["quoted_price_for_index"] == row["quoted_price_for_required"] == 0
        return
    for field, hurdle in [("quoted_price_for_index", 0.08), ("quoted_price_for_required", 0.1)]:
        funded = row[field] * (1 + entry / 10000)
        assert funded * (1 + hurdle) ** years == pytest.approx(
            gross.value_per_share * (1 - sale / 10000), rel=1e-12, abs=0
        )
