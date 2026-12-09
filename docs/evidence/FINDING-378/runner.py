"""FINDING-378 runner: the cross-sectional gate's beat-buy-and-hold condition, as implemented.

Usage (from backend/):
  uv run python ../docs/evidence/FINDING-378/runner.py <me_op.zip> <me_bm.zip>
The zips are Ken French monthly CSV archives, downloaded into their own directory.
Writes result.json beside this file, exclusively.
"""

import csv
import hashlib
import io
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HOLDOUT_MONTHS = 71
SPANS = {"FULL": 196307, "POST2000": 200001, "RECENT": 201001}
WEIGHTINGS = {"EW": ("equal weight", "monthly"), "VW": ("value weight", "monthly")}
FIRMS = ("number of firms",)
SIZES = ("average market cap",)
PRIMARY = ("OP", "EW", "POST2000")
NOT_BINDING = 0.80
BINDING_HARD = 0.50


def _lines(raw: bytes) -> list[list[str]]:
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        if len(names) != 1:
            raise SystemExit(f"expected one member in zip, found {len(names)}")
        text = archive.read(names[0]).decode("latin-1")
    return [[c.strip() for c in row] for row in csv.reader(text.splitlines())]


def big_row(
    lines: list[list[str]], keywords: tuple[str, ...]
) -> dict[int, list[float]]:
    """Monthly values of the 5 largest-size cells (low to high sort variable).

    Returns are converted from percent; counts and sizes are returned as published.
    """
    starts = [
        i
        for i, cells in enumerate(lines)
        if cells and all(k in " ".join(cells).lower() for k in keywords)
    ]
    if len(starts) != 1:
        raise SystemExit(f"expected one {keywords} section, found {len(starts)}")
    scale = 100.0 if "weight" in keywords[0] else 1.0
    header: list[str] | None = None
    rows: dict[int, list[float]] = {}
    for cells in lines[starts[0] + 1 :]:
        if header is None:
            if cells and not cells[0] and len(cells) > 1:
                header = cells[1:]
                if len(header) != 25:
                    raise SystemExit(f"expected 25 value columns, found {len(header)}")
                if not (header[20].startswith("BIG") and header[24].startswith("BIG")):
                    raise SystemExit(
                        f"BIG-row check failed: {header[20]}, {header[24]}"
                    )
            continue
        if not cells or not cells[0]:
            if rows:
                break
            continue
        if not (len(cells[0]) == 6 and cells[0].isdigit()):
            break
        if len(cells) != 26:
            raise SystemExit(f"row {cells[0]} has {len(cells)} cells, expected 26")
        if int(cells[0]) < min(SPANS.values()):
            continue
        values = [float(v) / scale for v in cells[21:26]]
        if any(v <= -0.9999 for v in values) or (scale == 1.0 and min(values) < 0):
            raise SystemExit(f"missing value marker at {cells[0]}")
        rows[int(cells[0])] = values
    if not rows:
        raise SystemExit("no rows parsed")
    return rows


def sharpe(x: np.ndarray) -> float:
    """Annualized, rf = 0, like the engine's metrics.sharpe_ratio."""
    return float(x.mean() / x.std(ddof=1) * math.sqrt(12))


def memmel_se(ls: np.ndarray, bh: np.ndarray, months: int) -> tuple[float, float]:
    """Monthly SR(ls) - SR(bh) and its Jobson-Korkie/Memmel SE over `months` months."""
    s1 = ls.mean() / ls.std(ddof=1)
    s2 = bh.mean() / bh.std(ddof=1)
    rho = float(np.corrcoef(ls, bh)[0, 1])
    var = (2 - 2 * rho + 0.5 * (s1**2 + s2**2 - 2 * s1 * s2 * rho**2)) / months
    return float(s1 - s2), math.sqrt(var)


def memmel_pass_probability(ls: np.ndarray, bh: np.ndarray, months: int) -> float:
    """Plug-in P(SR_hat(ls) > SR_hat(bh)) over `months` months (span SR, rho taken as true)."""
    diff, se = memmel_se(ls, bh, months)
    return 0.5 * (1 + math.erf(diff / se / math.sqrt(2)))


def positive_probability(ls: np.ndarray, months: int) -> float:
    """P(SR_hat(ls) > 0) over `months` months, Lo (2002) iid variance."""
    s = ls.mean() / ls.std(ddof=1)
    se = math.sqrt((1 + 0.5 * s**2) / months)
    return 0.5 * (1 + math.erf(s / se / math.sqrt(2)))


def window_fractions(
    ls: np.ndarray, bh: np.ndarray, months: int
) -> tuple[float, float]:
    """Descriptive: share of overlapping windows with SR(ls) > SR(bh), and jointly > 0."""
    beat = joint = 0
    n = len(ls) - months + 1
    for i in range(n):
        a, b = sharpe(ls[i : i + months]), sharpe(bh[i : i + months])
        beat += a > b
        joint += a > b and a > 0
    return beat / n, joint / n


def classify(p: float) -> str:
    if p >= NOT_BINDING:
        return "NOT_BINDING"
    if p >= BINDING_HARD:
        return "BINDING"
    return "BINDING_HARD"


def cell(
    rows: dict[int, list[float]], weights: dict[int, list[float]], start: int
) -> dict[str, object]:
    months = sorted(m for m in rows if m >= start)
    missing = [m for m in months if m not in weights]
    if missing:
        raise SystemExit(f"no firm weights for {missing[:3]}")
    big = np.array([rows[m] for m in months])
    w = np.array([weights[m] for m in months])
    ls = big[:, 4] - big[:, 0]
    bh = (big * w).sum(axis=1) / w.sum(axis=1)
    bh_cell_mean = big.mean(axis=1)
    lo = big[:, 4]
    p_beat = memmel_pass_probability(ls, bh, HOLDOUT_MONTHS)
    diff, se = memmel_se(ls, bh, HOLDOUT_MONTHS)
    beat_fraction, joint_fraction = window_fractions(ls, bh, HOLDOUT_MONTHS)
    return {
        "first": months[0],
        "last": months[-1],
        "n_months": len(months),
        "sharpe_long_short": sharpe(ls),
        "sharpe_buy_and_hold": sharpe(bh),
        "sharpe_buy_and_hold_cell_mean": sharpe(bh_cell_mean),
        "p_beats_buy_and_hold_cell_mean": memmel_pass_probability(
            ls, bh_cell_mean, HOLDOUT_MONTHS
        ),
        "monthly_sr_diff": diff,
        "monthly_sr_diff_se": se,
        "mean_firm_share_lo_hi": [
            float((w[:, 0] / w.sum(axis=1)).mean()),
            float((w[:, 4] / w.sum(axis=1)).mean()),
        ],
        "sharpe_long_only_top": sharpe(lo),
        "sharpe_top_minus_universe": sharpe(lo - bh),
        "ann_return_long_short": float(ls.mean() * 12),
        "corr_long_short_buy_and_hold": float(np.corrcoef(ls, bh)[0, 1]),
        "p_holdout_positive": positive_probability(ls, HOLDOUT_MONTHS),
        "p_beats_buy_and_hold": p_beat,
        "window_pass_fraction": beat_fraction,
        "window_joint_pass_fraction": joint_fraction,
        "class": classify(p_beat),
    }


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    out = HERE / "result.json"
    sources: dict[str, dict[str, str]] = {}
    cells: dict[str, dict[str, dict[str, object]]] = {}
    for sort, arg in zip(("OP", "BM"), sys.argv[1:], strict=True):
        raw = Path(arg).read_bytes()
        lines = _lines(raw)
        vintage = next(
            (" ".join(c) for c in lines[:10] if "crsp" in " ".join(c).lower()), ""
        )
        sources[sort] = {
            "file": Path(arg).name,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "vintage": vintage,
        }
        counts = big_row(lines, FIRMS)
        sizes = big_row(lines, SIZES)
        firm_weights = {
            "EW": counts,
            "VW": {
                m: [c * z for c, z in zip(counts[m], sizes[m], strict=True)]
                for m in counts
                if m in sizes
            },
        }
        for wname, wkey in WEIGHTINGS.items():
            rows = big_row(lines, wkey)
            cells[f"{sort}/{wname}"] = {
                s: cell(rows, firm_weights[wname], v) for s, v in SPANS.items()
            }
    sort, weight, span = PRIMARY
    primary = cells[f"{sort}/{weight}"][span]
    result = {
        "finding": "FINDING-378",
        "holdout_months": HOLDOUT_MONTHS,
        "holdout_months_source": "FINDING-377 (5.9 y holdout, post-ADR-063)",
        "sources": sources,
        "primary": {"key": "/".join(PRIMARY), **primary},
        "cells": cells,
    }
    with out.open("x") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps(result["primary"], indent=2))


if __name__ == "__main__":
    main()
