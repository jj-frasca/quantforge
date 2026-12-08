"""FINDING-372 runner: size of ADR-448's exact sign-flip test under skewed quarterly excess.

Usage (from backend/): PYTHONPATH=. uv run python ../docs/evidence/FINDING-372/runner.py <zip>
The zip is the Ken French 5-factor (2x3) monthly CSV archive, downloaded into its own directory.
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
SEED = 372


def monthly(raw: bytes) -> dict[str, dict[str, float]]:
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        (name,) = archive.namelist()
        text = archive.read(name).decode("latin-1")
    rows: dict[str, dict[str, float]] = {}
    header: list[str] | None = None
    for row in csv.reader(text.splitlines()):
        cells = [c.strip() for c in row]
        if header is None:
            if len(cells) > 1 and cells[1] == "Mkt-RF":
                header = cells
            continue
        if not cells or not cells[0]:
            if rows:
                break
            continue
        if not (len(cells[0]) == 6 and cells[0].isdigit()):
            break
        rows[cells[0]] = {
            k: float(v) / 100 for k, v in zip(header[1:], cells[1:], strict=True)
        }
    return rows


def quarterly(rows: dict[str, dict[str, float]]) -> dict[str, list[float]]:
    quarters: dict[tuple[int, int], list[dict[str, float]]] = {}
    for ym, values in rows.items():
        year, month = int(ym[:4]), int(ym[4:])
        quarters.setdefault((year, (month - 1) // 3), []).append(values)
    out: dict[str, list[float]] = {"HML": [], "RMW": [], "QV": []}
    for key in sorted(quarters):
        months = quarters[key]
        if len(months) != 3:
            continue
        for name in out:
            growth = 1.0
            for m in months:
                r = (m["HML"] + m["RMW"]) / 2 if name == "QV" else m[name]
                growth *= 1 + r
            out[name].append(growth - 1)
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


def moments(x: np.ndarray) -> dict[str, float]:
    z = (x - x.mean()) / x.std()
    return {
        "skewness": float((z**3).mean()),
        "excess_kurtosis": float((z**4).mean() - 3),
    }


def main(zip_path: Path) -> None:
    raw = zip_path.read_bytes()
    series = {k: np.array(v) for k, v in quarterly(monthly(raw)).items()}
    rng = np.random.default_rng(SEED)
    check = series["QV"] - series["QV"].mean()
    picks = rng.choice(check, size=(200, 8))
    mine = p_values(picks)
    theirs = np.array([sign_flip_test(list(row)).p_value for row in picks])
    if not np.allclose(mine, theirs, atol=1e-12, rtol=0):
        raise SystemExit(
            "vectorized p-values disagree with cohort_series_stats.sign_flip_test"
        )
    result: dict[str, object] = {
        "source": {
            "file": zip_path.name,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
        },
        "seed": SEED,
        "draws": B,
        "nominal_size": {str(n): float(np.floor(ALPHA * 2**n) / 2**n) for n in NS},
        "series": {},
    }
    table: dict[str, dict[str, object]] = {}
    iid_max: dict[str, float] = {}
    for name in ("HML", "RMW", "QV", "SYM"):
        if name == "SYM":
            base = rng.standard_normal(len(series["QV"]))
        else:
            base = series[name] - series[name].mean()
        entry: dict[str, object] = {"quarters": len(base), **moments(base)}
        iid, blocks = {}, {}
        for n in NS:
            draws = (
                rng.choice(base, size=(B, n))
                if name != "SYM"
                else rng.standard_normal((B, n))
            )
            iid[str(n)] = float((p_values(draws) <= ALPHA).mean())
            runs = np.lib.stride_tricks.sliding_window_view(base, n)
            blocks[str(n)] = float((p_values(runs) <= ALPHA).mean())
        entry["size_iid"] = iid
        iid_max[name] = max(iid.values())
        entry["size_contiguous"] = blocks
        table[name] = entry
    result["series"] = table
    worst = max(iid_max[s] for s in ("HML", "RMW", "QV"))
    verdict = (
        "SIZE_OK"
        if worst <= 0.060
        else "SIZE_INFLATED"
        if worst > 0.075
        else "SIZE_MARGINAL"
    )
    result["max_factor_size_iid"] = worst
    result["verdict"] = verdict
    data = gzip.compress(json.dumps(result, sort_keys=True, indent=1).encode(), mtime=0)
    with (HERE / "result.json.gz").open("xb") as handle:
        handle.write(data)
    print(json.dumps({"verdict": verdict, "max_factor_size_iid": worst}, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
