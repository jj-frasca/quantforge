"""ADR-452: long-only weighting for the cross-sectional graduating path.

Lives in its own module because ADR-442's sealed cohort pins the hashes of `panel.py` and
`engine.py` (policy-manifest.json, seal commit 9ccb8085) -- editing either would invalidate the
proof that the prospective study's evaluation code was frozen before any outcome was observed.
"""

import numpy as np
import pandas as pd
import pytest

from app.research.cross_sectional.long_only import (
    long_only_portfolio_returns,
    long_only_weights,
)
from app.research.cross_sectional.panel import long_short_weights


def _panel(rows: dict[str, list[float]], n_dates: int) -> pd.DataFrame:
    idx = pd.date_range("2020-01-01", periods=n_dates, freq="B", tz="UTC")
    return pd.DataFrame(rows, index=idx)


def _prices(n_dates: int, n_symbols: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    steps = rng.normal(0.0005, 0.01, (n_dates, n_symbols))
    px = 100.0 * np.cumprod(1.0 + steps, axis=0)
    idx = pd.date_range("2015-01-01", periods=n_dates, freq="B", tz="UTC")
    return pd.DataFrame(px, index=idx, columns=[f"S{i}" for i in range(n_symbols)])


def _ranked(prices: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {c: float(len(prices.columns) - i) for i, c in enumerate(prices.columns)},
        index=prices.index,
    )


def test_longs_the_top_and_holds_nothing_short() -> None:
    w = long_only_weights(
        _panel({"A": [1.0], "B": [2.0], "C": [3.0], "D": [4.0]}, 1), quantile=0.25
    )
    row = w.iloc[0]
    assert row["D"] == pytest.approx(1.0)
    assert row["A"] == 0.0  # the bottom is NOT shorted -- the whole point (FINDING-378)
    assert row["B"] == 0.0 and row["C"] == 0.0


def test_weights_are_fully_invested_each_date() -> None:
    # The contrast with dollar-neutral: net exposure 1.0, not 0.0. This is what makes ADR-024's
    # equal-weight long-only buy-and-hold benchmark an apples-to-apples comparison.
    signals = _panel({"A": [1.0], "B": [2.0], "C": [3.0], "D": [4.0], "E": [5.0]}, 1)
    assert long_only_weights(signals, quantile=0.4).iloc[0].sum() == pytest.approx(1.0)
    assert long_short_weights(signals, quantile=0.4).iloc[0].sum() == pytest.approx(0.0)


def test_long_leg_is_split_equally() -> None:
    w = long_only_weights(_panel({"A": [1.0], "B": [2.0], "C": [3.0], "D": [4.0]}, 1), quantile=0.5)
    row = w.iloc[0]
    assert row["D"] == pytest.approx(0.5) and row["C"] == pytest.approx(0.5)
    assert row["A"] == 0.0 and row["B"] == 0.0


def test_nan_signals_are_excluded_but_the_book_stays_invested() -> None:
    w = long_only_weights(_panel({"A": [np.nan], "B": [2.0], "C": [3.0]}, 1), quantile=0.5)
    assert w.iloc[0]["A"] == 0.0
    assert w.iloc[0].sum() == pytest.approx(1.0)


def test_no_valid_names_trades_flat() -> None:
    assert long_only_weights(_panel({"A": [np.nan], "B": [np.nan]}, 1), 0.5).iloc[0].sum() == 0.0


def test_a_single_valid_name_takes_the_whole_leg() -> None:
    # long_short needs two names to form both legs and trades flat; long_only does not.
    signals = _panel({"A": [np.nan], "B": [1.0]}, 1)
    assert long_only_weights(signals, quantile=0.5).iloc[0]["B"] == pytest.approx(1.0)
    assert long_short_weights(signals, quantile=0.5).iloc[0].sum() == pytest.approx(0.0)


@pytest.mark.parametrize("bad", [0.0, -0.1, 0.51, 1.0])
def test_quantile_domain_matches_long_short(bad: float) -> None:
    signals = _panel({"A": [1.0], "B": [2.0]}, 1)
    with pytest.raises(ValueError, match="quantile"):
        long_only_weights(signals, quantile=bad)
    with pytest.raises(ValueError, match="quantile"):
        long_short_weights(signals, quantile=bad)


def test_infinite_signals_are_refused_like_long_short() -> None:
    signals = _panel({"A": [np.inf], "B": [1.0]}, 1)
    with pytest.raises(ValueError, match="infinite"):
        long_only_weights(signals, quantile=0.5)


# ---- portfolio returns ----------------------------------------------------------------------


def test_portfolio_returns_differ_from_the_dollar_neutral_book() -> None:
    from app.research.cross_sectional.engine import portfolio_returns

    prices = _prices(12, 4, 7)
    signals = _ranked(prices)
    lo = long_only_portfolio_returns(signals, prices, quantile=0.5)
    ls = portfolio_returns(signals, prices, quantile=0.5)
    assert not np.allclose(lo.to_numpy(), ls.to_numpy())


def test_portfolio_returns_are_causal_bar_zero_earns_nothing_gross() -> None:
    # Same no-look-ahead contract as the sealed engine: weights.shift(1) means bar 0 earns no
    # GROSS return. It still pays the entry cost, because turnover on bar 0 is fillna(|weights|)
    # -- building the initial book is a real trade. So the causality assertion must be made at
    # zero cost; asserting 0.0 at the default cost_rate tests the cost model, not causality.
    prices = _prices(8, 3, 2)
    free = long_only_portfolio_returns(_ranked(prices), prices, quantile=0.5, cost_rate=0.0)
    assert free.iloc[0] == pytest.approx(0.0)
    assert list(free.index) == list(prices.index)


def test_bar_zero_entry_cost_is_one_leg_not_two() -> None:
    # The dollar-neutral book builds +1 and -1 (gross 2.0) on bar 0; long-only builds only +1.
    # At cost_rate=0.001 that is -0.002 vs -0.001 -- a real economic difference in gross
    # exposure, flowing through the SAME shared cost accounting (ADR-452).
    from app.research.cross_sectional.engine import portfolio_returns

    prices = _prices(8, 3, 2)
    signals = _ranked(prices)
    assert long_only_portfolio_returns(signals, prices, quantile=0.5, cost_rate=0.001).iloc[
        0
    ] == pytest.approx(-0.001)
    assert portfolio_returns(signals, prices, quantile=0.5, cost_rate=0.001).iloc[
        0
    ] == pytest.approx(-0.002)


def test_costs_reduce_returns_monotonically() -> None:
    prices = _prices(20, 4, 5)
    signals = _ranked(prices)
    free = long_only_portfolio_returns(signals, prices, quantile=0.5, cost_rate=0.0)
    paid = long_only_portfolio_returns(signals, prices, quantile=0.5, cost_rate=0.01)
    assert paid.sum() < free.sum()


def test_negative_cost_rate_is_refused() -> None:
    prices = _prices(5, 2, 1)
    with pytest.raises(ValueError, match="cost_rate"):
        long_only_portfolio_returns(_ranked(prices), prices, quantile=0.5, cost_rate=-0.001)


def test_signal_names_must_have_price_columns() -> None:
    prices = _prices(5, 2, 1)
    bad = pd.DataFrame({"NOPE": [1.0] * 5}, index=prices.index)
    with pytest.raises(ValueError, match="price columns"):
        long_only_portfolio_returns(bad, prices, quantile=0.5)
