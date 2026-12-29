"""Closed-end funds in January (ADR-551), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.fund_discounts import HEDGES, SIZE, FundPanel, exposures
from app.research.lab.funds_in_january import january_gain, look, losers

MONTHS = pd.period_range("2009-02", END, freq="M")
BILLS = pd.Series(0.001, index=MONTHS)
HEDGE = pd.DataFrame(
    np.random.default_rng(7).normal(0.004, [0.045, 0.02, 0.025, 0.015], (len(MONTHS), 4)),
    index=MONTHS,
    columns=list(HEDGES),
)
MARKET = HEDGE["SPY"]
NAMES = [f"F{number:02d}" for number in range(60)]


def _panel(rebound: float) -> FundPanel:
    """Bond funds whose price follows their value. The year's losers gain `rebound` in January."""
    drawn = np.random.default_rng(1)

    def table(data: np.ndarray) -> pd.DataFrame:
        return pd.DataFrame(data, index=MONTHS, columns=NAMES)

    value = table(HEDGE[["IEF"]].to_numpy() + drawn.normal(0.0, 0.01, (len(MONTHS), 60)))
    price = value + drawn.normal(0.0, 0.01, value.shape)
    for month in MONTHS[MONTHS.month == 1][1:]:
        lost = (1.0 + price.loc[month - 12 : month - 2]).prod().sort_values().index[:12]
        price.loc[month, lost] += rebound
    flat = np.ones(value.shape)
    return FundPanel(table(-0.05 * flat), price, value, table(1e6 * flat))


def test_the_funds_that_lost_most_before_december_are_chosen() -> None:
    panel = _panel(0.0)
    panel.price_return.loc["2015-03", NAMES[5]] = -0.5
    panel.price_return.loc["2015-12", NAMES[6]] = -0.5
    panel.price_return.loc["2015-03", NAMES[7]] = -0.6
    panel.daily_dollars.loc["2015-12", NAMES[7]] = 1000.0
    found = exposures(panel, HEDGE, BILLS)
    chosen, allowed = losers(panel, found, pd.Period("2015-12", "M"))
    assert chosen[0] == NAMES[5] and len(chosen) == 59 // 5
    assert NAMES[7] not in allowed and len(allowed) == 59
    # December's own fall is not known in time, so it changes nothing.
    panel.price_return.loc["2015-12", NAMES[6]] = 0.5
    again, _ = losers(panel, found, pd.Period("2015-12", "M"))
    assert list(again) == list(chosen)


def test_a_flat_january_costs_the_trades_the_charge_and_bills() -> None:
    panel = _panel(0.0)
    found = exposures(panel, HEDGE, BILLS)
    month = pd.Period("2016-01", "M")
    panel.price_return.loc[month] = 0.0
    found.betas[month - 1].loc[:] = 0.0
    gain = january_gain(pd.Index(NAMES), panel, found, HEDGE.loc[:month], 0.001)
    assert gain == pytest.approx(0.9975 / 1.0025 - 1.0 - 0.001 - 0.005 / 12)


def test_a_rebound_is_found_and_noise_is_not() -> None:
    result = look(MARKET, BILLS, _panel(0.03), HEDGE)
    assert result.supported and result.januaries_that_gained == 14 == len(result.by_january)
    assert result.january_vs_all_funds == pytest.approx(0.8 * 0.03, abs=0.004)
    held = result.look.ideas["funds_in_january"].average_held
    assert held == pytest.approx(SIZE * 14 / 176)
    assert not look(MARKET, BILLS, _panel(0.0), HEDGE).supported


def test_missing_data_is_refused() -> None:
    panel = _panel(0.0)
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, panel, HEDGE.drop(pd.Period("2015-05", "M")))
    panel.price_return.loc["2016-01"] = np.nan
    with pytest.raises(ValueError, match="usable return"):
        look(MARKET, BILLS, panel, HEDGE)
    panel.daily_dollars.loc["2014-12"] = 0.0
    with pytest.raises(ValueError, match="too few"):
        look(MARKET, BILLS, panel, HEDGE)
