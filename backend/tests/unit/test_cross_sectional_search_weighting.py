"""ADR-452: the cross-sectional search dispatches to the long-only construction on request and the
experiment record says which construction produced it, so two incomparable runs never look alike."""

import numpy as np
import pandas as pd
import pytest

from app.api.v1.cross_sectional import CrossSectionalView, _view
from app.research.backtesting.metrics import sharpe_ratio
from app.research.cross_sectional.engine import split_panel_holdout
from app.research.cross_sectional.long_only import long_only_portfolio_returns
from app.research.cross_sectional.registry import default_strategies
from app.research.cross_sectional.search import (
    CrossSectionalExperiment,
    Weighting,
    run_cross_sectional_search,
)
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


def test_default_search_records_long_short_weighting() -> None:
    exp = run_cross_sectional_search(
        _drift_panel(), strategy_names=["xs_momentum"], config=_LENIENT
    )
    assert exp.weighting == "long_short"


def test_legacy_record_without_weighting_reads_as_long_short() -> None:
    exp = run_cross_sectional_search(
        _drift_panel(), strategy_names=["xs_momentum"], config=_LENIENT
    )
    payload = exp.model_dump(mode="json")
    del payload["weighting"]
    assert CrossSectionalExperiment.model_validate(payload).weighting == "long_short"


def test_long_only_search_scores_the_holdout_with_the_long_only_book() -> None:
    prices = _drift_panel()
    exp = run_cross_sectional_search(
        prices, strategy_names=["xs_momentum"], config=_LENIENT, weighting="long_only"
    )
    assert exp.weighting == "long_only"
    assert exp.graduate is not None and exp.best_gate_result is not None

    params = {k: v for k, v in exp.graduate.parameters.items() if k != "quantile"}
    quantile = float(exp.graduate.parameters["quantile"])
    signal = default_strategies()["xs_momentum"].build(params)(prices)
    _, holdout = split_panel_holdout(prices)
    expected = long_only_portfolio_returns(signal, prices, quantile=quantile, cost_rate=0.001)
    assert exp.graduate.holdout_sharpe == pytest.approx(sharpe_ratio(expected.loc[holdout.index]))


def test_long_only_and_long_short_searches_differ_on_the_same_panel() -> None:
    prices = _drift_panel()
    short = run_cross_sectional_search(
        prices, strategy_names=["xs_momentum"], config=_LENIENT, weighting="long_short"
    )
    long = run_cross_sectional_search(
        prices, strategy_names=["xs_momentum"], config=_LENIENT, weighting="long_only"
    )
    assert short.trials[0].observed_sharpe != pytest.approx(long.trials[0].observed_sharpe)
    # Same configs searched either way: the construction adds no trials of its own.
    assert short.lifetime_trials == long.lifetime_trials


def test_unknown_weighting_is_refused() -> None:
    with pytest.raises(ValueError, match="weighting"):
        run_cross_sectional_search(
            _drift_panel(),
            strategy_names=["xs_momentum"],
            config=_LENIENT,
            weighting="short_only",  # type: ignore[arg-type]
        )


def test_api_view_publishes_the_construction() -> None:
    prices = _drift_panel()
    weightings: tuple[Weighting, ...] = ("long_short", "long_only")
    for weighting in weightings:
        exp = run_cross_sectional_search(
            prices, strategy_names=["xs_momentum"], config=_LENIENT, weighting=weighting
        )
        assert _view(exp).weighting == weighting
    legacy = _view(exp).model_dump()
    del legacy["weighting"]
    assert CrossSectionalView.model_validate(legacy).weighting == "long_short"
