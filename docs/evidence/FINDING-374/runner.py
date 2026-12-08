"""FINDING-374 runner: power of the ADR-448 series at historical large-cap premium sizes.

Usage (from backend/):
  PYTHONPATH=. uv run python ../docs/evidence/FINDING-374/runner.py <me_op.zip> <me_bm.zip>
The zips are Ken French monthly CSV archives, downloaded into their own directory.
Writes result.json.gz beside this file, exclusively.
"""

import csv
import gzip
import hashlib
import io
import itertools
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

from app.research.cross_sectional.cohort_series_stats import sign_flip_test

HERE = Path(__file__).resolve().parent
NS = (6, 7, 8)
B = 200_000
B_GRID = 50_000
NOISE_REPLICATES = 1_000
ALPHA = 0.05
TOL = 1e-12
SEED = 374
NOISE_SIGMA = 0.0133
NOISE_SIGMA_RECENT = 0.0178
GRID = tuple(round(0.001 * i, 3) for i in range(81))
TARGET_POWER = 0.80
SPAN_STARTS = {"POST2000": 2000, "RECENT": 2010}
MIN_QUARTERS = {"POST2000": 80, "RECENT": 60}

Quarter = tuple[int, int]


def _text(raw: bytes) -> list[list[str]]:
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        if len(names) != 1:
            raise SystemExit(f"expected one member in zip, found {len(names)}")
        text = archive.read(names[0]).decode("latin-1")
    return [[c.strip() for c in row] for row in csv.reader(text.splitlines())]


def big_row(raw: bytes) -> tuple[dict[str, list[float]], str]:
    """Monthly EW returns of the 5 largest-size cells (YYYYMM, low to high) and vintage."""
    lines = _text(raw)
    vintage = next(
        (" ".join(c) for c in lines[:10] if "crsp" in " ".join(c).lower()), ""
    )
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
    header: list[str] | None = None
    rows: dict[str, list[float]] = {}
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
        try:
            rows[cells[0]] = [float(v) / 100 for v in cells[21:26]]
        except ValueError as exc:
            raise SystemExit(f"unparseable value at {cells[0]}: {exc}") from exc
    if not rows:
        raise SystemExit("no rows parsed")
    return rows, vintage


def quarter_groups(months: list[str]) -> dict[Quarter, list[str]]:
    groups: dict[Quarter, list[str]] = {}
    for ym in sorted(months):
        year, month = int(ym[:4]), int(ym[4:])
        groups.setdefault((year, (month - 1) // 3 + 1), []).append(ym)
    return {k: v for k, v in groups.items() if len(v) == 3}


def _compound(returns: list[float]) -> float:
    growth = 1.0
    for r in returns:
        growth *= 1 + r
    return growth - 1


def high_minus_row(
    rows: dict[str, list[float]], groups: dict[Quarter, list[str]], keys: list[Quarter]
) -> dict[Quarter, float]:
    out = {}
    for key in keys:
        months = groups[key]
        if any(v <= -0.9999 for m in months for v in rows[m]):
            raise SystemExit(f"missing value marker in quarter {key}")
        top = _compound([rows[m][4] for m in months])
        universe = _compound([sum(rows[m]) / 5 for m in months])
        out[key] = top - universe
    return out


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


def power(
    base: np.ndarray, n: int, draws: int, noise: float, rng: np.random.Generator
) -> float:
    sample = rng.choice(base, size=(draws, n))
    if noise:
        sample = sample + rng.normal(0.0, noise, size=sample.shape)
    return float((p_values(sample) <= ALPHA).mean())


def mde(base: np.ndarray, noise: float, rng: np.random.Generator) -> float | str:
    """Smallest grid shift reaching 80% power; common random numbers across the grid."""
    centred = base - base.mean()
    sample = rng.choice(centred, size=(B_GRID, 8)) + rng.normal(
        0.0, noise, size=(B_GRID, 8)
    )
    for delta in GRID:
        if float((p_values(sample + delta) <= ALPHA).mean()) >= TARGET_POWER:
            return delta
    return "> 0.080"


def contiguous(base: np.ndarray, n: int, rng: np.random.Generator) -> dict[str, object]:
    runs = np.lib.stride_tricks.sliding_window_view(base, n)
    clean = float((p_values(runs) <= ALPHA).mean())
    noisy_draws = np.repeat(runs, NOISE_REPLICATES, axis=0) + rng.normal(
        0.0, NOISE_SIGMA, size=(len(runs) * NOISE_REPLICATES, n)
    )
    noisy = float((p_values(noisy_draws) <= ALPHA).mean())
    return {
        "windows": len(runs),
        "non_overlapping_windows": len(base) // n,
        "pass_share_clean": clean,
        "pass_share_noisy": noisy,
    }


def moments(x: np.ndarray) -> dict[str, float]:
    sd = float(x.std())
    z = (x - x.mean()) / sd
    return {
        "mean": float(x.mean()),
        "sd": sd,
        "skewness": float((z**3).mean()),
        "t_mean": float(x.mean() / (sd / np.sqrt(len(x)))),
        "sigma_cohort": float(np.sqrt(sd**2 + NOISE_SIGMA**2)),
    }


def classify(p: float) -> str:
    if p >= 0.80:
        return "POWER_ADEQUATE"
    if p >= 0.50:
        return "POWER_LOW"
    return "POWER_INADEQUATE"


def _label(q: Quarter) -> str:
    return f"{q[0]}Q{q[1]}"


def _source(path: Path) -> tuple[bytes, dict[str, object]]:
    raw = path.read_bytes()
    return raw, {
        "file": path.name,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
    }


def _cross_check(series: np.ndarray, rng: np.random.Generator) -> None:
    for n in NS:
        for noise in (NOISE_SIGMA, 0.0):
            picks = rng.choice(series, size=(200, n)) + rng.normal(
                0.0, noise, size=(200, n)
            )
            mine = p_values(picks)
            theirs = np.array([sign_flip_test(list(row)).p_value for row in picks])
            if not np.allclose(mine, theirs, atol=1e-12, rtol=0):
                raise SystemExit(
                    f"p-values disagree with sign_flip_test (n={n}, noise={noise})"
                )


def _git_head() -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(HERE), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main(op_path: Path, bm_path: Path, out: Path = HERE / "result.json.gz") -> None:
    if out.exists():
        raise SystemExit("result.json.gz already exists; this study runs once")
    op_raw, op_src = _source(op_path)
    bm_raw, bm_src = _source(bm_path)
    op_rows, op_src["vintage"] = big_row(op_raw)
    bm_rows, bm_src["vintage"] = big_row(bm_raw)
    op_groups, bm_groups = quarter_groups(list(op_rows)), quarter_groups(list(bm_rows))
    common = sorted(set(op_groups) & set(bm_groups))
    op = high_minus_row(op_rows, op_groups, common)
    bm = high_minus_row(bm_rows, bm_groups, common)
    spans = {name: [k for k in common if k[0] >= y] for name, y in SPAN_STARTS.items()}
    for name, keys in spans.items():
        if len(keys) < MIN_QUARTERS[name]:
            raise SystemExit(f"only {len(keys)} {name} quarters")
    spans["FULL"] = common
    rng = np.random.default_rng(SEED)
    _cross_check(np.array([(op[k] + bm[k]) / 2 for k in spans["POST2000"]]), rng)
    table: dict[str, dict[str, object]] = {}
    for span, keys in spans.items():
        series = {
            "BIG_OP": np.array([op[k] for k in keys]),
            "BIG_BM": np.array([bm[k] for k in keys]),
            "BIG_QV": np.array([(op[k] + bm[k]) / 2 for k in keys]),
        }
        for name, base in series.items():
            entry: dict[str, object] = {
                "quarters": len(base),
                "first": _label(keys[0]),
                "last": _label(keys[-1]),
                **moments(base),
            }
            entry["power_noisy"] = {
                str(n): power(base, n, B, NOISE_SIGMA, rng) for n in NS
            }
            entry["power_clean"] = {str(n): power(base, n, B, 0.0, rng) for n in NS}
            entry["contiguous"] = {str(n): contiguous(base, n, rng) for n in NS}
            entry["mde_n8_noisy"] = mde(base, NOISE_SIGMA, rng)
            entry["mde_n8_clean"] = mde(base, 0.0, rng)
            if name == "BIG_QV" and span in SPAN_STARTS:
                entry["power_n8_noise_recent_regime"] = power(
                    base, 8, B, NOISE_SIGMA_RECENT, rng
                )
                entry["mde_n8_noise_recent_regime"] = mde(base, NOISE_SIGMA_RECENT, rng)
            table[f"{span}/{name}"] = entry
    primary = table["POST2000/BIG_QV"]
    recent = table["RECENT/BIG_QV"]
    p = float(primary["power_noisy"]["8"])  # type: ignore[index]
    p_recent = float(recent["power_noisy"]["8"])  # type: ignore[index]
    verdict = classify(p)
    result: dict[str, object] = {
        "sources": {"me_op": op_src, "me_bm": bm_src},
        "repo_head": _git_head(),
        "numpy": np.__version__,
        "seed": SEED,
        "draws": B,
        "draws_grid": B_GRID,
        "noise_replicates": NOISE_REPLICATES,
        "noise_sigma": NOISE_SIGMA,
        "noise_sigma_recent_regime": NOISE_SIGMA_RECENT,
        "series": table,
        "primary_power": p,
        "primary_power_clean": primary["power_clean"]["8"],  # type: ignore[index]
        "primary_mde": primary["mde_n8_noisy"],
        "recent_power": p_recent,
        "reporting_duty": verdict != "POWER_ADEQUATE" or p_recent < TARGET_POWER,
        "verdict": verdict,
    }
    data = gzip.compress(json.dumps(result, sort_keys=True, indent=1).encode(), mtime=0)
    with out.open("xb") as handle:
        handle.write(data)
    print(
        json.dumps(
            {
                k: result[k]
                for k in (
                    "verdict",
                    "primary_power",
                    "primary_power_clean",
                    "primary_mde",
                    "recent_power",
                    "reporting_duty",
                )
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
