"""FINDING-379 runner: null pass rate of the N=1 cross-sectional gate reading by construction.

Synthetic data only. Run once from backend/: PYTHONPATH=. uv run python
../docs/evidence/FINDING-379/runner.py <out.json>
"""

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import TypedDict

import numpy as np
import pandas as pd
import scipy
from scipy.stats import beta as beta_dist

from app.research.backtesting.metrics import sharpe_ratio
from app.research.cross_sectional.engine import (
    asset_returns,
    portfolio_returns,
    split_panel_holdout,
)
from app.research.cross_sectional.long_only import long_only_portfolio_returns


class Cell(TypedDict):
    n_names: int
    market_sharpe: float
    signal: str


SEED = 20261209
BARS = 2520
QUANTILE = 0.2
COST_RATE = 0.001
MARKET_VOL = 0.16
IDIO_VOL = 0.25
BETA_MEAN = 1.0
BETA_SD = 0.3
BETA_CLIP = (0.3, 2.0)
REBALANCE = 63
PRIMARY: Cell = {"n_names": 100, "market_sharpe": 0.4, "signal": "static"}
PRIMARY_REPS = 1000
SECONDARY_REPS = 400
CELLS: list[Cell] = [
    {"n_names": n, "market_sharpe": s, "signal": g}
    for n in (100, 400)
    for s in (0.0, 0.4, 0.8)
    for g in ("static", "quarterly")
]
SIZE_OK_MAX = 0.05
OVERSIZED_MAX = 0.20


def _panel(
    rng: np.random.Generator, n_names: int, market_sharpe: float
) -> pd.DataFrame:
    daily_vol = MARKET_VOL / np.sqrt(252)
    market = rng.normal(market_sharpe * MARKET_VOL / 252, daily_vol, BARS)
    betas = np.clip(rng.normal(BETA_MEAN, BETA_SD, n_names), *BETA_CLIP)
    idio = rng.normal(0.0, IDIO_VOL / np.sqrt(252), (BARS, n_names))
    returns = market[:, None] * betas[None, :] + idio
    prices = 100.0 * np.cumprod(1.0 + returns, axis=0)
    index = pd.date_range("2010-01-04", periods=BARS, freq="B", tz="UTC")
    return pd.DataFrame(
        prices, index=index, columns=[f"S{i:03d}" for i in range(n_names)]
    )


def _signal(rng: np.random.Generator, prices: pd.DataFrame, kind: str) -> pd.DataFrame:
    n_dates, n_names = prices.shape
    if kind == "static":
        draws = np.tile(rng.normal(size=n_names), (n_dates, 1))
    else:
        blocks = -(-n_dates // REBALANCE)
        draws = np.repeat(rng.normal(size=(blocks, n_names)), REBALANCE, axis=0)[
            :n_dates
        ]
    return pd.DataFrame(draws, index=prices.index, columns=prices.columns)


def _components(
    returns: pd.Series, in_sample: pd.Index, holdout: pd.Index, ew_holdout_sharpe: float
) -> dict[str, float | bool]:
    sr_in = sharpe_ratio(returns.loc[in_sample])
    sr_ho = sharpe_ratio(returns.loc[holdout])
    dsr_ok = sr_in > 0.0  # N == 1: deflated_sharpe margin == observed, dsr_min 0
    holdout_ok = sr_ho > 0.0
    bh_ok = sr_ho > ew_holdout_sharpe
    return {
        "sr_in": sr_in,
        "sr_ho": sr_ho,
        "excess": sr_ho - ew_holdout_sharpe,
        "dsr_ok": dsr_ok,
        "holdout_ok": holdout_ok,
        "bh_ok": bh_ok,
        "pass": dsr_ok and holdout_ok and bh_ok,
    }


def _cp(count: int, n: int) -> list[float]:
    lo = 0.0 if count == 0 else float(beta_dist.ppf(0.025, count, n - count + 1))
    hi = 1.0 if count == n else float(beta_dist.ppf(0.975, count + 1, n - count))
    return [lo, hi]


def _run_cell(rng: np.random.Generator, cell: Cell, reps: int) -> dict[str, object]:
    rows: dict[str, list[dict[str, float | bool]]] = {"long_only": [], "long_short": []}
    for _ in range(reps):
        prices = _panel(rng, cell["n_names"], cell["market_sharpe"])
        signal = _signal(rng, prices, cell["signal"])
        in_sample, holdout = split_panel_holdout(prices)
        ew_ho = sharpe_ratio(asset_returns(prices).mean(axis=1).loc[holdout.index])
        lo = long_only_portfolio_returns(
            signal, prices, quantile=QUANTILE, cost_rate=COST_RATE
        )
        ls = portfolio_returns(signal, prices, quantile=QUANTILE, cost_rate=COST_RATE)
        rows["long_only"].append(_components(lo, in_sample.index, holdout.index, ew_ho))
        rows["long_short"].append(
            _components(ls, in_sample.index, holdout.index, ew_ho)
        )
    out: dict[str, object] = {"cell": cell, "replicates": reps}
    for name, items in rows.items():
        summary: dict[str, object] = {}
        for key in ("dsr_ok", "holdout_ok", "bh_ok", "pass"):
            count = int(sum(bool(item[key]) for item in items))
            summary[key] = {
                "count": count,
                "rate": count / reps,
                "cp95": _cp(count, reps),
            }
        for key in ("sr_in", "sr_ho"):
            values = np.array([float(item[key]) for item in items])
            summary[f"{key}_mean"] = float(values.mean())
        excess = np.array([float(item["excess"]) for item in items])
        summary["excess_sr_mean"] = float(excess.mean())
        summary["excess_sr_se"] = float(excess.std(ddof=1) / np.sqrt(reps))
        rest = [item for item in items if item["dsr_ok"] and item["holdout_ok"]]
        rest_bh = int(sum(bool(item["bh_ok"]) for item in rest))
        summary["bh_given_dsr_and_holdout"] = {
            "count": rest_bh,
            "n": len(rest),
            "rate": rest_bh / len(rest) if rest else None,
            "cp95": _cp(rest_bh, len(rest)) if rest else None,
        }
        out[name] = summary
    lo_rate = float(out["long_only"]["pass"]["rate"])  # type: ignore[index]
    out["long_only_class"] = _classify(lo_rate)
    return out


def _classify(rate: float) -> str:
    if rate <= SIZE_OK_MAX:
        return "SIZE_OK"
    if rate <= OVERSIZED_MAX:
        return "OVERSIZED"
    return "NOT_A_TEST"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    out_path = Path(sys.argv[1])
    if out_path.exists():
        sys.exit(f"refusing: {out_path} already exists (run exactly once)")
    here = Path(__file__).resolve().parent
    lineage = {
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
            cwd=here,
        ).stdout.strip(),
        "contract_sha256": _sha256(here / "contract.md"),
        "runner_sha256": _sha256(here / "runner.py"),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
    }
    rng = np.random.default_rng(SEED)
    started = time.time()
    results = []
    for cell in CELLS:
        reps = PRIMARY_REPS if cell == PRIMARY else SECONDARY_REPS
        results.append(_run_cell(rng, cell, reps))
        print(
            json.dumps({"done": cell, "elapsed_s": round(time.time() - started, 1)}),
            flush=True,
        )
    primary = next(r for r in results if r["cell"] == PRIMARY)
    rate = float(primary["long_only"]["pass"]["rate"])  # type: ignore[index]
    primary_class = _classify(rate)
    disagreeing = [
        r["cell"]
        for r in results
        if r["cell"]["market_sharpe"] > 0 and r["long_only_class"] != primary_class  # type: ignore[index]
    ]
    payload = {
        "finding": "FINDING-379",
        "lineage": lineage,
        "cells_with_positive_drift_in_other_class": disagreeing,
        "seed": SEED,
        "primary_cell": PRIMARY,
        "primary_long_only_pass_rate": rate,
        "verdict": primary_class,
        "cells": results,
        "elapsed_s": round(time.time() - started, 1),
    }
    with out_path.open("x") as handle:
        json.dump(payload, handle, indent=2)
    print(json.dumps({"verdict": payload["verdict"], "rate": rate}))


if __name__ == "__main__":
    main()
