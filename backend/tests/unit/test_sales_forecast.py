from datetime import date, timedelta
from typing import Any

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.equity import sales_forecast as sf

BY = date(2030, 1, 1)
TAG = sf.REVENUE[0]


def _row(start: str, end: str, value: float, **other: Any) -> dict[str, Any]:
    return {"form": "10-K", "accn": "a", "filed": "2028-02-20", "start": start, "end": end} | {
        "val": value,
        **other,
    }


def _years(now: float, before: float, **other: Any) -> list[dict[str, Any]]:
    return [
        _row("2026-01-01", "2026-12-31", before, **other),
        _row("2027-01-01", "2027-12-31", now, **other),
    ]


def _growth(rows: list[dict[str, Any]], by: date = BY) -> list[sf.Growth]:
    return sf.filed_growth(TAG, rows, "10-K", sf.YEAR_DAYS, by)


def test_growth_uses_two_years_of_one_filing() -> None:
    (found,) = _growth(_years(110.0, 100.0))
    assert found.growth == pytest.approx(0.10)
    assert (found.end, found.sales) == (date(2027, 12, 31), 110.0)


def test_a_restated_year_before_comes_from_the_same_filing() -> None:
    old = [_row("2026-01-01", "2026-12-31", 200.0, accn="old", filed="2027-02-20")]
    found = _growth(old + _years(110.0, 100.0))
    assert [g.growth for g in found] == [pytest.approx(0.10)]


def test_a_53rd_week_is_not_growth() -> None:
    rows = [_row("2026-02-01", "2027-01-30", 364.0), _row("2027-01-31", "2028-02-05", 371.0)]
    assert _growth(rows)[0].growth == pytest.approx(0.0)


@pytest.mark.parametrize(
    "rows",
    [
        _years(110.0, 100.0, form="10-K/A"),
        _years(110.0, 100.0, filed="2030-01-02"),
        _years(110.0, 0.0),
        _years(110.0, 100.0)[1:],
        [_row("2026-10-01", "2026-12-31", 25.0), _row("2027-10-01", "2027-12-31", 30.0)],
    ],
)
def test_unusable_filings_give_no_growth(rows: list[dict[str, Any]]) -> None:
    assert _growth(rows) == []


def test_latest_growth_prefers_the_part_year_filed_since() -> None:
    part = [
        _row("2027-01-01", "2027-09-30", 70.0, form="10-Q", accn="q"),
        _row("2028-01-01", "2028-09-30", 91.0, form="10-Q", accn="q"),
    ]
    found = sf.latest_growth({TAG: _years(110.0, 100.0) + part}, BY)
    assert found is not None
    # 2028 has one more day.
    assert found[1] == pytest.approx(1.3 * 273 / 274 - 1.0)
    before = sf.latest_growth({TAG: _years(110.0, 100.0)}, BY)
    assert before is not None and before[1] == pytest.approx(0.10)


def test_a_company_that_changed_its_revenue_item_is_left_out() -> None:
    part = [
        _row("2027-01-01", "2027-09-30", 70.0, form="10-Q", accn="q"),
        _row("2028-01-01", "2028-09-30", 91.0, form="10-Q", accn="q"),
    ]
    assert sf.latest_growth({TAG: _years(110.0, 100.0), sf.REVENUE[1]: part}, BY) is None
    assert sf.latest_growth({}, BY) is None


def test_expected_growth_stops_at_the_ends_of_the_range() -> None:
    trend = pd.Series([-0.5, -0.1, 0.1, 0.25, 3.0])
    line = sf.expected(trend, (0.02, 0.5))
    assert line.tolist() == pytest.approx([-0.03, -0.03, 0.07, 0.145, 0.145])


def _case(skill: float, n: int = 300, seed: int = 3) -> tuple[pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(seed)
    lean, noise = rng.normal(size=(2, n))
    names = [f"C{i:03d}" for i in range(n)]
    rule = rng.uniform(-0.02, 0.14, n)
    frozen = pd.DataFrame(
        {"industry": np.arange(n) % 40, "rule": rule, "page": rule + 0.05 * skill * lean},
        index=names,
    ).assign(lean=lean)
    return frozen, pd.Series(rule + 0.05 * (skill * lean + noise), index=names)


def test_real_skill_passes_and_is_closer() -> None:
    look = sf.sales_look(*_case(1.0))
    assert look.passed and look.passed_if_missing_are_wrong
    assert look.correlation > 0.5
    assert look.closeness.low <= look.closeness.difference <= look.closeness.high < 0.0


def test_opposite_skill_does_not_pass() -> None:
    frozen, outcome = _case(1.0)
    look = sf.sales_look(frozen.assign(lean=-frozen["lean"]), outcome)
    assert look.p <= sf.LIMIT
    assert not look.passed


def test_missing_results_count_as_wrong_in_the_strict_answer() -> None:
    frozen, outcome = _case(0.3)
    full = sf.sales_look(frozen, outcome)
    look = sf.sales_look(frozen, outcome.iloc[40:])
    assert look.companies == 300
    assert look.missing == 40
    assert full.passed and full.passed_if_missing_are_wrong
    assert look.passed and not look.passed_if_missing_are_wrong


def test_order_does_not_matter() -> None:
    frozen, outcome = _case(0.2)
    mixed = frozen.sample(frac=1.0, random_state=1)
    assert sf.sales_look(mixed, outcome) == sf.sales_look(frozen, outcome)


def test_a_level_shift_common_to_all_companies_changes_nothing() -> None:
    frozen, outcome = _case(0.2)
    look, shifted = sf.sales_look(frozen, outcome), sf.sales_look(frozen, outcome - 0.2)
    assert shifted.p == look.p
    assert shifted.closeness.difference == pytest.approx(look.closeness.difference)


def test_too_few_results_give_no_verdict() -> None:
    frozen, outcome = _case(0.2)
    with pytest.raises(ValueError, match="no verdict"):
        sf.sales_look(frozen, outcome.iloc[50:])
    with pytest.raises(ValueError, match="only 150 companies"):
        sf.sales_look(frozen.iloc[:150], outcome)
    with pytest.raises(ValueError, match="in 3 industries"):
        sf.sales_look(frozen.assign(industry=np.arange(300) % 3), outcome)


@given(st.lists(st.floats(-1.0, 1.0), min_size=2, max_size=30))
def test_p_is_a_probability_and_ignores_the_direction(values: list[float]) -> None:
    scores, industry = pd.Series(values), pd.Series(range(len(values))) % 5
    p = sf.shuffled_p(scores, industry)
    assert 0.0 < p <= 1.0
    assert sf.shuffled_p(-scores, industry) == p


def test_a_single_industry_can_never_be_significant() -> None:
    assert sf.shuffled_p(pd.Series([1.0] * 50), pd.Series([7] * 50)) == 1.0


def test_filings_after_the_cut_off_are_ignored() -> None:
    assert _growth(_years(110.0, 100.0), date(2028, 2, 20) - timedelta(days=1)) == []


def test_the_settings_are_the_ones_in_the_decision() -> None:
    assert (sf.LIMIT, sf.MIN_COMPANIES, sf.MIN_INDUSTRIES, sf.MOST_MISSING) == (0.04, 200, 20, 0.15)
    assert (sf.RULE, sf.TREND_RANGE, sf.SHUFFLES) == ((0.026, 0.457), (-0.10, 0.25), 20_000)


def test_a_filing_counts_on_the_last_day_and_with_ten_days_of_difference() -> None:
    assert len(_growth(_years(110.0, 100.0), date(2028, 2, 20))) == 1
    now = _row("2027-01-01", "2027-12-31", 110.0)
    # 355 days against 365, and then 354.
    assert len(_growth([_row("2026-01-11", "2026-12-31", 100.0), now])) == 1
    assert _growth([_row("2026-01-12", "2026-12-31", 100.0), now]) == []


def test_the_latest_year_and_the_latest_part_of_a_year_are_used() -> None:
    old = [
        _row("2025-01-01", "2025-12-31", 50.0, accn="old", filed="2027-02-20"),
        _row("2026-01-01", "2026-12-31", 100.0, accn="old", filed="2027-02-20"),
    ]
    parts = [
        _row(f"{year}-01-01", f"{year}-{end}", sales, form="10-Q", accn=end)
        for end, sales_by_year in (("06-30", (50.0, 100.0)), ("09-30", (70.0, 77.0)))
        for year, sales in zip((2027, 2028), sales_by_year, strict=True)
    ]
    found = sf.latest_growth({TAG: old + _years(110.0, 100.0) + parts}, BY)
    assert found is not None
    assert found[0].end == date(2027, 12, 31)
    assert found[1] == pytest.approx(1.1 * 273 / 274 - 1.0)


def test_ranks_run_evenly_around_zero() -> None:
    assert sf._ranks(pd.Series([10.0, 30.0, 20.0, 40.0])).tolist() == [-0.75, 0.25, -0.25, 0.75]


def test_p_matches_the_share_of_signs_counted_by_hand() -> None:
    # Three equal industries: only two of the eight sign patterns reach the full total.
    p = sf.shuffled_p(pd.Series([1.0] * 6), pd.Series([1, 1, 2, 2, 3, 3]))
    assert p == pytest.approx(0.25, abs=0.015)


def test_the_interval_draws_whole_industries() -> None:
    table = pd.DataFrame(
        {"outcome": [0.0, 0.1, 0.5], "page": 0.0, "rule": [0.0, 0.0, 0.5], "industry": 1}
    )
    # Misses around the median: page 0.1, 0 and 0.4, rule 0, 0.1 and 0.
    found = sf._closeness(table)
    assert (found.page_miss, found.rule_miss) == pytest.approx((0.1, 0.0))
    assert (found.low, found.difference, found.high) == pytest.approx((0.1, 0.1, 0.1))


def test_a_missing_result_adds_nothing_to_either_side() -> None:
    frozen, outcome = _case(0.2)
    missing = frozen.index[:40]
    turned = frozen.copy()
    turned.loc[missing, "lean"] = frozen.loc[missing, "lean"].to_numpy()[::-1]
    first, second = (sf.sales_look(table, outcome.iloc[40:]) for table in (frozen, turned))
    assert first.p == second.p


def test_the_smallest_sample_that_gives_a_verdict() -> None:
    frozen, outcome = _case(0.2)
    assert sf.sales_look(frozen, outcome.iloc[45:]).missing == 45
    with pytest.raises(ValueError, match="46 of 300"):
        sf.sales_look(frozen, outcome.iloc[46:])
    small = frozen.iloc[:200].assign(industry=np.arange(200) % 20)
    assert sf.sales_look(small, outcome).industries == 20
