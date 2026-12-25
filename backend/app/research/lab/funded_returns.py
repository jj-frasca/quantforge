"""Returns of a long-only portfolio that pays its trading costs out of its own money."""

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
HALVINGS = 60


def after_costs(held: Array, target: Array, cost: float) -> float:
    """What is left of 1 after moving from `held` to `target`, both parts of a whole.

    Solves x + cost * sum|x * target - held| = 1. Cash is the part that is not held.
    """
    low, high = 0.0, 1.0
    for _ in range(HALVINGS):
        middle = (low + high) / 2.0
        if middle + cost * float(np.abs(middle * target - held).sum()) > 1.0:
            high = middle
        else:
            low = middle
    return high


def funded_returns(returns: Array, weights: Array, cost: float) -> tuple[Array, Array]:
    """Net return and amount traded for each period, one row of `weights` chosen before each."""
    if returns.shape != weights.shape or not 0.0 <= cost < 1.0:
        raise ValueError("returns and weights must match, and the cost must be below 1")
    if not np.isfinite(weights).all() or (weights < 0.0).any():
        raise ValueError("weights must be finite and long-only")
    if (weights.sum(axis=1) > 1.0 + 1e-9).any():
        raise ValueError("weights must not need borrowing")
    earned = np.where(weights > 0.0, returns, 0.0)
    if not np.isfinite(earned).all() or (earned < -1.0).any():
        raise ValueError("a held asset has no usable return")
    net, traded = np.zeros(len(returns)), np.zeros(len(returns))
    held = np.zeros(returns.shape[1])
    for period, (gain, target) in enumerate(zip(earned, weights, strict=True)):
        left = after_costs(held, target, cost)
        traded[period] = np.abs(left * target - held).sum()
        ending = left * (1.0 + float(target @ gain))
        if ending <= 0.0:
            raise ValueError("the portfolio is worth nothing")
        net[period] = ending - 1.0
        held = left * target * (1.0 + gain) / ending
    return net, traded
