"""Closed-end funds below the value they own (ADR-549), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.fund_discounts import (
    HEDGES,
    REASONS,
    SIZE,
    START,
    FundPanel,
    choose,
    exposures,
    look,
)

MONTHS = pd.period_range("2009-02", END, freq="M")
BILLS = pd.Series(0.001, index=MONTHS)
RANDOM = np.random.default_rng(7)
HEDGE = pd.DataFrame(
    RANDOM.normal(0.004, [0.045, 0.02, 0.025, 0.015], (len(MONTHS), 4)),
    index=MONTHS,
    columns=list(HEDGES),
)
MARKET = HEDGE["SPY"]
NAMES = [f"F{number:02d}" for number in range(40)]


def _panel(pull: float, seed: int = 1, noise: float = 0.01) -> FundPanel:
    """Thirty share funds and ten bond funds. `pull` is how fast a discount returns to 5 %."""
    drawn = np.random.default_rng(seed)
    beta = np.where(np.arange(40) < 30, 1.0, 0.0)
    value = (
        np.outer(HEDGE["SPY"], beta)
        + np.outer(HEDGE["IEF"], 1.0 - beta)
        + drawn.normal(0.0, noise, (len(MONTHS), 40))
    )
    discount = np.full((len(MONTHS), 40), -0.05)
    for row in range(1, len(MONTHS)):
        shock = drawn.normal(0.0, 0.02, 40)
        discount[row] = discount[row - 1] - pull * (discount[row - 1] + 0.05) + shock
        if pull == 0.0:
            discount[row] = np.clip(discount[row], -0.3, 0.3)
    level = 1.0 + discount
    moved = np.vstack([np.ones(40), level[1:] / level[:-1]])

    def table(data: np.ndarray) -> pd.DataFrame:
        return pd.DataFrame(data, index=MONTHS, columns=NAMES)

    price = (1.0 + value) * moved - 1.0
    return FundPanel(table(discount), table(price), table(value), table(np.full_like(value, 1e6)))


def test_exposures_find_the_share_funds_a_month_later() -> None:
    found = exposures(_panel(0.2), HEDGE, BILLS)
    assert found.is_share_fund.index[0] == MONTHS[35] + 1
    last = found.is_share_fund.iloc[-1].astype(bool)
    assert last[NAMES[:30]].all() and not last[NAMES[30:]].any()
    betas = found.betas[END]
    np.testing.assert_allclose(betas.loc["SPY", NAMES[:30]].astype(float), 1.0, atol=0.25)


def test_a_held_fund_stays_until_it_leaves_the_lowest_two_fifths() -> None:
    months = pd.period_range("2020-01", periods=3, freq="M")
    first = np.arange(10.0)
    second = np.array([3.0, 8, 0, 1, 2, 4, 5, 6, 7, 9])
    third = np.array([4.0, 8, 0, 1, 2, 3, 5, 6, 7, 9])
    score = pd.DataFrame([first, second, third], index=months)
    parts = choose(score, score.notna())
    assert list(parts.columns[parts.iloc[0] > 0]) == [0, 1]
    assert list(parts.columns[parts.iloc[1] > 0]) == [0, 2]
    assert list(parts.columns[parts.iloc[2] > 0]) == [2, 3]
    assert parts.sum(axis=1).to_numpy() == pytest.approx(1.0)


def test_discounts_that_return_to_normal_are_found_after_costs() -> None:
    result = look(MARKET, BILLS, _panel(0.4), HEDGE)
    assert list(result.look.ideas) == list(REASONS)
    assert (result.look.start, result.look.end) == (str(START), str(END))
    hedged = result.look.ideas["wider_than_usual_hedged"]
    assert hedged.supported and hedged.average_held == SIZE
    assert result.look.ideas["wider_than_usual"].supported
    assert result.yearly_vs_all_funds["wider_than_usual"] > 0.02
    assert result.average_funds_held["wide_discounts"] == 6.0


def test_discounts_that_wander_are_not_supported() -> None:
    result = look(MARKET, BILLS, _panel(0.0, seed=3), HEDGE)
    assert not any(found.supported for found in result.look.ideas.values())


def test_a_choice_never_uses_a_later_month() -> None:
    panel = _panel(0.4)
    later = FundPanel(*(table.copy() for table in panel))
    for table in later[:3]:
        table.loc["2020-01":] = table.loc["2020-01":] * 0.5
    before, after = (exposures(data, HEDGE, BILLS).is_share_fund for data in (panel, later))
    pd.testing.assert_frame_equal(before.loc[:"2020-01"], after.loc[:"2020-01"])


def test_thinly_traded_funds_and_holes_are_left_out() -> None:
    panel = _panel(0.4)
    panel.daily_dollars[NAMES[0]] = 1000.0
    panel.discount[NAMES[0]] = -0.4
    look(MARKET, BILLS, panel, HEDGE)
    panel.price_return.loc["2015-05"] = np.nan
    with pytest.raises(ValueError, match="usable return"):
        look(MARKET, BILLS, panel, HEDGE)
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, panel, HEDGE.drop(pd.Period("2015-05", "M")))
