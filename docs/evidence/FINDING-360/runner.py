"""FINDING-360 runner: is diluted shares the mis-scaled operand in scale-cluster years?

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-360/runner.py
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

from app.data.fundamentals import (
    _SHARES_TAGS,
    _annual_facts,
    parse_company_facts_history,
)
from app.data.sources.edgar import _COMPANY_FACTS_URL, SecEdgarFundamentalsSource

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POOL_REV = "a41767414"
ROSTER = REPO / "docs/evidence/ADR-418/cohort.json.gz"
F356 = REPO / "docs/evidence/FINDING-356/result.json"
F358 = REPO / "docs/evidence/FINDING-358/result.json"
F359 = REPO / "docs/evidence/FINDING-359/result.json"
USER_AGENT = "QuantForge-research-bot"
LO, HI = 850, 1250
MIN_NI = 1_000_000.0
SAMPLE_SHA256 = "ae0308cf7dbb68f3c9e20e99e1bbb5a6ee4190e5fe85395777e20c3848b31510"
CONSISTENT = math.log(1.25)
AGREE = math.log(2.0)
SCALE_KS = (-2, -1, 1, 2)


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True
    ).stdout


def ordering(
    ticker_to_cik: dict[str, int],
) -> tuple[list[str], dict[str, int], dict[str, str]]:
    """FINDING-358/359's frozen eligible ordering (same exclusions, same sort)."""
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


def scale_k(rho: float) -> int | None:
    """k such that rho * 10^(-3k) is consistent, for k in SCALE_KS; else None."""
    if rho <= 0:
        return None
    for k in SCALE_KS:
        if abs(math.log(rho) - 3 * k * math.log(10)) <= CONSISTENT:
            return k
    return None


def cover_shares(facts: dict[str, Any], accn: str) -> float | None:
    """dei:EntityCommonStockSharesOutstanding from filing ``accn``; None unless exactly one value."""
    node = (
        facts.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding")
    )
    rows = (node or {}).get("units", {}).get("shares", [])
    vals = {float(r["val"]) for r in rows if r.get("accn") == accn}
    if len(vals) != 1:
        return None
    (val,) = vals
    return val if val > 0 else None


def classify_scale(shares: float, k: int, cover: float) -> str:
    raw = abs(math.log(shares / cover)) <= AGREE
    repaired = abs(math.log(shares * 10 ** (-3 * k) / cover)) <= AGREE
    if repaired and not raw:
        return "shares_scale"
    if raw and not repaired:
        return "other_operand"
    return "unresolved"


def main() -> None:
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    ticker_to_cik = dict(edgar._ticker_to_cik or {})
    eligible, pool_cik, hashes = ordering(ticker_to_cik)
    symbols = eligible[LO:HI]
    if (
        eligible[:450] != json.loads(F358.read_text())["sample"]
        or eligible[450:850] != json.loads(F359.read_text())["sample"]
        or hashlib.sha256(json.dumps(symbols).encode()).hexdigest() != SAMPLE_SHA256
    ):
        raise SystemExit(
            "sample drifted from the frozen ordering; aborting before any fetch"
        )
    years: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    for symbol in symbols:
        try:
            facts = edgar._fetch_json(_COMPANY_FACTS_URL.format(cik=pool_cik[symbol]))
            history = parse_company_facts_history(facts, symbol)
            gaap = facts.get("facts", {}).get("us-gaap", {})
            accn_by_fy = {
                int(r["fy"]): str(r["accn"])
                for r in _annual_facts(gaap, _SHARES_TAGS, "shares")
            }
            for y in history.years:
                if not (y.eps and y.shares_diluted and y.net_income):
                    continue
                if abs(y.net_income) < MIN_NI:
                    continue
                rho = y.eps * y.shares_diluted / y.net_income
                cover = cover_shares(facts, accn_by_fy.get(y.fiscal_year, ""))
                k = scale_k(rho)
                row: dict[str, Any] = {
                    "symbol": symbol,
                    "fiscal_year": y.fiscal_year,
                    "eps": y.eps,
                    "shares_diluted": y.shares_diluted,
                    "net_income": y.net_income,
                    "rho": rho,
                    "cover_shares": cover,
                    "group": (
                        "consistent"
                        if rho > 0 and abs(math.log(rho)) <= CONSISTENT
                        else "scale"
                        if k is not None
                        else "other"
                    ),
                    "k": k,
                }
                if cover is not None:
                    if row["group"] == "consistent":
                        row["cover_agrees"] = (
                            abs(math.log(y.shares_diluted / cover)) <= AGREE
                        )
                    elif k is not None:
                        row["scale_class"] = classify_scale(y.shares_diluted, k, cover)
                years.append(row)
        except Exception as exc:  # every failure is recorded, never retried
            failures.append(
                {"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
        time.sleep(0.15)
        print(symbol, file=sys.stderr)

    consistent = [y for y in years if y["group"] == "consistent"]
    clean_shares = {
        (y["symbol"], y["fiscal_year"]): y["shares_diluted"] for y in consistent
    }
    for row in years:
        if row.get("scale_class") != "shares_scale":
            continue
        repaired = row["shares_diluted"] * 10 ** (-3 * row["k"])
        adjacent = [
            clean_shares[(row["symbol"], fy)]
            for fy in (row["fiscal_year"] - 1, row["fiscal_year"] + 1)
            if (row["symbol"], fy) in clean_shares
        ]
        row["adjacent_agrees"] = (
            any(abs(math.log(repaired / a)) <= AGREE for a in adjacent)
            if adjacent
            else None
        )
    control = [y for y in consistent if "cover_agrees" in y]
    control_rate = (
        sum(y["cover_agrees"] for y in control) / len(control) if control else None
    )
    scale = [y for y in years if y["group"] == "scale"]
    ref = [y for y in scale if "scale_class" in y]
    counts = Counter(y["scale_class"] for y in ref)
    ref_issuers = {y["symbol"] for y in ref}
    rate = counts["shares_scale"] / len(ref) if ref else None
    issuer_majority = [
        sum(y["scale_class"] == "shares_scale" for y in ref if y["symbol"] == s) * 2
        > sum(1 for y in ref if y["symbol"] == s)
        for s in sorted(ref_issuers)
    ]
    issuer_rate = (
        sum(issuer_majority) / len(issuer_majority) if issuer_majority else None
    )
    adj = [y["adjacent_agrees"] for y in ref if y.get("adjacent_agrees") is not None]
    adjacent_rate = sum(adj) / len(adj) if adj else None
    if (
        len(ref) < 10
        or len(ref_issuers) < 8
        or control_rate is None
        or control_rate < 0.90
    ):
        verdict = "INCONCLUSIVE"
    elif (
        rate is not None
        and rate >= 0.80
        and issuer_rate is not None
        and issuer_rate >= 0.80
        and (adjacent_rate is None or adjacent_rate < 0.80)
    ):
        verdict = "INCONCLUSIVE" if adjacent_rate is None else "NOT_SUPPORTED"
    elif (
        rate is not None
        and rate >= 0.80
        and issuer_rate is not None
        and issuer_rate >= 0.80
    ):
        verdict = "SUPPORTED"
    else:
        verdict = "NOT_SUPPORTED"
    summary: dict[str, Any] = {
        "symbols": len(symbols),
        "failures": len(failures),
        "evaluable_issuer_years": len(years),
        "consistent_years": len(consistent),
        "control_with_cover": len(control),
        "control_agree_rate": control_rate,
        "scale_years": len(scale),
        "scale_issuers": len({y["symbol"] for y in scale}),
        "scale_k": dict(Counter(str(y["k"]) for y in scale)),
        "scale_with_cover": len(ref),
        "scale_with_cover_issuers": len(ref_issuers),
        "scale_classes": dict(counts),
        "shares_scale_rate": rate,
        "issuer_majority_rate": issuer_rate,
        "adjacent_checked": len(adj),
        "adjacent_agree_rate": adjacent_rate,
        "verdict": verdict,
    }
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
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
