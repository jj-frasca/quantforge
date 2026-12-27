"""Fixed academic comparison of industry sensitivity to bill returns (ADR-518)."""

from typing import Any

import numpy as np
import pandas as pd

from app.research.cross_sectional.preregistered_active_test import hac_one_sided_t, hac_t_rows
from app.research.lab.funded_period import scheduled_period
from app.research.lab.industry_batch import hac_lag

BLOCKS = 100
COST = 0.001
HISTORY = pd.period_range("1969-10", "2026-10", freq="M")


def weights(
    assets: pd.DataFrame, factors: pd.DataFrame, first: pd.Period
) -> tuple[pd.Series, pd.Series]:
    """Use only the sixty months ending three months before the holding month."""
    dates = pd.period_range(end=first - 3, periods=61, freq="M")
    rf = factors.loc[dates, "RF"]
    sample = assets.loc[dates[1:]]
    eligible = np.isfinite(sample).all(axis=0)
    if eligible.sum() < 10:
        raise ValueError("fewer than ten industries")
    equal = eligible / eligible.sum()
    direction = np.sign(rf.iloc[-1] - rf.iloc[-7])
    if direction == 0:
        return equal, equal
    design = np.column_stack((np.ones(60), factors.loc[dates[1:], "Mkt-RF"], np.diff(rf)))
    fit, _, rank, _ = np.linalg.lstsq(design, sample.loc[:, eligible].to_numpy(), rcond=1e-12)
    if rank != 3:
        raise ValueError("rank deficient rate exposure")
    winners = np.argsort(-direction * fit[2], kind="stable")[:10]
    target = pd.Series(0.0, index=assets.columns)
    target.loc[sample.columns[eligible][winners]] = 0.1
    return target, equal


def window(
    assets: pd.DataFrame, factors: pd.DataFrame, months: pd.PeriodIndex
) -> tuple[pd.DataFrame, dict[str, dict[str, float]]]:
    """Fund both controls and the rule independently, including their final sales."""
    calendar = pd.period_range(months[0] - 1, months[-1], freq="M")
    decisions = [weights(assets, factors, m) for m in months[::3]]
    openings = months[::3] - 1
    rates = factors.loc[months, "RF"]
    market = (rates + factors.loc[months, "Mkt-RF"]).to_frame("market")
    paths = pd.DataFrame(index=months)
    summary = {}
    for name, targets, returns in (
        ("rule", pd.DataFrame([pair[0] for pair in decisions], index=openings), assets.loc[months]),
        (
            "equal",
            pd.DataFrame([pair[1] for pair in decisions], index=openings),
            assets.loc[months],
        ),
        ("market", pd.DataFrame({"market": [1.0]}, index=openings[:1]), market),
    ):
        result = scheduled_period(
            targets, returns, rates, calendar=calendar, rebalances=targets.index, cost=COST
        )
        marks = np.array([1.0, *(s.close for s in result.steps)])
        marks[-1] -= result.sale_fee
        paths[name] = marks[1:] / marks[:-1] - 1
        summary[name] = {
            "gross": result.gross_return,
            "net": result.net_return,
            "cagr": float(marks[-1] ** (12 / len(months)) - 1),
            "turnover": result.turnover,
            "fees": result.fees,
            "max_drawdown": result.max_drawdown,
            "mean_exposure": float(np.mean([s.exposure for s in result.steps])),
        }
    return paths, summary


def compare(paths: pd.DataFrame, limit: float) -> dict[str, Any]:
    """Use common null draws for the two comparisons at this sample length."""
    n = len(paths)
    lag = hac_lag(n)
    rng = np.random.default_rng(518)
    null = np.concatenate([hac_t_rows(rng.standard_normal((2000, n)), lag) for _ in range(BLOCKS)])
    results = {}
    for name in ("market", "equal"):
        active = paths["rule"] - paths[name]
        test = hac_one_sided_t(active.to_numpy(), lag)
        p = (1 + int(np.count_nonzero(null >= test.t))) / (len(null) + 1)
        cagr = (1 + paths[["rule", name]]).prod() ** (12 / n) - 1
        difference = float(cagr["rule"] - cagr[name])
        results[name] = {
            "annual_active": 12 * test.mean,
            "cagr_difference": difference,
            "t": test.t,
            "p": p,
            "passed": p <= limit and test.mean > 0 and difference > 0,
        }
    return {
        "months": n,
        "lag": lag,
        "limit": limit,
        "comparisons": results,
        "passed": all(row["passed"] for row in results.values()),
    }


def evaluate(assets: pd.DataFrame, factors: pd.DataFrame) -> dict[str, Any]:
    """Both historical windows open together. Emit aggregate statistics only."""
    if not assets.index.equals(HISTORY) or not factors.index.equals(HISTORY):
        raise ValueError("incomplete monthly calendar")
    if not np.isfinite(factors.to_numpy()).all():
        raise ValueError("missing market or bill return")
    if len(assets.columns) != 49 or not assets.columns.is_unique:
        raise ValueError("expected 49 distinct industries")
    report: dict[str, Any] = {"protocol": "ADR-518", "settings": 179, "draws": 2000 * BLOCKS}
    pieces = []
    for key, start, end, limit in (
        ("early", "1975-01", "1999-12", 0.01),
        ("late", "2000-01", "2026-10", 0.05),
    ):
        paths, accounts = window(assets, factors, pd.period_range(start, end, freq="M"))
        pieces.append(paths)
        report[key] = {**compare(paths, limit), "accounts": accounts}
    report["pooled"] = compare(pd.concat(pieces), 0.05 / 179)
    report["supported"] = all(report[k]["passed"] for k in ("early", "late", "pooled"))
    return report
