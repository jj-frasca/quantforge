"""FINDING-356 runner: real-incidence of historical price basis on combined_score.

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-356/runner.py
Writes result.json beside this file. See contract.md for the frozen protocol.
"""

import gzip
import hashlib
import json
import math
import statistics
import subprocess
import sys
import time
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import yfinance as yf

from app.data.sources.edgar import SecEdgarFundamentalsSource
from app.research.fundamentals.record import compute_fundamental_record
from app.research.valuation.price_join import attach_fiscal_year_prices

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SAMPLE_N = 150
USER_AGENT = "QuantForge-research-bot"
POOL_REV = "0c8510e33"
ROSTER = "docs/evidence/ADR-418/cohort.json.gz"
ARMS = ("A", "B", "C")


def pinned_inputs() -> tuple[bytes, bytes]:
    pool = subprocess.run(
        ["git", "-C", str(REPO), "show", f"{POOL_REV}:data/fundamentals_pool.json"],
        check=True,
        capture_output=True,
    ).stdout
    return pool, (REPO / ROSTER).read_bytes()


def sample_symbols(
    pool_bytes: bytes, roster_bytes: bytes, ticker_to_cik: dict[str, int]
) -> list[str]:
    pool = json.loads(pool_bytes)
    roster = {
        s.replace(".", "-")
        for s in json.loads(gzip.decompress(roster_bytes))["full_roster"]
    }
    roster_ciks = {ticker_to_cik[s] for s in roster if s in ticker_to_cik}
    roster_ciks |= {r["cik"] for r in pool if r["symbol"] in roster}
    eligible = sorted(
        {
            r["symbol"]
            for r in pool
            if r.get("combined_score") is not None
            and "-" not in r["symbol"]
            and r["symbol"] not in roster
            and r["cik"] not in roster_ciks
        },
        key=lambda s: hashlib.sha256(s.encode()).hexdigest(),
    )
    return eligible[:SAMPLE_N]


def arm_series(symbol: str, since: date) -> dict[str, Any]:
    frame = yf.Ticker(symbol).history(
        start=since.isoformat(),
        end=datetime.now(UTC).date().isoformat(),
        auto_adjust=False,
        actions=True,
    )
    if frame.empty:
        raise ValueError("no price rows")
    frame = frame.sort_index()
    dates = [ts.tz_convert("UTC").date() for ts in frame.index]
    close = [float(x) for x in frame["Close"]]
    adj = [float(x) for x in frame["Adj Close"]]
    splits = [float(x) for x in frame["Stock Splits"]]
    if not all(math.isfinite(v) and v > 0 for v in close + adj):
        raise ValueError("non-finite or non-positive close")
    if not all(math.isfinite(v) and v >= 0 for v in splits):
        raise ValueError("non-finite or negative split ratio")
    # nominal(t) = Close(t) * product of split ratios on dates strictly after t
    nominal = [0.0] * len(close)
    later = 1.0
    for i in range(len(close) - 1, -1, -1):
        nominal[i] = close[i] * later
        if splits[i] > 0:
            later *= splits[i]
    return {
        "A": list(zip(dates, adj, strict=True)),
        "B": list(zip(dates, close, strict=True)),
        "C": list(zip(dates, nominal, strict=True)),
        "n_splits": sum(1 for s in splits if s > 0),
        "n_dividends": int((frame["Dividends"] > 0).sum()),
    }


def score_symbol(edgar: SecEdgarFundamentalsSource, symbol: str) -> dict[str, Any]:
    history = edgar.fetch_history(symbol)
    since = min(
        (y.period_end for y in history.years if y.period_end is not None), default=None
    )
    if since is None:
        raise ValueError("no period_end")
    series = arm_series(symbol, since)
    out: dict[str, Any] = {
        "symbol": symbol,
        "n_splits": series["n_splits"],
        "n_dividends": series["n_dividends"],
    }
    quality = set()
    current = [series[arm][-1][1] for arm in ARMS]
    out["current_prices"] = current
    out["current_price_mismatch"] = max(current) - min(current) > 1e-9 * max(current)
    for arm in ARMS:
        closes = series[arm]
        rec = compute_fundamental_record(
            attach_fiscal_year_prices(history, closes), closes[-1][1]
        )
        quality.add(rec.quality_score)
        out[arm] = {"value": rec.value_score, "combined": rec.combined_score}
    out["quality"] = quality.pop() if len(quality) == 1 else "MISMATCH"
    return out


def spearman(x: list[float], y: list[float]) -> float | None:
    def ranks(v: list[float]) -> list[float]:
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r

    rx, ry = ranks(x), ranks(y)
    mx, my = statistics.fmean(rx), statistics.fmean(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return cov / den if den > 0 else None


def top_quintile(rows: list[dict[str, Any]], arm: str) -> set[str]:
    ordered = sorted(rows, key=lambda r: (-r[arm]["combined"], r["symbol"]))
    return {r["symbol"] for r in ordered[: len(rows) // 5]}


def pct(values: list[float], q: float) -> float:
    s = sorted(values)
    return s[min(len(s) - 1, int(q * len(s)))]


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    full = [r for r in rows if all(r[a]["combined"] is not None for a in ARMS)]
    summary: dict[str, Any] = {
        "n_scored_all_arms": len(full),
        "current_price_mismatches": sum(1 for r in rows if r["current_price_mismatch"]),
        "quality_mismatches": sum(1 for r in rows if r["quality"] == "MISMATCH"),
    }
    if len(full) < 5:
        summary["error"] = "fewer than 5 symbols scored in all arms"
        return summary
    top_a = top_quintile(full, "A")
    for arm in ("B", "C"):
        deltas = [r[arm]["value"] - r["A"]["value"] for r in full]
        absd = [abs(d) for d in deltas]
        summary[arm] = {
            "frac_value_changed": sum(1 for d in absd if d > 1e-12) / len(full),
            "median_abs_dvalue": statistics.median(absd),
            "p90_abs_dvalue": pct(absd, 0.9),
            "spearman_combined_vs_A": spearman(
                [r["A"]["combined"] for r in full], [r[arm]["combined"] for r in full]
            ),
            "top_quintile_overlap_with_A": len(top_a & top_quintile(full, arm))
            / len(top_a),
        }
    div = [r["B"]["value"] - r["A"]["value"] for r in full if r["n_dividends"] > 0]
    spl = [r["C"]["value"] - r["A"]["value"] for r in full if r["n_splits"] > 0]
    summary["B"]["n_with_dividends"] = len(div)
    summary["B"]["mean_dvalue_with_dividends"] = statistics.fmean(div) if div else None
    summary["C"]["n_with_splits"] = len(spl)
    summary["C"]["mean_dvalue_with_splits"] = statistics.fmean(spl) if spl else None
    return summary


def main() -> None:
    pool_bytes, roster_bytes = pinned_inputs()
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    ticker_to_cik = dict(edgar._ticker_to_cik or {})
    symbols = sample_symbols(pool_bytes, roster_bytes, ticker_to_cik)
    rows: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    for i, symbol in enumerate(symbols):
        try:
            rows.append(score_symbol(edgar, symbol))
        except Exception as exc:  # every failure is recorded, never retried
            failures.append(
                {"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
        time.sleep(0.2)
        print(f"{i + 1}/{len(symbols)} {symbol}", file=sys.stderr)
    result: dict[str, Any] = {
        "run_at": datetime.now(UTC).isoformat(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "pool_rev": POOL_REV,
        "pool_sha256": hashlib.sha256(pool_bytes).hexdigest(),
        "roster_sha256": hashlib.sha256(roster_bytes).hexdigest(),
        "ticker_map_sha256": hashlib.sha256(
            json.dumps(sorted(ticker_to_cik.items())).encode()
        ).hexdigest(),
        "sample": symbols,
        "failures": failures,
        "rows": rows,
    }
    out = HERE / "result.json"
    out.write_text(json.dumps(result, indent=1, default=str) + "\n")
    result["summary"] = summarize(rows)
    out.write_text(json.dumps(result, indent=1, default=str) + "\n")
    print(json.dumps(result["summary"], indent=1))


if __name__ == "__main__":
    main()
