"""FINDING-361 runner: does the first-matching revenue tag freeze live histories?

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-361/runner.py
Writes result.json.gz beside this file. See contract.md for the frozen protocol.
"""

import gzip
import hashlib
import json
import subprocess
import sys
import time
from datetime import UTC, date, datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

from app.data.fundamentals import _REVENUE_TAGS, _annual_facts
from app.data.sources.edgar import _COMPANY_FACTS_URL, SecEdgarFundamentalsSource

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POOL_REV = "a41767414"
ROSTER = REPO / "docs/evidence/ADR-418/cohort.json.gz"
F356 = REPO / "docs/evidence/FINDING-356/result.json"
F358 = REPO / "docs/evidence/FINDING-358/result.json"
F359 = REPO / "docs/evidence/FINDING-359/result.json"
F360 = REPO / "docs/evidence/FINDING-360/result.json.gz"
USER_AGENT = "QuantForge-research-bot"
LO, HI = 1250, 1650
STALE_FY = 2023


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True
    ).stdout


def ordering(ticker_to_cik: dict[str, int]) -> tuple[list[str], dict[str, int]]:
    """FINDING-358/359/360's frozen eligible ordering (same exclusions, same sort)."""
    pool = json.loads(git("show", f"{POOL_REV}:data/fundamentals_pool.json"))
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
    return eligible, {r["symbol"]: int(r["cik"]) for r in pool}


def _days(a: str | None, b: str | None) -> int | None:
    if not a or not b:
        return None
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def series(
    gaap: dict[str, Any],
) -> tuple[dict[int, dict[str, Any]], int | None, int | None]:
    """(merged fy -> {tag, val, start, end}, current latest fy, merged latest fy)."""
    per_tag = {tag: _annual_facts(gaap, (tag,)) for tag in _REVENUE_TAGS}
    current = next((rows for rows in per_tag.values() if rows), [])
    merged: dict[int, dict[str, Any]] = {}
    for tag in _REVENUE_TAGS:
        for row in per_tag[tag]:
            merged.setdefault(
                int(row["fy"]),
                {
                    "tag": tag,
                    "val": float(row["val"]),
                    "start": row.get("start"),
                    "end": row.get("end"),
                },
            )
    cur_latest = max((int(r["fy"]) for r in current), default=None)
    return merged, cur_latest, max(merged, default=None)


def boundaries(
    merged: dict[int, dict[str, Any]], current_latest: int
) -> list[dict[str, Any]]:
    """Every tag change between adjacent merged years after the current rule's latest year."""
    out: list[dict[str, Any]] = []
    for prev, year in pairwise(sorted(merged)):
        a, b = merged[prev], merged[year]
        if year <= current_latest or a["tag"] == b["tag"]:
            continue
        rec: dict[str, Any] = {
            "year": year,
            "from": a["tag"],
            "to": b["tag"],
            "checkable": False,
        }
        dur_a, dur_b = _days(a["start"], a["end"]), _days(b["start"], b["end"])
        gap = _days(a["end"], b["end"])
        annual = all(d is not None and 350 <= d <= 380 for d in (dur_a, dur_b, gap))
        rec.update({"dur_prev": dur_a, "dur": dur_b, "end_gap": gap})
        if year == prev + 1 and a["val"] > 0 and annual:
            ratio = b["val"] / a["val"]
            rec["ratio"] = ratio
            if abs(ratio - 1.0) <= 1e-9:
                rec["identical"] = True
            else:
                rec.update(
                    {
                        "checkable": True,
                        "smooth": 0.5 <= ratio <= 2.0,
                        "tight": 0.8 <= ratio <= 1.25,
                    }
                )
        out.append(rec)
    return out


def main() -> None:
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    eligible, pool_cik = ordering(dict(edgar._ticker_to_cik or {}))
    f360 = json.loads(gzip.decompress(F360.read_bytes()))["sample"]
    if (
        eligible[:450] != json.loads(F358.read_text())["sample"]
        or eligible[450:850] != json.loads(F359.read_text())["sample"]
        or eligible[850:1250] != f360
    ):
        raise SystemExit(
            "sample drifted from the frozen ordering; aborting before any fetch"
        )
    symbols = eligible[LO:HI]
    assert len(symbols) == HI - LO
    sample_sha = hashlib.sha256(json.dumps(symbols).encode()).hexdigest()
    rows: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    for symbol in symbols:
        try:
            facts = edgar._fetch_json(_COMPANY_FACTS_URL.format(cik=pool_cik[symbol]))
            merged, cur, mrg = series(facts.get("facts", {}).get("us-gaap", {}))
            if cur is None or mrg is None:
                failures.append({"symbol": symbol, "error": "no revenue rows"})
                continue
            row: dict[str, Any] = {
                "symbol": symbol,
                "current_latest": cur,
                "merged_latest": mrg,
                "advanced": mrg > cur,
                "tags": sorted({v["tag"] for v in merged.values()}),
            }
            if mrg > cur:
                row["boundaries"] = boundaries(merged, cur)
            rows.append(row)
        except Exception as exc:  # every failure is recorded, never retried
            failures.append(
                {"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
        time.sleep(0.15)
        print(symbol, file=sys.stderr)

    advanced = [r for r in rows if r["advanced"]]
    checked = [[b for b in r.get("boundaries", []) if b["checkable"]] for r in advanced]
    checkable = [bs for bs in checked if bs]
    smooth_names = sum(all(b["smooth"] for b in bs) for bs in checkable)
    tight_names = sum(all(b["tight"] for b in bs) for bs in checkable)
    smooth_rate = smooth_names / len(checkable) if checkable else None
    stale = [r for r in rows if r["current_latest"] <= STALE_FY]
    stale_adv_rate = sum(r["advanced"] for r in stale) / len(stale) if stale else None
    if len(advanced) < 10 or len(checkable) < 10:
        verdict = "INCONCLUSIVE"
    elif (
        smooth_rate is not None
        and smooth_rate >= 0.90
        and (stale_adv_rate or 0) >= 0.50
    ):
        verdict = "SUPPORTED"
    else:
        verdict = "NOT_SUPPORTED"
    summary = {
        "symbols": len(symbols),
        "sample_sha256": sample_sha,
        "failures": len(failures),
        "evaluated": len(rows),
        "advanced": len(advanced),
        "names_with_checkable_boundary": len(checkable),
        "names_all_smooth": smooth_names,
        "smooth_rate": smooth_rate,
        "names_all_tight_reported_only": tight_names,
        "switches_per_advanced_name": [len(r.get("boundaries", [])) for r in advanced],
        "identical_ratio_boundaries": sum(
            b.get("identical", False) for r in advanced for b in r.get("boundaries", [])
        ),
        "current_latest_le_2023": len(stale),
        "stale_advanced": sum(r["advanced"] for r in stale),
        "stale_advanced_rate": stale_adv_rate,
        "verdict": verdict,
    }
    result = {
        "run_at": datetime.now(UTC).isoformat(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "repo_head": git("rev-parse", "HEAD").decode().strip(),
        "sample": symbols,
        "failures": failures,
        "summary": summary,
        "rows": rows,
    }
    (HERE / "result.json.gz").write_bytes(
        gzip.compress((json.dumps(result, indent=1) + "\n").encode(), mtime=0)
    )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
