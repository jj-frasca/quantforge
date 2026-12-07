"""FINDING-364 runner: why are stale pool rows stale - inactive filers or unlisted revenue tags?

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-364/runner.py
Writes result.json.gz beside this file. See contract.md for the frozen protocol.
"""

import gzip
import hashlib
import json
import subprocess
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.data.fundamentals import _REVENUE_TAGS, _tag_annual_rows
from app.data.sources.edgar import _COMPANY_FACTS_URL, SecEdgarFundamentalsSource

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POOL_REV = "0b584aa22"
ROSTER = REPO / "docs/evidence/ADR-418/cohort.json.gz"
USER_AGENT = "QuantForge-research-bot"
STALE_FLAG = "stale_latest_fiscal_year"
REVENUE_WORDS = ("Revenue", "Sales")
EXCLUDE_WORDS = (
    "Cost",
    "Deferred",
    "Unbilled",
    "Receivable",
    "Remaining",
    "Unearned",
    "Liabilit",
    "Asset",
    "Proceeds",
    "Payment",
    "Percent",
    "Gain",
    "Loss",
    "Allowance",
    "Reserve",
)


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True
    ).stdout


def population(ticker_to_cik: dict[str, int]) -> list[dict[str, Any]]:
    pool = json.loads(git("show", f"{POOL_REV}:data/fundamentals_pool.json"))
    roster = {
        s.replace(".", "-")
        for s in json.loads(gzip.decompress(ROSTER.read_bytes()))["full_roster"]
    }
    roster_ciks = {ticker_to_cik[s] for s in roster if s in ticker_to_cik}
    roster_ciks |= {r["cik"] for r in pool if r["symbol"] in roster}
    rows = [
        r
        for r in pool
        if STALE_FLAG in r.get("flags", [])
        and r["symbol"] not in roster
        and r["cik"] not in roster_ciks
    ]
    return sorted(rows, key=lambda r: hashlib.sha256(r["symbol"].encode()).hexdigest())


def revenue_like(tag: str) -> bool:
    return any(w in tag for w in REVENUE_WORDS) and not any(
        w in tag for w in EXCLUDE_WORDS
    )


def classify(gaap: dict[str, Any], current: int) -> dict[str, Any]:
    newest_any = 0
    newer_revenue: dict[str, int] = {}
    for tag, node in gaap.items():
        for unit in node.get("units", {}):
            rows = _tag_annual_rows(gaap, tag, unit)
            if not rows:
                continue
            latest = int(rows[-1]["fy"])
            newest_any = max(newest_any, latest)
            if (
                unit == "USD"
                and revenue_like(tag)
                and tag not in _REVENUE_TAGS
                and latest > current
            ):
                newer_revenue[tag] = max(newer_revenue.get(tag, 0), latest)
    if newest_any <= current:
        cls = "NOT_FILING_NEWER"
    elif newer_revenue:
        cls = "OTHER_REVENUE_TAG"
    else:
        cls = "FILING_NO_REVENUE_TAG"
    return {
        "class": cls,
        "newest_any_fy": newest_any,
        "newer_revenue_tags": newer_revenue,
    }


def main() -> None:
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    rows = population(dict(edgar._ticker_to_cik or {}))
    symbols = [r["symbol"] for r in rows]
    pop_sha = hashlib.sha256(json.dumps(symbols).encode()).hexdigest()
    results: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    parse_errors: list[dict[str, str]] = []
    for r in rows:
        try:
            facts = edgar._fetch_json(_COMPANY_FACTS_URL.format(cik=r["cik"]))
        except Exception as exc:  # fetch failures are recorded, never retried
            failures.append(
                {"symbol": r["symbol"], "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
            time.sleep(0.15)
            continue
        try:
            out = classify(
                facts.get("facts", {}).get("us-gaap", {}), int(r["fiscal_year"])
            )
        except (KeyError, TypeError, ValueError) as exc:  # parser data errors
            parse_errors.append(
                {"symbol": r["symbol"], "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
            time.sleep(0.15)
            continue
        results.append({"symbol": r["symbol"], "fiscal_year": r["fiscal_year"], **out})
        time.sleep(0.15)
        print(r["symbol"], file=sys.stderr)

    n = len(results)
    classes = Counter(x["class"] for x in results)
    other = [x for x in results if x["class"] == "OTHER_REVENUE_TAG"]
    tag_names = Counter(t for x in other for t in x["newer_revenue_tags"])
    top3 = tag_names.most_common(3)
    covered = sum(any(t in x["newer_revenue_tags"] for t, _ in top3) for x in other)
    other_rate = len(other) / n if n else 0.0
    top3_cover = covered / len(other) if other else 0.0
    if n < 50:
        verdict = "INCONCLUSIVE"
    elif other_rate >= 0.25 and len(other) >= 15 and top3_cover >= 0.70:
        verdict = "ADR_WARRANTED"
    else:
        verdict = "NOT_WARRANTED"
    summary = {
        "population": len(rows),
        "population_sha256": pop_sha,
        "failures": len(failures),
        "parse_errors": len(parse_errors),
        "evaluated": n,
        "classes": dict(classes),
        "other_revenue_tag_rate": other_rate,
        "top_tags": tag_names.most_common(15),
        "top3_cover_rate": top3_cover,
        "verdict": verdict,
    }
    result = {
        "run_at": datetime.now(UTC).isoformat(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "repo_head": git("rev-parse", "HEAD").decode().strip(),
        "population": symbols,
        "failures": failures,
        "parse_errors": parse_errors,
        "summary": summary,
        "rows": results,
    }
    (HERE / "result.json.gz").write_bytes(
        gzip.compress((json.dumps(result, indent=1) + "\n").encode(), mtime=0)
    )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
