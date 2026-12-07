"""FINDING-363 runner: how often does `_annual_facts` select a non-annual or comparative row?

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-363/runner.py
Writes result.json.gz beside this file. See contract.md for the frozen protocol.
"""

import gzip
import hashlib
import json
import subprocess
import sys
import time
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from app.data.fundamentals import (
    _EPS_TAGS,
    _NET_INCOME_TAGS,
    _REVENUE_TAGS,
    _TOTAL_ASSETS_TAGS,
    _annual_facts,
)
from app.data.sources.edgar import _COMPANY_FACTS_URL, SecEdgarFundamentalsSource

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POOL_REV = "a41767414"
ROSTER = REPO / "docs/evidence/ADR-418/cohort.json.gz"
F356 = REPO / "docs/evidence/FINDING-356/result.json"
PRIOR = [
    (0, 450, REPO / "docs/evidence/FINDING-358/result.json"),
    (450, 850, REPO / "docs/evidence/FINDING-359/result.json"),
    (850, 1250, REPO / "docs/evidence/FINDING-360/result.json.gz"),
    (1250, 1650, REPO / "docs/evidence/FINDING-361/result.json.gz"),
]
USER_AGENT = "QuantForge-research-bot"
LO, HI = 1650, 2050
CONCEPTS: dict[str, tuple[tuple[str, ...], str, bool]] = {
    "revenue": (_REVENUE_TAGS, "USD", True),
    "net_income": (_NET_INCOME_TAGS, "USD", True),
    "eps": (_EPS_TAGS, "USD/shares", True),
    "total_assets": (_TOTAL_ASSETS_TAGS, "USD", False),
}


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True
    ).stdout


def _load(path: Path) -> Any:
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def ordering(ticker_to_cik: dict[str, int]) -> tuple[list[str], dict[str, int]]:
    """FINDING-358..361's frozen eligible ordering (same exclusions, same sort)."""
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


def _annual(row: dict[str, Any]) -> bool:
    d = _days(row.get("start"), row.get("end"))
    return d is not None and 350 <= d <= 380


def classify(
    gaap: dict[str, Any], tags: tuple[str, ...], unit: str, duration: bool
) -> list[dict[str, Any]]:
    """Each selected row's class plus the max-end candidate from the same accession."""
    selected = _annual_facts(gaap, tags, unit)
    if not selected:
        return []
    tag = next(t for t in tags if _annual_facts(gaap, (t,), unit))
    rows = [
        r
        for r in gaap[tag]["units"][unit]
        if r.get("fp") == "FY" and str(r.get("form", "")).startswith("10-K")
    ]
    out: list[dict[str, Any]] = []
    for sel in selected:
        peers = [r for r in rows if r.get("accn") == sel.get("accn") and r.get("end")]
        if duration:
            peers = [r for r in peers if _annual(r)]
        cand = max(peers, key=lambda r: r["end"], default=None)
        dur = _days(sel.get("start"), sel.get("end"))
        if not sel.get("end") or (duration and dur is None):
            cls = "NO_PERIOD"
        elif duration and dur is not None and dur < 350:
            cls = "SUB_ANNUAL"
        elif duration and dur is not None and dur > 380:
            cls = "OVER_ANNUAL"
        elif cand is not None and sel.get("end", "") < cand["end"]:
            cls = "COMPARATIVE"
        else:
            cls = "OK"
        out.append(
            {
                "fy": int(sel["fy"]),
                "class": cls,
                "tag": tag,
                "accn": sel.get("accn"),
                "form": sel.get("form"),
                "filed": sel.get("filed"),
                "start": sel.get("start"),
                "end": sel.get("end"),
                "dur": dur,
                "val": sel.get("val"),
                "cand_start": cand.get("start") if cand else None,
                "cand_end": cand["end"] if cand else None,
                "cand_val": cand["val"] if cand else None,
                "cand_form": cand.get("form") if cand else None,
            }
        )
    by_fy = {r["fy"]: r for r in out}
    for r in out:
        prev = by_fy.get(r["fy"] - 1)
        gap = _days(prev["cand_end"], r["cand_end"]) if prev and r["cand_end"] else None
        r["cand_gap"] = gap
        r["cand_gap_ok"] = None if gap is None else 350 <= gap <= 380
    return out


def main() -> None:
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    eligible, pool_cik = ordering(dict(edgar._ticker_to_cik or {}))
    for lo, hi, path in PRIOR:
        if eligible[lo:hi] != _load(path)["sample"]:
            raise SystemExit(f"sample drifted at {lo}-{hi}; aborting before any fetch")
    symbols = eligible[LO:HI]
    assert len(symbols) == HI - LO
    sample_sha = hashlib.sha256(json.dumps(symbols).encode()).hexdigest()
    names: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    parse_errors: list[dict[str, str]] = []
    for symbol in symbols:
        try:
            facts = edgar._fetch_json(_COMPANY_FACTS_URL.format(cik=pool_cik[symbol]))
        except Exception as exc:  # fetch failures are recorded, never retried
            failures.append(
                {"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
            time.sleep(0.15)
            continue
        gaap = facts.get("facts", {}).get("us-gaap", {})
        concepts: dict[str, list[dict[str, Any]]] = {}
        try:
            for c, (tags, unit, dur) in CONCEPTS.items():
                concepts[c] = classify(gaap, tags, unit, dur)
        except (
            KeyError,
            TypeError,
            ValueError,
        ) as exc:  # production-parser data errors
            parse_errors.append(
                {"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
            time.sleep(0.15)
            continue
        names.append({"symbol": symbol, "concepts": concepts})
        time.sleep(0.15)
        print(symbol, file=sys.stderr)

    rows = [
        (n["symbol"], c, r)
        for n in names
        for c, rs in n["concepts"].items()
        for r in rs
    ]
    defective = [(s, c, r) for s, c, r in rows if r["class"] != "OK"]
    latest = [
        (n["symbol"], c, rs[-1]) for n in names for c, rs in n["concepts"].items() if rs
    ]
    latest_def = [x for x in latest if x[2]["class"] != "OK"]
    issuers = {s for s, _, _ in defective}
    cand_ok = [x for x in defective if x[2]["cand_end"] is not None]
    gap_checkable = [x for x in cand_ok if x[2]["cand_gap_ok"] is not None]
    gap_pass = sum(x[2]["cand_gap_ok"] for x in gap_checkable)
    ctrl = [
        x for x in rows if x[2]["class"] == "OK" and x[2]["cand_gap_ok"] is not None
    ]
    ctrl_pass = sum(x[2]["cand_gap_ok"] for x in ctrl)
    by_class: dict[str, dict[str, int]] = {}
    for _, c, r in defective:
        by_class.setdefault(c, {}).setdefault(r["class"], 0)
        by_class[c][r["class"]] += 1

    per_class: dict[str, dict[str, Any]] = {}
    for cls in sorted({r["class"] for _, _, r in defective}):
        xs = [x for x in defective if x[2]["class"] == cls]
        av = [x for x in xs if x[2]["cand_end"] is not None]
        gc = [x for x in av if x[2]["cand_gap_ok"] is not None]
        per_class[cls] = {
            "rows": len(xs),
            "candidate_available_rate": len(av) / len(xs),
            "gap_checkable": len(gc),
            "gap_pass_rate": (sum(x[2]["cand_gap_ok"] for x in gc) / len(gc))
            if gc
            else None,
        }
    changes_value = [x for x in defective if x[2]["cand_val"] != x[2]["val"]]
    latest_changes = [x for x in latest_def if x[2]["cand_val"] != x[2]["val"]]
    per_issuer: dict[str, int] = {}
    for s_, _, _ in defective:
        per_issuer[s_] = per_issuer.get(s_, 0) + 1
    rate = len(defective) / len(rows) if rows else 0.0
    avail = len(cand_ok) / len(defective) if defective else None
    gap_rate = gap_pass / len(gap_checkable) if gap_checkable else None
    ctrl_rate = ctrl_pass / len(ctrl) if ctrl else None
    if len(defective) < 20 or len(issuers) < 8:
        verdict = "INCONCLUSIVE"
    elif (
        rate >= 0.005
        and (avail or 0) >= 0.95
        and (gap_rate or 0) >= 0.90
        and (ctrl_rate or 0) >= 0.95
    ):
        verdict = "ADR_WARRANTED"
    else:
        verdict = "NOT_WARRANTED"
    summary = {
        "symbols": len(symbols),
        "sample_sha256": sample_sha,
        "failures": len(failures),
        "parse_errors": len(parse_errors),
        "evaluated_names": len(names),
        "selected_rows": len(rows),
        "defective_rows": len(defective),
        "defect_rate": rate,
        "defective_issuers": len(issuers),
        "by_concept_class": by_class,
        "per_class_descriptive": per_class,
        "defective_value_changing": len(changes_value),
        "latest_year_defective_value_changing": len(latest_changes),
        "largest_issuer_share_of_defects": (
            max(per_issuer.values()) / len(defective) if defective else None
        ),
        "largest_issuer": max(per_issuer, key=lambda k: per_issuer[k])
        if per_issuer
        else None,
        "issuer_defect_rate": len(issuers) / len(names) if names else None,
        "latest_year_rows": len(latest),
        "latest_year_defective": len(latest_def),
        "latest_year_defective_issuers": len({s for s, _, _ in latest_def}),
        "candidate_available_rate": avail,
        "candidate_gap_checkable": len(gap_checkable),
        "candidate_gap_pass_rate": gap_rate,
        "control_ok_rows_gap_checkable": len(ctrl),
        "control_gap_pass_rate": ctrl_rate,
        "verdict": verdict,
    }
    result = {
        "run_at": datetime.now(UTC).isoformat(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "repo_head": git("rev-parse", "HEAD").decode().strip(),
        "sample": symbols,
        "failures": failures,
        "parse_errors": parse_errors,
        "summary": summary,
        "names": names,
    }
    (HERE / "result.json.gz").write_bytes(
        gzip.compress((json.dumps(result, indent=1) + "\n").encode(), mtime=0)
    )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
