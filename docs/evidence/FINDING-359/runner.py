"""FINDING-359 runner: EPS x diluted shares vs net income on real EDGAR histories.

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-359/runner.py
Writes result.json beside this file. See contract.md for the frozen protocol.
"""

import gzip
import hashlib
import json
import math
import subprocess
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.data.sources.edgar import SecEdgarFundamentalsSource

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POOL_REV = "a41767414"
ROSTER = REPO / "docs/evidence/ADR-418/cohort.json.gz"
F356 = REPO / "docs/evidence/FINDING-356/result.json"
USER_AGENT = "QuantForge-research-bot"
LO, HI = 450, 850
MIN_NI = 1_000_000.0
SAMPLE_SHA256 = "0152de578f3ed27d64dbb2c8ba8b45d20098ed2a089ffdd933f2e11e4905ed29"
EPS_HALF_CENT = 0.005


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True
    ).stdout


def ordering(
    ticker_to_cik: dict[str, int],
) -> tuple[list[str], dict[str, int], dict[str, str]]:
    """FINDING-358's frozen eligible ordering (same exclusions, same sort)."""
    pool_bytes = git("show", f"{POOL_REV}:data/fundamentals_pool.json")
    pool = json.loads(pool_bytes)
    roster = {
        s.replace(".", "-")
        for s in json.loads(gzip.decompress(ROSTER.read_bytes()))["full_roster"]
    }
    roster_ciks = {ticker_to_cik[s] for s in roster if s in ticker_to_cik}
    roster_ciks |= {r["cik"] for r in pool if r["symbol"] in roster}
    used = set(json.loads(F356.read_text())["sample"])
    eligible = sorted(
        {
            r["symbol"]
            for r in pool
            if r.get("combined_score") is not None
            and "-" not in r["symbol"]
            and r["symbol"] not in roster
            and r["cik"] not in roster_ciks
            and r["symbol"] not in used
        },
        key=lambda s: hashlib.sha256(s.encode()).hexdigest(),
    )
    hashes = {
        "pool_sha256": hashlib.sha256(pool_bytes).hexdigest(),
        "roster_sha256": hashlib.sha256(ROSTER.read_bytes()).hexdigest(),
        "f356_sha256": hashlib.sha256(F356.read_bytes()).hexdigest(),
    }
    return eligible, {r["symbol"]: int(r["cik"]) for r in pool}, hashes


def classify_rho(rho: float) -> str:
    if rho <= 0:
        return "gross"
    if abs(math.log(rho)) <= math.log(1.25):
        return "consistent"
    if abs(math.log(rho)) > math.log(2):
        return "gross"
    return "moderate"


def classify(eps: float, shares: float, net_income: float) -> str:
    """Gross only if gross at both ends of EPS cent rounding; else 'rounding'."""
    cls = classify_rho(eps * shares / net_income)
    if cls != "gross":
        return cls
    ends = [
        classify_rho((eps + d) * shares / net_income)
        for d in (-EPS_HALF_CENT, EPS_HALF_CENT)
    ]
    return "gross" if all(c == "gross" for c in ends) else "rounding"


def main() -> None:
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    ticker_to_cik = dict(edgar._ticker_to_cik or {})
    eligible, pool_cik, hashes = ordering(ticker_to_cik)
    f358 = json.loads((REPO / "docs/evidence/FINDING-358/result.json").read_text())[
        "sample"
    ]
    symbols = eligible[LO:HI]
    if eligible[:LO] != f358 or (
        hashlib.sha256(json.dumps(symbols).encode()).hexdigest() != SAMPLE_SHA256
    ):
        raise SystemExit(
            "sample drifted from the frozen ordering; aborting before any fetch"
        )
    # fetch_history resolves the CIK by ticker; pin it to the pool's CIK instead.
    edgar._ticker_to_cik = {s: pool_cik[s] for s in symbols}
    years: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    for symbol in symbols:
        try:
            history = edgar.fetch_history(symbol)
            for y in history.years:
                if not (y.eps and y.shares_diluted and y.net_income):
                    continue
                if abs(y.net_income) < MIN_NI:
                    continue
                rho = y.eps * y.shares_diluted / y.net_income
                years.append(
                    {
                        "symbol": symbol,
                        "fiscal_year": y.fiscal_year,
                        "eps": y.eps,
                        "shares_diluted": y.shares_diluted,
                        "net_income": y.net_income,
                        "rho": rho,
                        "class": classify(y.eps, y.shares_diluted, y.net_income),
                    }
                )
        except Exception as exc:  # every failure is recorded, never retried
            failures.append(
                {"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
        time.sleep(0.15)
        print(symbol, file=sys.stderr)
    counts = Counter(y["class"] for y in years)
    n = len(years)
    gross_years = [y for y in years if y["class"] == "gross"]
    gross_issuers = sorted({y["symbol"] for y in gross_years})
    top = Counter(y["symbol"] for y in gross_years).most_common(1)
    summary: dict[str, Any] = {
        "symbols": len(symbols),
        "failures": len(failures),
        "evaluable_issuer_years": n,
        "issuers_with_evaluable_years": len({y["symbol"] for y in years}),
        "counts": dict(counts),
        "frac": {k: v / n for k, v in counts.items()} if n else {},
        "issuers_with_gross_year": len(gross_issuers),
        "gross_sign": sum(1 for y in gross_years if y["rho"] <= 0),
        "gross_magnitude": sum(1 for y in gross_years if y["rho"] > 0),
        "top_issuer_share_of_gross": top[0][1] / len(gross_years) if top else None,
        "gross": [
            {k: y[k] for k in ("symbol", "fiscal_year", "rho")}
            for y in years
            if y["class"] == "gross"
        ],
    }
    if n < 300:
        summary["verdict"] = "INCONCLUSIVE"
    elif counts["gross"] / n >= 0.02:
        summary["verdict"] = "ADR_WARRANTED"
    else:
        summary["verdict"] = "NO_CHANGE"
    result = {
        "run_at": datetime.now(UTC).isoformat(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "repo_head": git("rev-parse", "HEAD").decode().strip(),
        **hashes,
        "sample": symbols,
        "failures": failures,
        "summary": summary,
        "years": years,
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "gross"}, indent=1))


if __name__ == "__main__":
    main()
