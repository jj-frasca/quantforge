"""Survey answers are used only once printed, and judged against the same average share (ADR-534)."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.survey_timing import REASONS, STARTS, look, shares

MONTHS = pd.period_range("1946-06", "2026-10", freq="M")
SURVEYS = pd.PeriodIndex([m for m in MONTHS if m.month in (6, 12)], freq="M")
QUARTERS = pd.PeriodIndex([m for m in MONTHS if m.month % 3 == 0 and str(m) >= "1990-06"], freq="M")


def _surveys(seed: int = 5) -> tuple[pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(seed)
    forecasts = pd.DataFrame(
        rng.normal(size=(len(SURVEYS), 3)), index=SURVEYS, columns=["output", "prices", "spread"]
    )
    forecasts.iloc[0] = np.nan
    forecasts.loc[: pd.Period("1951-12", "M"), "prices"] = np.nan
    return forecasts, pd.Series(rng.normal(size=len(QUARTERS)), index=QUARTERS)


def _returns(
    chosen: pd.DataFrame, idea: str = "", edge: float = 0.0
) -> tuple[pd.Series, pd.Series]:
    noise = np.random.default_rng(8).normal(0.0, 0.02, len(MONTHS))
    market = pd.Series(noise - noise.mean() + 0.006, index=MONTHS)
    if idea:
        market += np.where(chosen[idea].shift(1) == 1.5, edge, -edge)
    return market, pd.Series(0.003, index=MONTHS)


def test_a_forecast_is_used_from_the_end_of_the_month_after_the_survey() -> None:
    forecasts, banks = _surveys()
    before = shares(forecasts, banks, MONTHS)
    forecasts.loc[pd.Period("2000-06", "M"), :] = [-99.0, -99.0, 99.0]
    after = shares(forecasts, banks, MONTHS)
    first = pd.Period("2000-07", "M")
    ideas = ["gloomy_forecasts", "doubted_shares", "forecasters_disagree"]
    pd.testing.assert_frame_equal(before.loc[: first - 1], after.loc[: first - 1])
    assert (after.loc[first, ideas] == 1.5).all()
    assert (after.loc[first + 5, ideas] == 1.5).all()


def test_the_banks_answer_is_used_from_the_end_of_its_quarter() -> None:
    forecasts, banks = _surveys()
    banks[:] = 10.0
    banks.loc[pd.Period("2008-03", "M")] = -1.0
    share = shares(forecasts, banks, MONTHS)["easier_loans"]
    assert list(share.loc["2008-02":"2008-06"]) == [0.5, 1.5, 1.5, 1.5, 0.5]
    banks.loc[pd.Period("2008-06", "M")] = 0.0
    assert shares(forecasts, banks, MONTHS)["easier_loans"].loc["2008-06"] == 0.5


def test_a_survey_without_an_answer_keeps_the_last_choice() -> None:
    forecasts, banks = _surveys()
    forecasts.loc[pd.Period("1969-06", "M"), "prices"] = np.nan
    share = shares(forecasts, banks, MONTHS)["doubted_shares"]
    assert share.loc["1969-07"] == share.loc["1969-06"]


def test_every_idea_has_a_choice_from_its_first_month() -> None:
    chosen = shares(*_surveys(), MONTHS)
    assert set(REASONS) == set(STARTS) == set(chosen)
    for idea, start in STARTS.items():
        assert chosen[idea].loc[start - 1 :].notna().all()
        assert np.isnan(chosen[idea].loc[start - 2])


@pytest.mark.parametrize("idea", list(STARTS))
def test_a_planted_effect_is_found(idea: str) -> None:
    chosen = shares(*_surveys(), MONTHS)
    found = look(*_returns(chosen, idea, 0.006), chosen).ideas
    assert found[idea].supported
    assert sum(result.supported for result in found.values()) == 1


def test_no_effect_is_not_support() -> None:
    chosen = shares(*_surveys(), MONTHS)
    assert not any(result.supported for result in look(*_returns(chosen), chosen).ideas.values())


def test_always_holding_more_is_not_support() -> None:
    forecasts, banks = _surveys()
    banks[:] = -5.0
    chosen = shares(forecasts, banks, MONTHS)
    result = look(*_returns(chosen), chosen).ideas["easier_loans"]
    assert result.average_share == 1.5
    assert result.yearly_vs_market > 0.0 > result.yearly_vs_matched
    assert not result.supported


def test_short_inputs_are_refused() -> None:
    chosen = shares(*_surveys(), MONTHS)
    market, bills = _returns(chosen)
    with pytest.raises(ValueError, match="too early"):
        look(market.iloc[:-1], bills.iloc[:-1], chosen)
    chosen.loc["1990-06", "easier_loans"] = np.nan
    with pytest.raises(ValueError, match="no survey"):
        look(market, bills, chosen)


def test_surveys_out_of_order_are_refused() -> None:
    forecasts, banks = _surveys()
    with pytest.raises(ValueError, match="order of time"):
        shares(forecasts.iloc[::-1], banks, MONTHS)
