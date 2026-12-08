"""FINDING-368 runner: why does net income exceed half of revenue in combined-scored rows?

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-368/runner.py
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
GAIN_MULTIPLE = 1.5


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
        rev, ni = _val(r, "revenue"), _val(r, "net_income")
        if (
            r["combined_score"] is not None
            and rev is not None
            and rev > 0
            and ni is not None
            and ni / rev > 0.5
            and r["symbol"] not in roster
            and r["cik"] not in roster_ciks
        ):
            rows.append(r)
    return sorted(rows, key=lambda r: hashlib.sha256(r["symbol"].encode()).hexdigest())


def classify(row: dict[str, Any], gaap: dict[str, Any]) -> dict[str, Any]:
    ni = _val(row, "net_income")
    assert ni is not None
    if str(row.get("sic_code") or "").startswith("6"):
        return {"class": "SIC6_SCOPE", "ni": ni, "oi": None}
    fy = int(row["fiscal_year"])
    rows = _tag_annual_rows(gaap, "OperatingIncomeLoss", "USD")
    match = [x for x in rows if int(x["fy"]) == fy]
    if not match:
        return {"class": "NO_OPERATING_INCOME", "ni": ni, "oi": None}
    oi_row = match[-1]
    oi = float(oi_row["val"])
    ni_end = _fact_row(row, "net_income").get("end")
    if oi_row.get("end") != ni_end:
        return {
            "class": "PERIOD_MISMATCH",
            "ni": ni,
            "oi": oi,
            "oi_accn": oi_row.get("accn"),
        }
    cls = (
        "NON_OPERATING_NI" if ni > GAIN_MULTIPLE * max(oi, 0.0) else "OPERATING_MARGIN"
    )
    return {"class": cls, "ni": ni, "oi": oi, "oi_accn": oi_row.get("accn")}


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
    non_sic6 = len(results) - classes["SIC6_SCOPE"] - classes["PERIOD_MISMATCH"]
    measurable = classes["NON_OPERATING_NI"] + classes["OPERATING_MARGIN"]
    no_oi_rate = classes["NO_OPERATING_INCOME"] / non_sic6 if non_sic6 else 1.0
    gain_rate = classes["NON_OPERATING_NI"] / measurable if measurable else 0.0
    if measurable < 30 or no_oi_rate > 0.40:
        verdict = "INCONCLUSIVE"
    elif gain_rate >= 0.40 and classes["NON_OPERATING_NI"] >= 20:
        verdict = "GUARD_WARRANTED"
    else:
        verdict = "NOT_WARRANTED"
    ratios = [
        x["ni"] / x["oi"]
        for x in results
        if x["class"] == "NON_OPERATING_NI" and x["oi"] is not None and x["oi"] > 0
    ]
    summary = {
        "population": len(rows),
        "population_sha256": pop_sha,
        "failures": len(failures),
        "parse_errors": len(parse_errors),
        "evaluated": len(results),
        "non_sic6_same_period": non_sic6,
        "measurable": measurable,
        "classes": dict(classes),
        "no_operating_income_rate_non_sic6": no_oi_rate,
        "non_operating_ni_rate_measurable": gain_rate,
        "top_quintile_classes": dict(
            Counter(x["class"] for x in results if x["top_quintile"])
        ),
        "median_ni_over_positive_oi_non_operating_ni": statistics.median(ratios)
        if ratios
        else None,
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
