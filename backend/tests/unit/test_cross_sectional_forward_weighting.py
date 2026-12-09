"""ADR-452: a long-only graduate is frozen with its construction and forward-tested with it, so the
forward record scores the same book the gate graduated."""

import numpy as np
import pandas as pd
import pytest

from app.research.backtesting.metrics import sharpe_ratio
from app.research.cross_sectional.forward import (
    CrossSectionalPosition,
    freeze_cross_sectional_graduate,
    score_forward,
)
from app.research.cross_sectional.long_only import long_only_portfolio_returns
from app.research.cross_sectional.registry import default_strategies
from app.research.cross_sectional.search import run_cross_sectional_search
from app.research.lab.gate import GateConfig

_LENIENT = GateConfig(
    dsr_min=-100.0,
    pbo_max=1.01,
    stability_min=-1.0,
    holdout_sharpe_min=-100.0,
    require_beat_buy_and_hold=False,
)


def _drift_panel(n: int = 800, n_symbols: int = 6, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    drifts = np.linspace(-0.0010, 0.0010, n_symbols)
    steps = rng.normal(0.0, 0.006, (n, n_symbols)) + drifts
    prices = 100.0 * np.cumprod(1.0 + steps, axis=0)
    idx = pd.date_range("2015-01-01", periods=n, freq="B", tz="UTC")
    return pd.DataFrame(prices, index=idx, columns=[f"S{i}" for i in range(n_symbols)])


def _position(panel: pd.DataFrame, weighting: str | None) -> CrossSectionalPosition:
    payload: dict[str, object] = {
        "strategy_name": "xs_momentum",
        "parameters": {"lookback": 126, "skip": 0, "quantile": 0.2},
        "universe_symbols": list(panel.columns),
        "cost_rate": 0.001,
        "frozen_at": panel.index[400].to_pydatetime(),
    }
    if weighting is not None:
        payload["weighting"] = weighting
    return CrossSectionalPosition.model_validate(payload)


def test_position_without_weighting_defaults_to_long_short() -> None:
    assert _position(_drift_panel(), None).weighting == "long_short"


def test_freeze_carries_the_experiment_weighting() -> None:
    panel = _drift_panel()
    exp = run_cross_sectional_search(
        panel, strategy_names=["xs_momentum"], config=_LENIENT, weighting="long_only"
    )
    position = freeze_cross_sectional_graduate(exp, panel.index[-1].to_pydatetime())
    assert position.weighting == "long_only"


def test_long_only_position_is_scored_with_the_long_only_book() -> None:
    panel = _drift_panel()
    position = _position(panel, "long_only")
    signal = default_strategies()["xs_momentum"].build({"lookback": 126, "skip": 0})(panel)
    expected = long_only_portfolio_returns(signal, panel, quantile=0.2, cost_rate=0.001)
    forward = expected.loc[expected.index > panel.index[400]]
    score = score_forward(position, panel)
    assert score.forward_sharpe == pytest.approx(sharpe_ratio(forward))


def test_long_only_and_long_short_positions_score_differently() -> None:
    panel = _drift_panel()
    long_only = score_forward(_position(panel, "long_only"), panel)
    long_short = score_forward(_position(panel, "long_short"), panel)
    assert long_only.forward_sharpe != pytest.approx(long_short.forward_sharpe)
    assert long_only.benchmark_sharpe == pytest.approx(long_short.benchmark_sharpe)


def test_unknown_position_weighting_is_refused() -> None:
    with pytest.raises(ValueError, match="weighting"):
        _position(_drift_panel(), "short_only")
