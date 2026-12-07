"""FINDING-358 runner: fresh-sample re-check of the filing-date split premise.

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-358/runner.py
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
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import yfinance as yf

from app.data.sources.edgar import SecEdgarFundamentalsSource

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POOL_REV = "a41767414"
ROSTER = REPO / "docs/evidence/ADR-418/cohort.json.gz"
F356 = REPO / "docs/evidence/FINDING-356/result.json"
USER_AGENT = "QuantForge-research-bot"
COMPANY_FACTS = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
SAMPLE_N = 450


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True
    ).stdout


def sample(
    ticker_to_cik: dict[str, int],
) -> tuple[list[str], dict[str, str], dict[str, int]]:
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
    pool_cik = {r["symbol"]: int(r["cik"]) for r in pool}
    return eligible[:SAMPLE_N], hashes, pool_cik


def is_clean(r: float) -> bool:
    if abs(r - 1) <= 0.1:
        return False
    for x in (r, 1 / r):
        for q in range(1, 5):
            p = round(x * q)
            if 1 <= p <= 1000 and abs(x / (p / q) - 1) <= 0.005:
                return True
    return False


def split_events(symbol: str) -> list[tuple[date, float]]:
    frame = yf.Ticker(symbol).history(period="max", auto_adjust=False, actions=True)
    return [
        (ts.tz_convert("UTC").date(), float(r))
        for ts, r in zip(frame.index, frame["Stock Splits"], strict=True)
        if float(r) > 0
    ]


def eps_rows(facts: dict[str, Any]) -> list[dict[str, Any]]:
    gaap = facts.get("facts", {}).get("us-gaap", {})
    for tag in ("EarningsPerShareDiluted", "EarningsPerShareBasic"):
        rows = [
            r
            for r in gaap.get(tag, {}).get("units", {}).get("USD/shares", [])
            if str(r.get("form", "")).startswith("10-K")
            and r.get("start")
            and r.get("end")
            and 300
            <= (date.fromisoformat(r["end"]) - date.fromisoformat(r["start"])).days
            <= 400
        ]
        if rows:
            return rows
    return []


def split_tag(facts: dict[str, Any]) -> list[dict[str, Any]]:
    """Non-gating diagnostic: EDGAR's own split-ratio disclosures."""
    node = (
        facts.get("facts", {})
        .get("us-gaap", {})
        .get("StockholdersEquityNoteStockSplitConversionRatio1", {})
    )
    return [
        {"end": r.get("end"), "filed": r.get("filed"), "val": r.get("val")}
        for rows in node.get("units", {}).values()
        for r in rows
    ]


def pairs(
    rows: list[dict[str, Any]], events: list[tuple[date, float]]
) -> tuple[dict[tuple[str, ...], dict[str, Any]], int]:
    by_period: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        by_period.setdefault((row["start"], row["end"]), []).append(row)
    out: dict[tuple[str, ...], dict[str, Any]] = {}
    excluded: set[tuple[str, ...]] = set()
    for ex, r in events:
        if not is_clean(r):
            continue
        for (start, end), group in sorted(by_period.items()):
            if date.fromisoformat(end) >= ex:
                continue
            before = [g for g in group if date.fromisoformat(g["filed"]) < ex]
            after = [g for g in group if date.fromisoformat(g["filed"]) >= ex]
            if not before or not after:
                continue
            b = max(before, key=lambda g: g["filed"])
            a = min(after, key=lambda g: g["filed"])
            key = (start, end, b["accn"], a["accn"])
            if key in out or key in excluded:
                continue
            bv, av = float(b["val"]), float(a["val"])
            if abs(av) < 0.05 or bv == 0 or av == 0 or (bv > 0) != (av > 0):
                continue
            between = [
                (e, rr)
                for e, rr in events
                if date.fromisoformat(b["filed"]) < e <= date.fromisoformat(a["filed"])
            ]
            if any(not is_clean(rr) for _, rr in between):
                excluded.add(key)
                continue
            big_r = math.prod(rr for _, rr in between)
            q = bv / av
            half = abs(math.log(big_r)) / 2
            if abs(math.log(q) - math.log(big_r)) < half:
                cls = "restated"
            elif abs(math.log(q)) < half:
                cls = "unrestated"
            else:
                cls = "other"
            out[key] = {
                "start": start,
                "end": end,
                "before": {"filed": b["filed"], "accn": b["accn"], "val": bv},
                "after": {"filed": a["filed"], "accn": a["accn"], "val": av},
                "q": q,
                "R": big_r,
                "class": cls,
            }
    return out, len(excluded)


def main() -> None:
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    ticker_to_cik = dict(edgar._ticker_to_cik or {})
    symbols, hashes, pool_cik = sample(ticker_to_cik)
    issuers: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    n_with_clean = 0
    for symbol in symbols:
        try:
            events = split_events(symbol)
            if not any(is_clean(r) for _, r in events):
                continue
            n_with_clean += 1
            facts = edgar._fetch_json(COMPANY_FACTS.format(cik=pool_cik[symbol]))
            found, unclean = pairs(eps_rows(facts), events)
            issuers.append(
                {
                    "symbol": symbol,
                    "events": [(e.isoformat(), r) for e, r in events],
                    "excluded_unclean_pairs": unclean,
                    "edgar_split_ratio_tag": split_tag(facts),
                    "pairs": list(found.values()),
                }
            )
        except Exception as exc:  # every failure is recorded, never retried
            failures.append(
                {"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
        time.sleep(0.15)
        print(symbol, file=sys.stderr)
    all_pairs = [p for i in issuers for p in i["pairs"]]
    counts = Counter(p["class"] for p in all_pairs)
    issuer_major: Counter[str] = Counter()
    for i in issuers:
        if not i["pairs"]:
            continue
        c = Counter(p["class"] for p in i["pairs"])
        issuer_major[
            "restated" if c["restated"] > len(i["pairs"]) / 2 else "not_restated"
        ] += 1
    n, n_iss = len(all_pairs), sum(issuer_major.values())
    summary: dict[str, Any] = {
        "sample_n": len(symbols),
        "symbols_with_clean_split": n_with_clean,
        "pairs": n,
        "issuers_with_pairs": n_iss,
        "pair_counts": dict(counts),
        "issuer_counts": dict(issuer_major),
        "excluded_unclean_pairs": sum(i["excluded_unclean_pairs"] for i in issuers),
        "frac_pairs_restated": counts["restated"] / n if n else None,
        "frac_issuers_restated": issuer_major["restated"] / n_iss if n_iss else None,
    }
    summary["failures"] = len(failures)
    if n < 20 or n_iss < 8 or len(failures) > 0.1 * max(n_with_clean, 1):
        summary["verdict"] = "INCONCLUSIVE"
    elif (
        summary["frac_pairs_restated"] >= 0.9
        and summary["frac_issuers_restated"] >= 0.9
    ):
        summary["verdict"] = "SUPPORTED"
    else:
        summary["verdict"] = "NOT_SUPPORTED"
    result = {
        "run_at": datetime.now(UTC).isoformat(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "repo_head": git("rev-parse", "HEAD").decode().strip(),
        **hashes,
        "sample": symbols,
        "failures": failures,
        "summary": summary,
        "issuers": issuers,
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
