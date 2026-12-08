"""FINDING-370 runner: random-subset noise floor for a 63-session quintile cohort vs eligible EW.

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-370/runner.py
Writes result.json.gz beside this file. See contract.md for the frozen protocol.
"""

import gzip
import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yfinance as yf

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
START, END = (
    "2015-01-02",
    "2026-12-01",
)  # yfinance end is exclusive -> last close 2026-11-30
CLOSES, MIN_AVAILABLE, DRAWS, SHARE = 64, 300, 2000, 0.2


def universe() -> list[str]:
    cohort = json.loads(
        gzip.decompress((REPO / "docs/evidence/ADR-442/cohort.json.gz").read_bytes())
    )
    return sorted({r["symbol"] for r in cohort["eligible_original_records"]})


def closes(symbols: list[str]) -> pd.DataFrame:
    tickers = [s.replace(".", "-") for s in symbols]
    raw = yf.download(
        tickers, start=START, end=END, auto_adjust=True, progress=False, threads=True
    )
    frame = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw
    return frame.sort_index()


def window_sigmas(px: pd.DataFrame, rng: np.random.Generator) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    end = len(px)
    while end - CLOSES >= 0:
        block = px.iloc[end - CLOSES : end]
        block = block.loc[:, block.notna().all()]
        n = block.shape[1]
        if n >= MIN_AVAILABLE:
            gross = (block.iloc[-1] / block.iloc[0]).to_numpy()
            ew = float(gross.mean())
            k = round(SHARE * n)
            draws = np.array(
                [
                    gross[rng.choice(n, size=k, replace=False)].mean() - ew
                    for _ in range(DRAWS)
                ]
            )
            out.append(
                {
                    "start": str(block.index[0].date()),
                    "end": str(block.index[-1].date()),
                    "available": n,
                    "k": k,
                    "sigma": float(draws.std(ddof=1)),
                }
            )
        end -= CLOSES
    return out


def main() -> None:
    symbols = universe()
    px = closes(symbols)
    rng = np.random.default_rng(370)
    windows = window_sigmas(px, rng)
    sig = np.array([w["sigma"] for w in windows])
    med = float(np.median(sig))
    recent = sorted(windows, key=lambda w: w["end"])[-8:]
    summary = {
        "universe": len(symbols),
        "price_columns": int(px.shape[1]),
        "last_close": str(px.index[-1].date()),
        "windows": len(windows),
        "sigma_median": med,
        "sigma_p10": float(np.percentile(sig, 10)),
        "sigma_p90": float(np.percentile(sig, 90)),
        "critical_excess_one_sided_5pct": 1.645 * med,
        "mde_80pct_power": (1.645 + 0.842) * med,
        "sigma_recent8": [w["sigma"] for w in recent],
        "sigma_recent8_median": float(np.median([w["sigma"] for w in recent])),
    }
    head = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    result = {
        "run_at": datetime.now(UTC).isoformat(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "repo_head": head,
        "summary": summary,
        "windows": windows,
    }
    (HERE / "result.json.gz").write_bytes(
        gzip.compress((json.dumps(result, indent=1) + "\n").encode(), mtime=0)
    )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
