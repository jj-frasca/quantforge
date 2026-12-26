from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from app.research.equity.business_forecast import (
    LIMIT,
    added_value,
    freeze,
    growth_look,
    margin_look,
    matched_growth,
)


def _quarters(rows: dict[int, dict[str, float]]) -> pd.DataFrame:
    return pd.DataFrame(rows).T


def test_growth_uses_only_quarters_filed_in_both_years() -> None:
    revenue = _quarters(
        {
            1: {"2025Q1": 10, "2025Q2": 10, "2025Q3": 10, "2026Q1": 11, "2026Q2": 12, "2026Q3": 13},
            2: {"2025Q1": 10, "2025Q3": 10, "2026Q1": 11, "2026Q2": 99, "2026Q3": 11},
            3: {"2025Q1": 10, "2026Q1": 50},
        }
    )
    growth = matched_growth(revenue, 2026, (1, 2, 3), least=2)
    assert growth[1] == pytest.approx(0.2)
    assert growth[2] == pytest.approx(0.1)
    assert 3 not in growth.index


def test_growth_needs_positive_revenue_a_year_before() -> None:
    revenue = _quarters({1: {"2025Q1": 0.0, "2026Q1": 5.0}, 2: {"2025Q1": -4.0, "2026Q1": 5.0}})
    assert matched_growth(revenue, 2026, (1,), least=1).empty


def _sample(
    skill: float, seed: int = 0, n: int = 400
) -> tuple[pd.Series, pd.DataFrame, pd.Series, pd.Series]:
    rng = np.random.default_rng(seed)
    industry = pd.Series(rng.integers(0, 40, n))
    rule, extra = rng.standard_normal(n), rng.standard_normal(n)
    outcome = pd.Series(0.5 * rule + extra)
    estimate = pd.Series(0.5 * rule + skill * extra + rng.standard_normal(n))
    return outcome, pd.DataFrame({"rule": rule}), estimate, industry


def test_an_estimate_with_its_own_information_passes() -> None:
    result = added_value(*_sample(0.5))
    assert result.passed
    assert result.weight > 0.0
    assert result.p <= LIMIT
    assert result.companies == 400


def test_an_estimate_that_only_repeats_the_rule_rarely_passes() -> None:
    passes = [added_value(*_sample(0.0, seed)).passed for seed in range(200)]
    assert np.mean(passes) <= 0.05


def test_an_estimate_that_points_the_wrong_way_does_not_pass() -> None:
    result = added_value(*_sample(-0.5))
    assert not result.passed
    assert result.p > 0.5


def test_only_the_order_of_the_estimates_counts() -> None:
    outcome, rules, estimate, industry = _sample(0.3)
    assert added_value(outcome, rules, estimate, industry) == added_value(
        np.exp(outcome), rules, np.exp(estimate), industry
    )


def test_luck_shared_by_an_industry_does_not_count_as_skill() -> None:
    n, grouped, alone = 400, [], []
    for seed in range(150):
        rng = np.random.default_rng(seed)
        industry = pd.Series(rng.integers(0, 40, n))
        outcome = pd.Series(rng.standard_normal(40)[industry] + rng.standard_normal(n))
        estimate = pd.Series(rng.standard_normal(40)[industry] + rng.standard_normal(n))
        rules = pd.DataFrame({"rule": rng.standard_normal(n)})
        grouped.append(added_value(outcome, rules, estimate, industry).passed)
        alone.append(added_value(outcome, rules, estimate, pd.Series(range(n))).passed)
    assert np.mean(alone) > 4 * LIMIT
    assert np.mean(grouped) <= 0.05


def test_too_few_companies_or_gaps_are_refused() -> None:
    outcome, rules, estimate, industry = _sample(0.3, n=150)
    with pytest.raises(ValueError, match="150 companies"):
        added_value(outcome, rules, estimate, industry)
    outcome, rules, estimate, industry = _sample(0.3)
    outcome[3] = np.nan
    with pytest.raises(ValueError, match="finite"):
        added_value(outcome, rules, estimate, industry)


def test_an_estimate_equal_to_the_rule_is_refused() -> None:
    outcome, rules, _, industry = _sample(0.3)
    with pytest.raises(ValueError, match="repeats"):
        added_value(outcome, rules, rules["rule"], industry)


def _frozen(n: int = 300) -> pd.DataFrame:
    rng = np.random.default_rng(5)
    return pd.DataFrame(
        {
            "cik": np.arange(n),
            "industry": rng.integers(10, 60, n),
            "trend": rng.normal(0.05, 0.1, n),
            "bear_growth": -0.05,
            "growth": rng.normal(0.04, 0.03, n),
            "bull_growth": 0.12,
            "margin": rng.uniform(0.05, 0.3, n),
        },
        index=[f"S{i}" for i in range(n)],
    )


def test_growth_look_matches_companies_by_number_and_counts_the_missing() -> None:
    frozen = _frozen()
    actual = frozen["growth"].to_numpy() + 0.02
    revenue = pd.DataFrame(
        {
            "2026Q1": 100.0,
            "2026Q2": 100.0,
            "2027Q1": 100 * (1 + actual),
            "2027Q2": 100 * (1 + actual),
        },
        index=frozen["cik"],
    ).iloc[:280]
    result = growth_look(frozen, revenue)
    assert result.answer.passed
    assert (result.answer.companies, result.missing) == (280, 20)
    assert result.typical_gap == pytest.approx(0.02)
    assert result.below_bear == pytest.approx(float((actual[:280] < -0.05).mean()))
    assert result.above_bull == pytest.approx(float((actual[:280] > 0.12).mean()))


def test_growth_look_leaves_out_companies_without_a_trend() -> None:
    frozen = _frozen()
    frozen.loc["S0", "trend"] = np.nan
    revenue = pd.DataFrame(
        {"2026Q1": 1.0, "2026Q2": 1.0, "2027Q1": 1.1, "2027Q2": 1.0 + frozen["cik"] / 999},
        index=frozen["cik"],
    )
    assert growth_look(frozen, revenue).answer.companies == 299


def test_no_verdict_when_too_many_results_are_missing() -> None:
    frozen = _frozen()
    revenue = pd.DataFrame(
        {"2026Q1": 1.0, "2026Q2": 1.0, "2027Q1": 1.1, "2027Q2": 1.2}, index=frozen["cik"]
    )
    with pytest.raises(ValueError, match="missing"):
        growth_look(frozen, revenue.iloc[:210])


def test_margin_look_needs_five_years_and_the_result() -> None:
    frozen = _frozen()
    rng = np.random.default_rng(8)
    margins = pd.DataFrame(
        {year: rng.uniform(0.0, 0.3, len(frozen)) for year in range(2022, 2027)},
        index=frozen["cik"],
    )
    margins[2027] = frozen["margin"].to_numpy() + 0.01
    margins.loc[0, 2024] = np.nan
    result = margin_look(frozen, margins)
    assert result.answer.passed
    assert result.answer.companies == 299
    assert result.typical_gap == pytest.approx(0.01)
    assert result.below_bear is None


def test_freeze_takes_one_row_for_each_company() -> None:
    root = Path(__file__).resolve().parents[3] / "docs/equity"
    table = freeze(root, pd.DataFrame({"2025Q1": [1.0]}, index=[1]), defaultdict(lambda: 7372))
    assert table["cik"].is_unique
    assert "CENTA" in table.index
    assert "CENT" not in table.index
    assert (table["industry"] == 73).all()
    assert table["trend"].isna().all()
    assert (table["bear_growth"] <= table["bull_growth"]).all()
