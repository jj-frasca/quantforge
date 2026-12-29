"""Calm companies held with borrowed money (ADR-557), on made-up returns."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.borrowed_calm import REASONS, START, look, net_gain, sizes
from app.research.lab.style_batch import SORTS, Holding, StylePanel

MONTHS = pd.period_range("1996-12", END, freq="M")
BILLS = pd.Series(0.002, index=MONTHS)
RANDOM = np.random.default_rng(6)
MARKET = pd.Series(RANDOM.normal(0.008, 0.045, len(MONTHS)), index=MONTHS)


def _panel(extra: float) -> StylePanel:
    """The first group moves 0.6 for 1 with the market and earns `extra` a month besides."""
    columns = pd.MultiIndex.from_product([SORTS, range(1, 6)])
    noise = np.random.default_rng(7).normal(0.0, 0.01, (len(MONTHS), len(columns)))
    beta = np.array([0.6 if group == 1 else 1.0 for _, group in columns])
    gain = np.outer(MARKET - BILLS, beta) + noise + 0.002
    gain[:, [group == 1 for _, group in columns]] += extra
    returns = pd.DataFrame(gain, index=MONTHS, columns=columns)
    return StylePanel(returns, pd.DataFrame(1.0, index=MONTHS, columns=columns), MARKET)


def test_the_size_is_one_over_the_earlier_beta_within_limits() -> None:
    calm = 0.8 * (MARKET - BILLS) + BILLS
    size = sizes(calm, MARKET, BILLS)
    assert size.iloc[:36].isna().all() and size.iloc[36:].to_numpy() == pytest.approx(1.25)
    assert sizes(0.1 * calm, MARKET, BILLS).dropna().eq(2.0).all()
    assert sizes(1.5 * calm, MARKET, BILLS).dropna().eq(1.0).all()
    assert sizes(-calm, MARKET, BILLS).dropna().eq(2.0).all()


def test_borrowing_and_trades_are_paid_for() -> None:
    flat = pd.Series(0.0, index=MONTHS)
    held = Holding(flat, flat + 0.2)
    gain = net_gain(held, flat + 1.5, flat, BILLS)
    expected = -0.5 * (0.002 + 0.005 / 12) - 0.001 * 2 * 1.5 * 0.2
    np.testing.assert_allclose(gain.iloc[1:], expected)
    assert gain.iloc[0] == pytest.approx(expected - 0.001 * 1.5)


def test_an_edge_is_found_and_noise_is_not() -> None:
    result = look(_panel(0.004), BILLS)
    assert (result.start, result.end) == (str(START), str(END))
    assert list(result.ideas) == list(REASONS)
    assert all(found.supported for found in result.ideas.values())
    assert not any(found.supported for found in look(_panel(0.0), BILLS).ideas.values())


def test_short_data_is_refused() -> None:
    panel = _panel(0.0)
    late = StylePanel(panel.returns.loc["1998":], panel.weight.loc["1998":], MARKET.loc["1998":])
    for bad, cash in ((late, BILLS), (panel.until(END - 1), BILLS), (panel, BILLS.iloc[:-1])):
        with pytest.raises(ValueError, match="cover"):
            look(bad, cash)
