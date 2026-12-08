"""FINDING-369 runner: is contract-with-customer revenue a narrow subset of `Revenues`?

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-369/runner.py
Writes result.json.gz beside this file. See contract.md for the frozen protocol.
"""

import gzip
import hashlib
import json
import math
import statistics
import subprocess
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from scipy.stats import beta

from app.data.fundamentals import _tag_annual_rows
from app.data.sources.edgar import _COMPANY_FACTS_URL, SecEdgarFundamentalsSource

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POOL_REV = "bd932a921"
ROSTERS = (
    REPO / "docs/evidence/ADR-418/cohort.json.gz",
    REPO / "docs/evidence/ADR-442/cohort.json.gz",
)
USER_AGENT = "QuantForge-research-bot"
SAMPLE = 500
EXCLUDING = "RevenueFromContractWithCustomerExcludingAssessedTax"
NARROW = 1.25
EQUIV_LO, EQUIV_HI = 0.98, 1.02


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True
    ).stdout


def _fact_row(row: dict[str, Any], key: str) -> dict[str, Any]:
    hist = row.get("flow_fact_history") or []
    fact = hist[-1]["facts"].get(key) if hist else None
    return fact.get("row", {}) if isinstance(fact, dict) else {}


def _val(row: dict[str, Any], key: str) -> float | None:
    value = _fact_row(row, key).get("val")
    return float(value) if value is not None else None


def _top_quintile(pool: list[dict[str, Any]]) -> set[int]:
    scored = sorted(
        (r for r in pool if r["combined_score"] is not None),
        key=lambda r: (-r["combined_score"], r["cik"], r["symbol"]),
    )
    return {r["cik"] for r in scored[: math.ceil(len(scored) / 5)]}


def population(
    pool: list[dict[str, Any]], ticker_to_cik: dict[str, int]
) -> list[dict[str, Any]]:
    roster = {
        s.replace(".", "-")
        for path in ROSTERS
        for s in json.loads(gzip.decompress(path.read_bytes()))["full_roster"]
    }
    roster_ciks = {ticker_to_cik[s] for s in roster if s in ticker_to_cik}
    roster_ciks |= {r["cik"] for r in pool if r["symbol"] in roster}
    rows = []
    for r in pool:
        hist = r.get("flow_fact_history") or []
        fact = (hist[-1].get("facts") or {}).get("revenue") if hist else None
        if (
            r["combined_score"] is not None
            and isinstance(fact, dict)
            and fact.get("tag") == EXCLUDING
            and (_val(r, "revenue") or 0.0) > 0
            and r["symbol"] not in roster
            and r["cik"] not in roster_ciks
        ):
            rows.append(r)
    rows.sort(key=lambda r: hashlib.sha256(r["symbol"].encode()).hexdigest())
    return rows[:SAMPLE]


def classify(row: dict[str, Any], gaap: dict[str, Any]) -> dict[str, Any]:
    stored = _val(row, "revenue")
    assert stored is not None and stored > 0
    fy = int(row["fiscal_year"])
    rev_rows = _tag_annual_rows(gaap, "Revenues", "USD")
    cur_rows = _tag_annual_rows(gaap, EXCLUDING, "USD")
    match = [x for x in rev_rows if int(x["fy"]) == fy]
    cur = [x for x in cur_rows if int(x["fy"]) == fy]
    base: dict[str, Any] = {
        "stored": stored,
        "revenues": float(match[-1]["val"]) if match else None,
        "revenues_latest_fy": int(rev_rows[-1]["fy"]) if rev_rows else None,
        "excluding_latest_fy": int(cur_rows[-1]["fy"]) if cur_rows else None,
    }
    if not match:
        return {"class": "NO_REVENUES_ROW", **base}
    if not cur or float(cur[-1]["val"]) != stored:
        return {"class": "VINTAGE_DRIFT", **base}
    if base["revenues_latest_fy"] != base["excluding_latest_fy"]:
        return {"class": "REORDER_INAPPLICABLE", **base}
    r_row = match[-1]
    if r_row.get("end") != _fact_row(row, "revenue").get("end"):
        return {"class": "PERIOD_MISMATCH", **base}
    ratio = float(r_row["val"]) / stored
    if ratio > NARROW:
        cls = "NARROW"
    elif ratio > EQUIV_HI:
        cls = "WIDER_MINOR"
    elif ratio >= EQUIV_LO:
        cls = "EQUIVALENT"
    else:
        cls = "SMALLER"
    prior = [x for x in rev_rows if int(x["fy"]) == fy - 1]
    return {"class": cls, "ratio": ratio, "revenues_has_prior_fy": bool(prior), **base}


def main() -> None:
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    pool = json.loads(git("show", f"{POOL_REV}:data/fundamentals_pool.json"))
    rows = population(pool, dict(edgar._ticker_to_cik or {}))
    topq = _top_quintile(pool)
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
            out = classify(r, facts.get("facts", {}).get("us-gaap", {}))
        except (KeyError, TypeError, ValueError) as exc:  # parser data errors
            parse_errors.append(
                {"symbol": r["symbol"], "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
            time.sleep(0.15)
            continue
        results.append(
            {
                "symbol": r["symbol"],
                "cik": r["cik"],
                "fiscal_year": r["fiscal_year"],
                "sic_code": r.get("sic_code"),
                "top_quintile": r["cik"] in topq,
                **out,
            }
        )
        time.sleep(0.15)
        print(r["symbol"], file=sys.stderr)

    classes = Counter(x["class"] for x in results)
    both = sum(classes[c] for c in ("NARROW", "WIDER_MINOR", "EQUIVALENT", "SMALLER"))
    lost = len(failures) + len(parse_errors)
    k = classes["SMALLER"]
    smaller_upper = (
        float(beta.ppf(0.975, k + 1, both - k)) if both > 0 and k < both else 1.0
    )
    if both < 50 or lost > 0.05 * len(rows):
        verdict = "INCONCLUSIVE"
    elif (
        classes["NARROW"] >= 20
        and classes["NARROW"] >= 0.10 * both
        and smaller_upper <= 0.05
    ):
        verdict = "REORDER_WARRANTED"
    else:
        verdict = "NOT_WARRANTED"

    def split(pred: Any) -> dict[str, int]:
        return dict(Counter(x["class"] for x in results if pred(x)))

    narrow = [x["ratio"] for x in results if x["class"] == "NARROW"]
    smaller = [x["ratio"] for x in results if x["class"] == "SMALLER"]
    minor = [x["ratio"] for x in results if x["class"] == "WIDER_MINOR"]
    summary = {
        "population": len(rows),
        "population_sha256": pop_sha,
        "failures": len(failures),
        "parse_errors": len(parse_errors),
        "evaluated": len(results),
        "same_period_both_tags": both,
        "classes": dict(classes),
        "classes_sic6": split(lambda x: str(x["sic_code"] or "").startswith("6")),
        "classes_non_sic6": split(
            lambda x: not str(x["sic_code"] or "").startswith("6")
        ),
        "classes_top_quintile": split(lambda x: x["top_quintile"]),
        "narrow_median_ratio": statistics.median(narrow) if narrow else None,
        "smaller_count_upper95": smaller_upper,
        "smaller_min_ratio": min(smaller) if smaller else None,
        "wider_minor_median_ratio": statistics.median(minor) if minor else None,
        "narrow_with_prior_fy": sum(
            1 for x in results if x["class"] == "NARROW" and x["revenues_has_prior_fy"]
        ),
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
