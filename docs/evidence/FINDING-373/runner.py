"""FINDING-373 runner: sign-flip size under quintile-tilt and negatively skewed excess.

Usage (from backend/):
  PYTHONPATH=. uv run python ../docs/evidence/FINDING-373/runner.py <op.zip> <bm.zip> <mom.zip>
The zips are Ken French monthly CSV archives, downloaded into their own directory.
Writes result.json.gz beside this file, exclusively.
"""

import csv
import gzip
import hashlib
import io
import itertools
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

from app.research.cross_sectional.cohort_series_stats import sign_flip_test

HERE = Path(__file__).resolve().parent
NS = (6, 7, 8)
B = 200_000
ALPHA = 0.05
TOL = 1e-12
SEED = 373
NOISE_SIGMA = 0.0121
QUINTILES = ("Lo 20", "Qnt 2", "Qnt 3", "Qnt 4", "Hi 20")
VERDICT_SERIES = ("TOP_OP", "TOP_BM", "TOP_QV")


def _text(raw: bytes) -> list[list[str]]:
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        (name,) = archive.namelist()
        text = archive.read(name).decode("latin-1")
    return [[c.strip() for c in row] for row in csv.reader(text.splitlines())]


def _rows_after(
    lines: list[list[str]], start: int, wanted: tuple[str, ...]
) -> dict[str, dict[str, float]]:
    header: list[str] | None = None
    rows: dict[str, dict[str, float]] = {}
    for cells in lines[start:]:
        if header is None:
            if all(w in cells for w in wanted):
                header = cells
            continue
        if not cells or not cells[0]:
            if rows:
                break
            continue
        if not (len(cells[0]) == 6 and cells[0].isdigit()):
            break
        values = {}
        for w in wanted:
            v = float(cells[header.index(w)])
            if v <= -99.99:
                raise SystemExit(f"missing value marker at {cells[0]} {w}")
            values[w] = v / 100
        rows[cells[0]] = values
    if not rows:
        raise SystemExit(f"no rows parsed for {wanted}")
    return rows


def equal_weight_quintiles(raw: bytes) -> dict[str, dict[str, float]]:
    lines = _text(raw)
    starts = [
        i
        for i, cells in enumerate(lines)
        if cells
        and "equal weight" in " ".join(cells).lower()
        and "monthly" in " ".join(cells).lower()
    ]
    if len(starts) != 1:
        raise SystemExit(
            f"expected one equal-weight monthly section, found {len(starts)}"
        )
    return _rows_after(lines, starts[0], QUINTILES)


def momentum(raw: bytes) -> dict[str, dict[str, float]]:
    return _rows_after(_text(raw), 0, ("Mom",))


def _quarter_groups(months: list[str]) -> dict[tuple[int, int], list[str]]:
    groups: dict[tuple[int, int], list[str]] = {}
    for ym in sorted(months):
        year, month = int(ym[:4]), int(ym[4:])
        groups.setdefault((year, (month - 1) // 3), []).append(ym)
    return {k: v for k, v in groups.items() if len(v) == 3}


def _compound(returns: list[float]) -> float:
    growth = 1.0
    for r in returns:
        growth *= 1 + r
    return growth - 1


def top_minus_universe(
    rows: dict[str, dict[str, float]],
) -> dict[tuple[int, int], float]:
    out = {}
    for key, months in _quarter_groups(list(rows)).items():
        top = _compound([rows[m]["Hi 20"] for m in months])
        universe = _compound([sum(rows[m][q] for q in QUINTILES) / 5 for m in months])
        out[key] = top - universe
    return out


def momentum_quarters(
    rows: dict[str, dict[str, float]],
) -> dict[tuple[int, int], float]:
    return {
        key: _compound([rows[m]["Mom"] for m in months])
        for key, months in _quarter_groups(list(rows)).items()
    }


def p_values(x: np.ndarray) -> np.ndarray:
    """Exact one-sided sign-flip p for each row of x (rows are samples of size n)."""
    n = x.shape[1]
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=n)))
    out = np.empty(x.shape[0])
    for start in range(0, x.shape[0], 20_000):
        chunk = x[start : start + 20_000]
        flipped = chunk @ signs.T / n
        observed = chunk.mean(axis=1, keepdims=True)
        out[start : start + 20_000] = (flipped >= observed - TOL).mean(axis=1)
    return out


def moments(x: np.ndarray) -> dict[str, float]:
    z = (x - x.mean()) / x.std()
    return {
        "skewness": float((z**3).mean()),
        "excess_kurtosis": float((z**4).mean() - 3),
    }


def _source(path: Path) -> tuple[bytes, dict[str, object]]:
    raw = path.read_bytes()
    return raw, {
        "file": path.name,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
    }


def main(op_path: Path, bm_path: Path, mom_path: Path) -> None:
    if (HERE / "result.json.gz").exists():
        raise SystemExit("result.json.gz already exists; this study runs once")
    op_raw, op_src = _source(op_path)
    bm_raw, bm_src = _source(bm_path)
    mom_raw, mom_src = _source(mom_path)
    op = top_minus_universe(equal_weight_quintiles(op_raw))
    bm = top_minus_universe(equal_weight_quintiles(bm_raw))
    umd = momentum_quarters(momentum(mom_raw))
    common = sorted(set(op) & set(bm))
    raw_series = {
        "TOP_OP": np.array([op[k] for k in common]),
        "TOP_BM": np.array([bm[k] for k in common]),
        "TOP_QV": np.array([(op[k] + bm[k]) / 2 for k in common]),
        "UMD": np.array([umd[k] for k in common]),
    }
    if missing := sorted(set(common) - set(umd)):
        raise SystemExit(f"momentum lacks tilt quarters {missing[:3]}")
    rng = np.random.default_rng(SEED)
    for check_name in ("TOP_QV", "UMD"):
        check = raw_series[check_name] - raw_series[check_name].mean()
        for n in NS:
            picks = rng.choice(check, size=(200, n))
            mine = p_values(picks)
            theirs = np.array([sign_flip_test(list(row)).p_value for row in picks])
            if not np.allclose(mine, theirs, atol=1e-12, rtol=0):
                raise SystemExit(
                    f"p-values disagree with sign_flip_test ({check_name}, {n})"
                )
    result: dict[str, object] = {
        "sources": {"op": op_src, "bm": bm_src, "mom": mom_src},
        "quarters_span": {
            "tilts": [list(common[0]), list(common[-1])],
            "umd": [list(common[0]), list(common[-1])],
        },
        "seed": SEED,
        "draws": B,
        "noise_sigma": NOISE_SIGMA,
        "nominal_size": {str(n): float(np.floor(ALPHA * 2**n) / 2**n) for n in NS},
    }
    table: dict[str, dict[str, object]] = {}
    iid_max: dict[str, float] = {}
    for name in (*raw_series, "SYM"):
        if name == "SYM":
            base = rng.standard_normal(len(raw_series["TOP_QV"]))
        else:
            base = raw_series[name] - raw_series[name].mean()
        entry: dict[str, object] = {"quarters": len(base), **moments(base)}
        iid, diluted, blocks, ties = {}, {}, {}, {}
        for n in NS:
            draws = (
                rng.choice(base, size=(B, n))
                if name != "SYM"
                else rng.standard_normal((B, n))
            )
            iid[str(n)] = float((p_values(draws) <= ALPHA).mean())
            if name != "SYM":
                noisy = draws + rng.normal(0.0, NOISE_SIGMA, size=draws.shape)
                diluted[str(n)] = float((p_values(noisy) <= ALPHA).mean())
                tied = np.sort(draws, axis=1)
                ties[str(n)] = float((tied[:, 1:] == tied[:, :-1]).any(axis=1).mean())
            runs = np.lib.stride_tricks.sliding_window_view(base, n)
            blocks[str(n)] = float((p_values(runs) <= ALPHA).mean())
        entry["size_iid"] = iid
        entry["size_iid_diluted"] = diluted
        entry["size_contiguous"] = blocks
        entry["share_draws_with_ties"] = ties
        iid_max[name] = max(iid.values())
        table[name] = entry
    result["series"] = table
    worst = max(iid_max[s] for s in VERDICT_SERIES)
    verdict = (
        "SIZE_OK"
        if worst <= 0.060
        else "SIZE_INFLATED"
        if worst > 0.075
        else "SIZE_MARGINAL"
    )
    result["max_tilt_size_iid"] = worst
    result["max_umd_size_iid"] = iid_max["UMD"]
    result["umd_reporting_duty"] = iid_max["UMD"] > 0.075
    result["verdict"] = verdict
    data = gzip.compress(json.dumps(result, sort_keys=True, indent=1).encode(), mtime=0)
    with (HERE / "result.json.gz").open("xb") as handle:
        handle.write(data)
    print(
        json.dumps(
            {
                "verdict": verdict,
                "max_tilt_size_iid": worst,
                "max_umd_size_iid": iid_max["UMD"],
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
